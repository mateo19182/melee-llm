---
id: E43
title: Our own model: the full RL run at 2 frames
date: 2026-12-09
status: running
result:
verdict:
runs: own-rl-big
prs:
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

## Verdict
