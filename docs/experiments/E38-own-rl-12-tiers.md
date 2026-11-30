---
id: E38
title: Our own model: RL at 12 frames against Phillip's tiers
date: 2026-11-29
status: running
result: running
verdict: pending
runs: own-rl-12c, own-rl-12d
prs: 135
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

## Verdict
