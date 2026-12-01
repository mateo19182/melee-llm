"""Behaviour cloning of a Faynt-architecture policy on HAL's dataset, with the input delay as a model input.

    PYTHONPATH=. <Faynt venv>/python -m own.train RUN [--delays 0,1,2,3,4] [--frames 6.5e9]
    ... -m own.train RUN --init <weight folder> --character YOSHI [--boost 2] --scale 0.1     fine-tune on one character

RUN is a folder under data/train/runs. Checkpoints are Faynt weight folders (`ckpt/step-N`), so `farm` and the live
bot load them as `faynt:<folder>`; `last.pt` resumes the run. The name code the model is told carries the window's
delay and the player's rank and result (`own.data.code`).

The optimizer settings are Faynt's for its 10M model, read from the optimizer state and config inside its released
`checkpoint.pt`: Muon on the attention and feed-forward matrices of the backbone, AdamW on everything else, one weight
decay on every parameter, 65,536 frames a step. We compute in float32 where Faynt used bfloat16 (E35).

Guard (E35 lost 14 hours to a run that diverged unwatched): the state at the last healthy validation is kept in
`good.pt`. When validation loss exceeds the best by --guard, or the gradient norm stays far above its recent level,
the run goes back to `good.pt` and halves its learning rates; after --rollbacks of these it stops and writes FAILED.
Every weight folder also holds `state.pt`: copy it to `last.pt` to resume from that step.
"""
import argparse
import json
import math
import os
import shutil
import statistics
import sys
import time
from pathlib import Path

import torch
from farm.common import LIVE
from farm.faynt import weights

from . import data

RUNS = LIVE / "data/train/runs"
BASE = "10M-Base"  # the released folder whose architecture and code files we start from
MUON = ("q_proj", "k_proj", "v_proj", "output_projection", "gate_projection", "up_projection", "down_projection")


def build(base=BASE, names=data.CODES, compute="float32"):
    """A randomly initialised model of a released Faynt size, without the FoD platform input (not in the dataset)
    and with a name code input."""
    from transformers import AutoConfig, AutoModel

    config = AutoConfig.from_pretrained(weights(base), trust_remote_code=True)
    config.model_config.update(use_fod_platforms=False, condition_on_player_name=True, player_name_vocab_size=names,
                               compute_dtype=compute)
    config.training_stage, config.checkpoint_step, config.provenance = "own-bc", 0, {}
    return AutoModel.from_config(config, trust_remote_code=True)


def optimizers(model, muon_lr=0.011257732, aux_lr=0.0014072166, decay=0.014072166):
    """[Muon, AdamW]. Decaying every parameter is what holds the scale of the controller head's input: E35 decayed
    matrices only, at a fifteenth of this rate, and that scale grew 30 times over the run (E38's diagnosis)."""
    named = dict(model.named_parameters())
    muon = [p for k, p in named.items() if ".layers." in k and k.split(".")[-2] in MUON]
    rest = [p for p in named.values() if not any(p is q for q in muon)]
    return [torch.optim.Muon(muon, lr=muon_lr, weight_decay=decay, momentum=0.95, nesterov=True),
            torch.optim.AdamW(rest, lr=aux_lr, betas=(0.9, 0.95), weight_decay=decay, fused=rest[0].is_cuda)]


def forward(model, batch, policy=None):
    """(the model's output, target, valid) for one batch. `policy` stands in for `model.policy` (a compiled copy)."""
    game, pad, target, name, valid = data.tensors(batch, device=model.device)
    cfg = model.config.model_config
    if cfg["use_fod_platforms"]:  # Faynt's released models; the dataset has no platform heights
        zero = torch.zeros_like(game["p0"]["x"])
        game["fod_platforms"] = dict(left=zero, right=zero)
    out = (model.policy if policy is None else policy)(game_state_t=game, controller_t=pad, controller_t_plus_1=target,
                                   player_name=name if cfg["condition_on_player_name"] else None)[0]
    return out, target, valid


def loss_of(model, batch, policy=None):
    return model.policy.loss(*forward(model, batch, policy))


@torch.no_grad()
def validate(model, held, delays, batch=64):
    """{delay: [loss, buttons, main stick]} over the whole validation set, each window read at every delay."""
    model.eval()
    out = {}
    for d in delays:
        sums = [0.0, 0.0, 0.0, 0.0]
        for i in range(0, len(held["labels"]), batch):
            _, m = loss_of(model, data.at_delay(held, slice(i, i + batch), delays, d))
            n = float(m["valid_positions"])
            for j, k in enumerate(("loss", "nll/buttons", "nll/main_stick")):
                sums[j] += float(m[k]) * n
            sums[3] += n
        out[d] = [round(v / sums[3], 4) for v in sums[:3]]
    model.train()
    return out


@torch.no_grad()
def health(model, batch, nudge=1e-4):
    """How fragile the policy is, on one batch: dict(logit=[mean top button logit, mean spread], head=mean norm of
    the controller head's input, nudge=KL from moving every weight by `nudge` in a random direction). Faynt's
    released models have head 2 and nudge 5e-7 to 3e-6; E35's ended at 121 and 5e-4, and RL on it needed steps too
    small to learn from."""
    model.eval()
    seen = {}
    hook = model.policy.controller_head.to_residual.register_forward_hook(
        lambda mod, args, out: seen.update(head=out.float().norm(dim=-1).mean().item()))
    logits = lambda: {k: v.float() for k, v in forward(model, batch)[0].logits.items()}
    raw = logits()
    hook.remove()
    kept = [p.clone() for p in model.parameters()]
    rng = torch.Generator(device=model.device).manual_seed(0)
    for p in model.parameters():
        p += nudge * (torch.rand(p.shape, generator=rng, device=p.device) < 0.5).to(p.dtype).mul_(2).sub_(1)
    before, after = ({k: torch.log_softmax(v, -1) for k, v in x.items()} for x in (raw, logits()))
    for p, k in zip(model.parameters(), kept):
        p.copy_(k)
    model.train()
    kl = sum(float((before[k].exp() * (before[k] - after[k])).sum(-1).mean()) for k in before)
    return dict(logit=[round(float(raw["buttons"].max(-1).values.mean()), 2),
                       round(float(raw["buttons"].std(-1).mean()), 2)],
                head=round(seen["head"], 2), nudge=float(f"{kl:.3g}"))


def save(run, model, opts, step, frames, folder, extra):
    state = dict(model=model.state_dict(), opts=[o.state_dict() for o in opts], step=step, frames=frames, **extra)
    if folder:
        d = run / "ckpt" / f"step-{step:07d}"
        model.config.checkpoint_step = step
        model.save_pretrained(d)
        for f in Path(weights(BASE)).glob("*.py"):
            shutil.copy2(f, d / f.name)
        torch.save(state, d / "state.pt")
    write(state, run / "last.pt")


def write(state, path):
    tmp = path.with_suffix(".tmp")
    torch.save(state, tmp)
    os.replace(tmp, path)


def restore(state, model, opts):
    model.load_state_dict(state["model"])
    for o, s in zip(opts, state["opts"]):
        o.load_state_dict(s)
    return state["step"], state["frames"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--delays", default="0,1,2,3,4")
    ap.add_argument("--frames", type=float, default=6.5e9, help="training frames in total")
    ap.add_argument("--batch", type=int, default=256, help="windows per optimizer step")
    ap.add_argument("--micro", type=int, default=32, help="windows per forward pass (what fits the GPU)")
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies Faynt's learning rates (fine-tunes: 0.1)")
    ap.add_argument("--warmup", type=float, default=0.01, help="fraction of the steps")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--val-every", type=int, default=1000)
    ap.add_argument("--val-sixth", type=int, default=6, help="validate on every Nth game of the validation split")
    ap.add_argument("--save-every", type=int, default=250, help="steps between writes of last.pt")
    ap.add_argument("--ckpt-every", type=int, default=5000, help="steps between weight folders")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--init", help="a weight folder to start from (new optimizers, step 0)")
    ap.add_argument("--character", help="train and validate on this character's sides only (e.g. YOSHI)")
    ap.add_argument("--boost", type=int, default=1, help="times a game won by a Master or pro is used per pass")
    ap.add_argument("--compile", action="store_true", help="torch.compile the policy for training steps")
    ap.add_argument("--guard", type=float, default=1.08, help="validation loss over the best that triggers a rollback")
    ap.add_argument("--grad-guard", type=float, default=6.0, help="gradient norm over its recent median, likewise")
    ap.add_argument("--rollbacks", type=int, default=4, help="rollbacks before the run gives up")
    a = ap.parse_args()
    delays = [int(x) for x in a.delays.split(",")]
    assert a.batch % a.micro == 0 and max(delays) < data.MARGIN and len(delays) * 10 <= data.CODES
    character = None
    if a.character:
        import melee

        character = melee.Character[a.character].value
    run = RUNS / a.run
    run.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(a.seed)
    if (run / "FAILED").exists():
        print(f"{run}/FAILED exists: this run gave up; see train.jsonl", flush=True)
        sys.exit(0)
    model = build().cuda().train()
    if a.init and not (run / "last.pt").exists():
        from safetensors.torch import load_file

        model.load_state_dict(load_file(Path(a.init) / "model.safetensors"))
    opts = optimizers(model)
    peaks = [o.param_groups[0]["lr"] * a.scale for o in opts]
    policy = torch.compile(model.policy) if a.compile else None
    per_step = a.batch * data.WINDOW
    steps = int(a.frames // per_step)
    step = frames = 0
    guard = dict(best=float("inf"), scale=1.0, rollbacks=0)  # scale multiplies the learning rates
    if (run / "last.pt").exists():
        state = torch.load(run / "last.pt", map_location="cuda")
        step, frames = restore(state, model, opts)
        guard.update(state.get("guard", {}))
        print(f"resumed at step {step}", flush=True)
    else:
        (run / "run.json").write_text(json.dumps(dict(kind="own-bc", args=vars(a), base=BASE, steps=steps,
                                                      params=sum(p.numel() for p in model.parameters())), indent=1))
    held = data.held_out(a.val_sixth, character)
    probe = data.at_delay(held, slice(0, 64), delays, delays[0])
    print(f"{steps} steps of {per_step} frames; validation {len(held['labels'])} windows at {len(delays)} delays",
          flush=True)
    log = open(run / "train.jsonl", "a")
    seen, t0, norms, high = 0.0, time.time(), [], 0

    def rollback(why):
        nonlocal step, frames, norms, high
        guard["rollbacks"] += 1
        line = dict(step=step, rollback=why, n=guard["rollbacks"])
        if guard["rollbacks"] > a.rollbacks or not (run / "good.pt").exists():
            log.write(json.dumps(dict(line, failed=True)) + "\n"); log.flush()
            (run / "FAILED").write_text(json.dumps(line))
            print(f"gave up at step {step}: {why}", flush=True)
            sys.exit(0)  # not an error exit: systemd would restart the run
        state = torch.load(run / "good.pt", map_location="cuda")
        step, frames = restore(state, model, opts)
        guard["scale"] *= 0.5
        norms, high = [], 0
        line.update(back_to=step, scale=guard["scale"])
        log.write(json.dumps(line) + "\n"); log.flush()
        print(line, flush=True)
        write(dict(state, guard=dict(guard)), run / "last.pt")

    batches = iter(data.loader("train", delays, a.micro, a.workers, seed=a.seed + step, character=character,
                               boost=a.boost))
    while step < steps:
        warm = min(1.0, (step + 1) / max(1, a.warmup * steps))
        mult = guard["scale"] * warm * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * step / steps)))
        for o, peak in zip(opts, peaks):
            o.param_groups[0]["lr"] = peak * mult
        for _ in range(a.batch // a.micro):
            loss, m = loss_of(model, next(batches), policy)
            (loss * a.micro / a.batch).backward()
            seen += float(m["loss"]) * a.micro / a.batch
        norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0))
        for o in opts:
            o.step(); o.zero_grad(set_to_none=True)
        step += 1; frames += per_step
        if step % 100 == 0:
            line = dict(step=step, frames=frames, loss=round(seen / 100, 4), lr=round(mult, 4), grad=round(norm, 3),
                        fps=round(100 * per_step / (time.time() - t0)), time=time.time())
            if step % a.val_every == 0:
                line.update(val=validate(model, held, delays), **health(model, probe))
            log.write(json.dumps(line) + "\n"); log.flush()
            print(line, flush=True)
            seen, t0 = 0.0, time.time()
            high = high + 1 if len(norms) >= 30 and norm > a.grad_guard * statistics.median(norms[-50:]) else 0
            norms.append(norm)
            if "val" in line:
                now = statistics.mean(v[0] for v in line["val"].values())
                if now > a.guard * guard["best"]:
                    rollback(f"validation {now:.4f} against best {guard['best']:.4f}")
                    continue
                guard["best"] = min(guard["best"], now)
                write(dict(model=model.state_dict(), opts=[o.state_dict() for o in opts], step=step, frames=frames,
                           guard=dict(guard)), run / "good.pt")
            elif high >= 3:
                rollback(f"gradient norm {norm:.2f} against median {statistics.median(norms[-50:]):.2f}")
                continue
        if step % a.save_every == 0 or step % a.ckpt_every == 0 or step == steps:
            save(run, model, opts, step, frames, step % a.ckpt_every == 0 or step == steps, dict(guard=dict(guard)))


if __name__ == "__main__":
    main()
