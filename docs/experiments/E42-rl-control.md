---
id: E42
title: Does our model learn from RL as fast as Faynt's at the same stage?
date: 2026-12-06
status: running
result:
verdict:
runs: ctl-expert, ctl-own-3e5, ctl-own-6e5
prs:
follows: E41, E32
---

## Question

[E41](E41-own-rl-d2.md) left our model far behind Faynt's line after RL, and two readings fit:

1. **Our model is as good a start as Faynt's was, and only lacks the RL.** The Faynt-line bots start from Arena, which already had Faynt's own RL (1,950 steps of Fox mirrors, about 380M frames, [paper](https://arxiv.org/abs/2610.02144) section 4.4). Ours started from imitation.
2. **Our model learns worse from RL**, for a reason still to find.

No run so far separates them: every Faynt-line RL run started from Arena. Faynt's Expert is the fair control, imitation only, the stage our model is at. **Run the same RL on Expert and on our model, side by side: does ours improve as fast?** The answer decides what the big run is: Faynt's amount of RL on our model as it is, or a fix first.

What E41's logs and the weights already say (12-06):

- **Why our model needs a lower learning rate.** Its backbone matrices are about 1.8 times smaller than Expert's (RMS 0.065 against 0.11 to 0.13 for the attention and feed-forward matrices). Adam moves every weight by about the learning rate whatever its size, so the same rate is a 1.8 times larger relative change, about 3 times the KL. Not proven as the whole cause; it accounts for 3 of the factor 8.
- **3e-5 over-corrected.** Per-step KL in E41 was 0.00002, against 0.00005 for `yoshi-rl-1` and 0.000025 for Faynt's leash run.
- **Entropy rose** in E41 from 0.65 to 0.98 while it stayed near 0.6 in `yoshi-rl-1` and fell in Faynt's own run. Unexplained; this experiment shows whether Expert does the same.
- **Faynt's RL is not large:** 1,950 steps of 196,608 frames, 63.5 hours on one L4 and 32 cores. Our farm does that many frames in two to three days on this machine.

## Setup

Three runs of `farm.rl`, 250 steps each, started together so they share the machine equally. All at no delay, as Yoshi, with `yoshi-rl-1`'s pool (32 lanes of self-play, 32 against Phillip's anti-Yoshi agents and Phillip's Yoshi) and its settings (E32). Only the start model and the learning rate change:

| Run | Start and reference | Learning rate |
|---|---|---|
| `ctl-expert` | Faynt 10M Expert | 1e-4 |
| `ctl-own-3e5` | our Yoshi (`own-yoshi2-ft` step 15,258, name code 35) | 3e-5 |
| `ctl-own-6e5` | the same | 6e-5 |

3e-5 gave our model the same first step as Expert at 1e-4 (E41's table); 6e-5 tests whether the larger steady step of `yoshi-rl-1` is safe on it and faster. No delay because that is where the known trajectory (`yoshi-rl-1`, from Arena) was measured; delay is not the question here.

Not like for like, and stated: Expert is an all-character model as Yoshi, ours is fine-tuned on Yoshi and starts stronger as Yoshi.

## Judged by

- **Training log, per 50 steps:** win rate and stock margin against the anti-Yoshi agents, reward per minute, entropy, per-step KL, steps undone.
- **`farm.rl_eval` at steps 100 and 200,** 48 games each at no delay: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Faynt 10M Arena as Yoshi. And each run's step 200 against its own start model, 64 games.

Reading:

- Ours gains about as much stock margin as Expert over the same steps: reading 1. The big run is Faynt's amount of RL on our model.
- Expert gains clearly more (twice the margin gained, or wins where ours has none): reading 2, and the difference between the two models is the next thing to find, before any big run.
- If 6e-5 is undone by the guard or falls behind 3e-5, the lower rate stays.

## Result

## Verdict
