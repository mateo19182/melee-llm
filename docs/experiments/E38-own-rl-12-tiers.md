---
id: E38
title: Our own model: RL at 12 frames against Phillip's tiers
date: 2026-11-29
status: done
result: 500 more RL steps at 12 frames against Phillip's tiers changed nothing against the anti-Yoshi agents (1 of 144 at the start, 1 of 144 at the end) or Master (7 then 8 of 48); Diamond Fox went from 25 to 29 of 48. Dolphin league 552 Elo over 143 games, E37's model 545
verdict: the pool was not the limit. The 12-frame track stops here; the model itself is too fragile for RL at a useful step size, which E39 retrains away
runs: own-rl-12c, own-rl-12d
prs: 135, 136, 138
follows: E37
---

## Question

E37's RL at 12 frames improved the model against everything but trained it against opponents far above it: after 1,000 steps it wins 3 of 144 against Phillip's anti-Yoshi agents, and already beats Phillip's Platinum and Diamond tiers about 6 games in 10. Does it learn faster when a third of the pool is opponents at its own level, and at a learning rate three times higher?

## Setup

`farm.rl own-rl-12c --init` E37's `own-rl-12b/ckpt/step-01000`, `--ref` E36's `own-yoshi-ft/ckpt/step-0122070` (the same reference as E37, so the KL starts at 0.11), `--name 19 --items 4 --delay 12`, 1,000 steps. Two things change from E37:

- **Pool** (64 lanes, was 32 self-play and 32 anti-Yoshi):
  - 24 of self-play.
  - 16 against Phillip's anti-Yoshi agents and Phillip's Yoshi: Fox 4, Marth 4, Falco 2, Sheik 2, Peach 2, Yoshi 2.
  - 24 against Phillip's all-character tiers: Platinum as Fox 2 and Falco 2; Diamond as Fox 4, Marth 2, Sheik 2 and Captain Falcon 2; Master as Fox 4, Marth 2, Falco 2 and Peach 2.
- **Learning rate** 3e-5 (E37: 1e-5, which moved the policy by a KL of about 0.00001 a step, a tenth of what Faynt's models move). If the guard undoes the first policy steps as it did at 1e-4, the run restarts at 2e-5.

A pool model that plays several characters is now logged per character (`farm/rl.py`).

### The first run started worse than it began (11-30)

`own-rl-12c` was stopped at step 300 and kept. A new run builds a new value network and new optimizers, and its first two policy steps moved the policy by a KL of 0.0019 each, 15 times its later steps: the KL to the reference went from 0.110 to 0.125 in three steps, which took E37 about 80. The model never made that up (48 games each; wins, mean stock margin):

| Step | Phillip Fox | Phillip Yoshi | Phillip Marth | Faynt Arena Yoshi | Diamond Fox | Master Fox |
|---|---|---|---|---|---|---|
| 0 | 1, −2.50 | 2, −1.96 | 0, −2.88 | 19, −0.58 | 25, +0.12 | 7, −1.38 |
| 100 | 1, −2.88 | 0, −2.69 | 0, −2.96 | 8, −1.25 | 23, −0.02 | 5, −1.56 |
| 200 | 1, −2.79 | 0, −2.44 | 1, −2.77 | 11, −1.08 | 20, −0.19 | 7, −1.29 |
| 300 | 0, −2.73 | 1, −2.33 | 0, −2.98 | 11, −0.98 | 21, −0.17 | 6, −1.67 |

Its training win rates did not move between steps 24 to 124 and 199 to 299: 0.55 against Diamond, 0.25 then 0.19 against Master. A step also took 170 seconds, against 90 in E37, with three more Phillip models on the CPU.

**`own-rl-12d`** instead resumes E37's run: its folder starts as a copy of `own-rl-12b/last.pt` (model, value network and both optimizers at step 1000), and `farm.rl own-rl-12d --steps 1500` goes on from there with the pool above. The optimizer state carries E37's learning rate of 1e-5, so the pool is the only change. Its evaluation's step 1000 is the step 0 of the table above.

## Judged by

- **`farm.rl_eval` every 100 steps at 12 frames,** 48 games each against E37's four opponents (Phillip's anti-Yoshi Fox and Marth, Phillip's Yoshi, Faynt Arena Yoshi) plus Phillip Diamond and Master as Fox.
- **Training log:** win rate per pool opponent and the KL to the reference.
- **At the end:** `train/own/eval-rl.sh own-rl-12c 01000` (64 games against the fine-tune and E33's RL Yoshi, 32 against each tier) and its Dolphin league.

E37 gained about 0.1 stocks a game per 100 steps against Phillip's anti-Yoshi agents. Twice that within 300 steps, or a win rate against Master rising past 0.3, means this pool and rate are the recipe and the no-delay branch uses them. The same slope as E37 means the limit is not the pool, and the next lever is the leash or the model.

## Result

**The run.** `own-rl-12d` resumed E37's run with the new pool and ran steps 1,000 to 1,500 at E37's learning rate of 1e-5 (a resumed run keeps its optimizer state). It was killed for memory once and restarted from its last save.

**`farm.rl_eval`, 48 games each at 12 frames (wins, stocks a game):**

| Step | Anti-Yoshi Fox | Phillip's Yoshi | Anti-Yoshi Marth | Faynt Arena Yoshi | Diamond Fox | Master Fox |
|---|---|---|---|---|---|---|
| 1,000 (start) | 1, −2.50 | 2, −1.96 | 0, −2.88 | 19, −0.58 | 25, +0.12 | 7, −1.38 |
| 1,100 | 0, −2.44 | 1, −2.25 | 0, −2.81 | 18, −0.40 | 28, +0.44 | 11, −1.12 |
| 1,200 | 0, −2.67 | 3, −2.19 | 0, −2.81 | 17, −0.50 | 25, +0.15 | 11, −1.19 |
| 1,300 | 0, −2.79 | 2, −2.02 | 0, −2.85 | 17, −0.38 | 28, +0.52 | 8, −1.40 |
| 1,400 | 0, −2.52 | 1, −2.02 | 0, −2.60 | 16, −0.42 | 33, +0.75 | 14, −0.75 |
| 1,500 | 0, −2.67 | 1, −2.04 | 0, −2.88 | 11, −0.90 | 29, +0.67 | 8, −1.08 |

Nothing moves against the anti-Yoshi agents, Master goes up and comes back, and only Diamond improves. In the training log the win rate against Master stayed at 0.26 to 0.27.

**End of run, farm at 12 frames** (`train/own/eval-rl.sh own-rl-12d 01500`, log `/mnt/data/melee/runs/own-rl-12d-final.log`; E37's model in brackets): 62 of 64 against the fine-tune (61), 63 of 64 against E33's Yoshi (63); Phillip Silver 31 of 32 (32), Gold 29 (29), Platinum 23 (20), Diamond Fox 23, Diamond Marth 24 (19), Master Fox 8; Faynt Arena Fox 0 (0).

**Dolphin league at 12 frames, 24 games each** (E37's model in brackets): CPU 9 23 (24), HAL's aMSa Yoshi 18 (19), Phillip Diamond Fox 15 (17), Platinum Fox 19 of 23 (15 of 24), Phillip's Yoshi 0 (1), anti-Yoshi Fox 1 (0). Two games failed to start on a busy port and were not played. Rating 552 Elo over 143 games; E37's model has 545.

**Why it stalls** (measured on 12-01 with what is now `python -m own.check`): the policy of our base moves far more per unit of weight change than Faynt's, so RL only holds at a tenth of Faynt's learning rate. The KL from moving every weight by 0.0001 is 0.0004 for E35's base against 0.0000006 to 0.0000025 for Faynt's models, and the norm of the controller head's input is 119 against 1.4 to 1.8. It grew through the whole of E35's pretrain (18 at step 200,000, 50 at 400,000) with nothing to hold it: that run decayed matrices only. Rescaling the finished weights recovered a factor of 8 at most.

## Verdict

The bar was twice E37's slope against the anti-Yoshi agents or a win rate past 0.3 against Master, and neither moved, so opponents at the model's level were not what was missing. With E37 this makes 1,500 RL steps for a model that beats Phillip's Diamond and loses every game to the agents trained against Yoshi.

The 12-frame track stops here (decided with Mateo on 12-01). The next model targets delays 0 to 4 and is retrained with Faynt's optimizer settings, which decay every parameter ([E39](E39-own-muon-pretrain.md)); RL is tried again on that base at Faynt's learning rate.
