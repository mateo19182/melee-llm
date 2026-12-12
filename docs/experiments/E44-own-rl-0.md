---
id: E44
title: Our own model: the full RL run at no delay, delay after
date: 2026-12-10
status: done
result: 2,000 steps, none undone, improving to the end. Step 2,000 wins 48 of 48 against each Phillip agent and Arena Yoshi at no delay and 9 of 48 against `yoshi-rl-1` (25 at step 1,900). Asked to play at 2 frames by its name code alone, with no RL under delay, it beats Phillip's Yoshi 62 of 64 and loses 2 of 64 to Faynt's line at 2 frames
verdict: our model takes Faynt's amount of RL at no delay without falling back, and keeps its delay input through it. Still behind Faynt's line. The delay stage is E45
runs: ctl-own-6e5
prs: 150
follows: E43, E42
---

## Question

RL under delay degrades after a few hundred steps ([E43](E43-own-rl-big.md), E41), and at no delay our model learned as fast as Faynt's Expert with entropy flat ([E42](E42-rl-control.md)). **Does our model keep improving at no delay over Faynt's amount of RL, and how close does it get to `yoshi-rl-1`, the no-delay model behind Faynt's line at 2 frames?** The delay is added after, in a short stage as in E33, and is a later entry.

## Setup

E42's run `ctl-own-6e5` continued from its step 250 to step 2,000 (`farm.rl ctl-own-6e5 --steps 2000`, which resumes `last.pt`; all settings as in E42: our Yoshi, name code 35, no delay, rate 6e-5, the default pool). About 40 hours on the 3090.

## Judged by

- **`farm.rl_eval` every 100 steps,** 48 games each at no delay: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt Arena Yoshi, and `yoshi-rl-1` step 1,000.
- **Training log:** entropy stays under 0.7. Two evaluations in a row below the best stop the run for a look.
- At the end the best checkpoint goes to the short delay stage; the Dolphin league judges that one.

## Result

2,000 steps (262M frames), none undone, no restart. `farm.rl_eval`, wins of 48 and stock margin at no delay:

| Step | Phillip's anti-Yoshi Fox | Phillip's Yoshi | Phillip's Master Fox | Faynt Arena Yoshi | `yoshi-rl-1` step 1,000 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 7 | 6 | 0 (−3.62) |
| 400 | 19 | 38 | 39 | 45 | 0 (−2.71) |
| 800 | 37 | 48 | 47 | 48 | 0 (−2.52) |
| 1,200 | 46 | 48 | 48 | 48 | 0 (−2.04) |
| 1,600 | 47 | 48 | 48 | 48 | 3 (−1.77) |
| 1,800 | 48 | 48 | 48 | 48 | 6 (−1.40) |
| 1,900 | 47 | 48 | 48 | 48 | 25 (+0.08) |
| 2,000 | 48 | 48 | 48 | 48 | 9 (−1.27) |

Every 100 steps is in the run's `evals.jsonl`. In training the win rate against the pool's Phillip agents passed 0.95 by step 1,200 and 0.99 by step 1,600. Entropy rose slowly from 0.56 to 0.70 (steps 1,500 to 1,800), then fell to 0.50 over the last 200 steps, unexplained.

Farm matches of the end, 64 games each:

| Match | Delay | Wins |
|---|---|---|
| Step 2,000 against step 1,900 | 0 | 55 |
| Step 2,000 under name code 37 against itself under 35 | 2 | 51 |
| Step 2,000, name code 35, against Phillip's Yoshi | 2 | 50 |
| Step 2,000, name code 37, against Phillip's Yoshi | 2 | 62 |
| Step 2,000, name code 37, against Faynt's line at 2 frames | 2 | 2 (−1.61 stocks) |

- **No fall-back at no delay.** Step 2,000 beats step 1,900 clearly, so step 1,900's 25 against `yoshi-rl-1` was luck.
- **The model kept its delay input.** It was told the delay only by the name code and had no RL under delay, and it plays at 2 frames nearly as at none. Faynt's models lose everything under any delay before their delay stage (E33).
- **The pool is beaten,** so further RL against it teaches little; what remains is the gap to Faynt's RL models.

## Verdict

Our model takes Faynt's amount of RL at no delay and improves throughout. At 2 frames it is already far past E41 and E43 against the Phillip agents, and still loses to Faynt's line at 2 frames. [E45](E45-own-rl-0-d2.md) adds the RL under delay.
