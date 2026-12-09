---
id: E42
title: Does our model learn from RL as fast as Faynt's at the same stage?
date: 2026-12-06
status: done
result: all three ran 250 steps with none undone. Ours at 6e-5 gained as much as Expert at 1e-4 (stock margin against Phillip's anti-Yoshi Fox +1.6 against +1.3, against Arena Yoshi +3.1 against +3.6) and beat its start model 62 of 64. Entropy did not rise in any run
verdict: reading 1. Our model learns from RL as fast as Faynt's Expert; it only lacks the RL. Its rate is 6e-5. The big run is E43
runs: ctl-expert, ctl-own-3e5, ctl-own-6e5
prs: 148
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

All three ran 250 steps (227 policy steps), none undone by the guard. `ctl-expert` ran with `--seat-groups 8` and `ctl-own-6e5` ran after the other two, alone: the three did not fit on the GPU together.

`farm.rl_eval`, wins of 48 and stock margin at no delay, start and step 250:

| Run | Phillip's anti-Yoshi Fox | Phillip's Yoshi | Faynt Arena Yoshi |
|---|---|---|---|
| `ctl-expert` | 0 (−3.17) → 2 (−1.85) | 0 (−2.85) → 21 (−0.33) | 2 (−2.29) → 43 (+1.35) |
| `ctl-own-3e5` | 0 (−2.75) → 3 (−1.75) | 0 (−2.77) → 12 (−0.90) | 6 (−1.77) → 34 (+0.73) |
| `ctl-own-6e5` | 0 (−2.75) → 8 (−1.12) | 0 (−2.77) → 20 (−0.19) | 6 (−1.77) → 39 (+1.33) |

Every 50 steps in between is in each run's `evals.jsonl`; all three rise steadily.

Training log, mean of the last 27 steps (224 to 250), with steps 24 to 73 in brackets:

| Run | Per-step KL | KL to the start model | Entropy | Margin against the pool's Phillip agents |
|---|---|---|---|---|
| `ctl-expert` | 0.000027 | 0.049 | 0.635 (0.686) | −1.68 (−3.00) |
| `ctl-own-3e5` | 0.000014 | 0.031 | 0.545 (0.617) | −1.42 (−2.69) |
| `ctl-own-6e5` | 0.000033 | 0.050 | 0.552 (0.582) | −1.33 (−2.71) |

Step 250 against its own start model, 64 games, farm (`train/own/eval-rl-control.sh`): `ctl-own-3e5` 61, `ctl-own-6e5` 62, `ctl-expert` 64.

- **Ours at 6e-5 moves like Expert at 1e-4:** same per-step KL, same distance from the start model, the same or more stock margin gained.
- **Entropy fell slightly in all three.** E41's rise (0.65 to 0.98) is not a property of our model. E41 differed in three things, not separated here: 2 frames of delay, a pool with Phillip's ranked tiers, and rate 3e-5.

## Verdict

Reading 1: our model learns from RL as fast as Faynt's Expert, and what it lacks against Faynt's line is the RL itself. Its learning rate is 6e-5. Nothing is to be fixed first, so the big run goes ahead as [E43](E43-own-rl-big.md).
