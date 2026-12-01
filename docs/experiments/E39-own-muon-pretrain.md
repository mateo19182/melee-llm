---
id: E39
title: Our own model: retrain with Faynt's optimizer recipe, delays 0 to 4
date: 2026-12-01
status: running
result: running
verdict: pending
runs: own-pre2-10m
prs: 137, 138
follows: E35, E38
---

## Question

Two things changed on 2026-12-01 and both need a new base model:

- **The target.** The 12-frame track stopped ([E38](E38-own-rl-12-tiers.md)). The goal is now the best Yoshi at no delay or close to it. A host in AWS N. Virginia measured 2.6 ms to stomped.dev, which puts a bot there 1 or 2 frames behind, so the base is trained for delays 0 to 4.
- **The recipe.** RL on E35's base only held at learning rates a tenth of Faynt's, because the policy moves far more per unit of weight change. Measured on `own-pre-10m-b`: the norm of the controller head's input grew from 4 at step 20,000 to 121 at the end with no gain in loss, and the KL from moving every weight by 0.0001 grew with it from 0.000002 to 0.0005 (Faynt's released models: norm 1.4 to 2.1, KL 0.0000005 to 0.000003). Rescaling the weights afterwards does not undo it.

Does Faynt's own optimizer recipe give a base that is at least as strong as E35's at no delay and as robust to weight changes as Faynt's?

## Setup

`own.train own-pre2-10m`, 6.5 billion frames as E35's restart, the same model (Faynt's 10M architecture, name code input) and data (all of HAL's dataset, rank and win labels in the name code). What changes:

**Optimizer: Faynt's settings for its 10M model.** They are not in the paper in full; they were read from the optimizer state and resolved config inside the released `Faynt-10M-Base/checkpoint.pt` (trial `10m-muon-low`).

| Setting | E35 | Faynt 10M Base, and this run |
|---|---|---|
| Backbone attention and feed-forward matrices (35) | AdamW, 1e-4 | Muon (`torch.optim.Muon`), 0.011258, momentum 0.95, Nesterov, 5 Newton-Schulz steps |
| Everything else (74 tensors: encoder, input projection, attention gates, gains, head) | AdamW, 1e-4 | AdamW, 0.0014072, betas (0.9, 0.95) |
| Weight decay | 0.01 on matrices only | 0.014072 on every parameter, gains and biases included |
| Decay of a gain per step (learning rate × decay) | 0 | 0.00002 |
| Frames per optimizer step | 8,192 (32 windows) | 65,536 (256 windows; here as 8 passes of 32) |
| Steps | 793,457 | 99,182 |
| Schedule | cosine to 10% | 1% warm-up, cosine to 10% |
| Gradient clip | 1.0 | 1.0 |

Decaying every parameter is the part aimed at the fragility: in Faynt's Base the gain of the last norm has a root mean square of 0.046, and nothing pulled ours down.

**Where this run still differs from Faynt's Base:**

- float32 throughout. Faynt computed in bfloat16, which diverged for us (E35) and gives no speed on the 3090.
- The cosine runs over our 6.5 billion frames. Faynt planned a 74.9 billion frame schedule and selected Base at 8.0 billion, so its Base was trained at 98% of the peak rate throughout; its decay came in the later Expert stage. The paper reports divergence at that sustained rate (appendix C.4), so decaying earlier is the safer side.
- Batches are shuffled across thousands of games. Faynt drew each batch of 256 windows from 8 replays.

**Delays 0, 1, 2, 3 and 4,** one drawn per window (E35: 0 and 12). The name vocabulary grows to 64 codes; with five delays the code is `delay + 5 × (won + 2 × rank)`, so a Master winner is 35 to 39 and a pro winner 45 to 49 (`python -m own.data 0,1,2,3,4`).

**Validation** is new (`own.data.held_out`): one window from each side of every sixth game of the validation split, 4,329 windows from all 44 sources, each scored at every delay, every 1,000 steps. E35's set was 240 games from two shards and moved by 0.01 between checks. On the new set E35's final weights score 0.7916 at no delay (0.8095 at step 200,000, 0.8000 at step 400,000), so losses here are not comparable with E35's own log.

**Health** is logged with each validation (`own.train.health`): the head's input norm and the KL from a 0.0001 nudge of every weight, on 64 fixed windows. `python -m own.check FOLDER...` measures the same on any weight folder.

Weight folders every 5,000 steps (328 million frames). The rollback guard of E35 stays.

**Speed.** With `--compile` (`torch.compile` of the policy for training steps) the first 400 steps reached 95,000 frames a second while farm matches shared the GPU, against 29,000 without it; the loss at step 100 was the same to four decimals. At that speed the run takes about 19 hours.

## Judged by

**At 1 billion frames (step 15,000, about 3 hours in): go on or stop.** This replaces a separate gate run. Stop and diagnose if either fails:

- Head input norm at or below 10 and KL from the nudge at or below 0.00001, neither rising in a line.
- Validation loss at no delay at or below 0.8442, what `own-pre-10m` step 120,000 scores on the new set (the same frames seen, AdamW at 3e-4; 0.8835 at step 20,000 and 0.8556 at step 60,000).

**At the end, 64 farm games per match at no delay unless said** (Master-winner code for our models; `train/own/eval-pre2.sh`):

- Validation loss at no delay below 0.7916.
- Health as above.
- Against E35's `own-pre-10m-b` step 793,457: Fox and Yoshi. Level or better passes; 40 of 64 is clearly better.
- Against Faynt's 10M Base: Fox and Yoshi (E35 won 50 and 58).
- What a frame of delay costs: the new model at delays 1, 2 and 4 against itself at no delay, as Yoshi.
- **Dolphin league** (the judge): Fox at no delay against CPU 9 and Faynt's 10M Base, 24 games each (E35: 24 and 19).

Passing makes this the base of the Yoshi fine-tune and of RL at Faynt's learning rate, which is the real test of the fragility fix and a later experiment.

## Result

**The checkpoint at 1 billion frames passed (12-01, 15:00).** `own-pre2-10m` at step 15,000, no rollbacks, 80,000 to 122,000 frames a second:

| Step | Frames | Validation at delay 0 | Delay 2 | Delay 4 | Head input norm | KL from the nudge |
|---|---|---|---|---|---|---|
| 1,000 | 66M | 0.9120 | 0.9125 | 0.9162 | 23.4 | 0.0000056 |
| 4,000 | 262M | 0.8506 | | 0.8523 | 9.5 | 0.0000014 |
| 8,000 | 524M | 0.8338 | 0.8332 | 0.8345 | 5.7 | 0.0000010 |
| 15,000 | 983M | 0.8251 | 0.8248 | 0.8260 | 3.6 | 0.00000063 |
| Bar | | 0.8442 | | | 10 | 0.00001 |

The loss is 0.019 below the old recipe at the same frames, the head's input norm falls where E35's rose, and the KL is at the level of Faynt's Base. Four frames of delay cost 0.001 of loss.

## Verdict
