---
id: E43
title: Our own model: the full RL run at 2 frames
date: 2026-12-09
status: done
result: stopped at step 866 of 3,000. Best around step 400 (31 of 48 against Phillip's Master Fox, 35 against Arena Yoshi, 2 against Faynt's line at 2 frames), falling back after while entropy rose from 0.67 to 0.98. The same course as E41 with another pool and rate
verdict: long RL under delay degrades, on our model and on Faynt's alike; the delay is the cause, not the model, pool or rate. The RL is done at no delay first and the delay added in a short stage after (E44), as Faynt's line at 2 frames was made
runs: own-rl-big
prs: 149
follows: E42, E41
---

## Question

[E42](E42-rl-control.md) showed our model learns from RL as fast as Faynt's Expert. **Given Faynt's amount of RL (about 380M frames) at the delay the bot is served at, does our own Yoshi reach Faynt's line at 2 frames (1,391 Elo on Dolphin, E41)?** That is the bot for stomped.dev.

## Setup

One run of `farm.rl`, `own-rl-big`, on the 3090, about three days:

- **Start and reference:** our Yoshi, `own-yoshi2-ft` step 15,258, `--name 37 --items 4`.
- **Delay 2**, the model reading its own last pad (E41: training at 2 frames cost nothing at 0 and 1).
- **Learning rate 6e-5** (E42), everything else the leash defaults.
- **Pool:** the default, as in E42 and `yoshi-rl-1`: 32 lanes of self-play, 32 against Phillip's anti-Yoshi agents and Phillip's Yoshi.
- **3,000 steps** of 131,072 frames, 393M frames. A checkpoint every 25 steps.

Against E41, which peaked at step 700 and fell back: the rate is doubled and the pool has no ranked Phillip tiers (E41's wins against them had saturated at 0.85 while its entropy rose). Faynt's first, tight-leash stage is left out: E42's three runs gained steadily on the loose leash straight from imitation.

`farm.rl_eval` runs beside it, every 100 steps.

## Judged by

- **`farm.rl_eval` every 100 steps,** 48 games each at 2 frames: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt Arena Yoshi, and Faynt's line at 2 frames (`yoshi-rl-2-delay` step 125, the bot to beat; E41's best won 1 of 64 against it).
- **Training log:** entropy and per-step KL. Entropy rising past 0.8, or two evaluations in a row below the best, stops the run for a look; the checkpoints before stay.
- **Dolphin league at 2 frames** for the best checkpoint, 16 games each against the five opponents of E41, against 672 (E41's best) and 1,391 (Faynt's line).

## Result

Stopped at step 866, by the rule written above: no step undone, no restart. `farm.rl_eval`, wins of 48 at 2 frames:

| Step | Phillip's anti-Yoshi Fox | Phillip's Yoshi | Phillip's Master Fox | Faynt Arena Yoshi | Faynt's line at 2 frames |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 4 | 5 | 0 |
| 100 | 0 | 1 | 16 | 11 | 0 |
| 200 | 2 | 3 | 16 | 18 | 0 |
| 300 | 1 | 7 | 19 | 30 | 0 |
| 400 | 6 | 13 | 31 | 35 | 2 |
| 500 | 2 | 17 | 29 | 33 | 0 |
| 600 | 4 | 12 | 26 | 33 | 0 |
| 700 | 0 | 14 | 18 | 33 | 2 |
| 800 | 1 | 9 | 15 | 30 | 1 |

Training log, mean over each 100 steps:

| From step | Entropy | KL to the start model | Stock margin against the pool's Phillip agents |
|---|---|---|---|
| 0 | 0.69 | 0.011 | −2.66 |
| 200 | 0.84 | 0.105 | −2.08 |
| 400 | 0.86 | 0.193 | −1.86 |
| 500 | 0.91 | 0.215 | −1.84 |
| 600 | 0.96 | 0.245 | −2.04 |
| 800 | 0.95 | 0.287 | −2.11 |

- **The same course as E41:** a peak, then a fall while entropy climbs towards 1. E41 had another pool and half the rate, so neither is the cause.
- **It is the delay.** The same model, pool and rate at no delay (E42, `ctl-own-6e5`) kept entropy at 0.55. Faynt's line shows the same under delay: `yoshi-rl-2-delay` went from 0.73 to 0.95 as its delay rose (E33), while `yoshi-rl-1` at no delay stayed between 0.54 and 0.67 over 1,000 steps (E32).
- **Slower than at no delay even before the peak:** 18 of 48 against Arena Yoshi at step 200, against 34 at no delay (E42).

Why delay raises entropy in `farm.rl` is not known.

## Verdict

Long RL under delay degrades the policy, whichever model it starts from. Faynt's line at 2 frames, the bot to beat, was not made this way: it had 1,000 steps at no delay (E32) and then 125 steps with the delay raised (E33). [E44](E44-own-rl-0.md) does the same on our model.
