---
id: E45
title: Our own model: 2 frames of delay after the no-delay RL
date: 2026-12-12
status: running
result:
verdict:
runs: own-rl-0-d2
prs:
follows: E44, E43, E33
---

## Question

[E44](E44-own-rl-0.md)'s model plays at 2 frames by its name code alone and loses 2 of 64 to Faynt's line at 2 frames. **Does a short RL stage at 2 frames close that gap, before the fall-back that long RL under delay brings (E43, E41)?**

## Setup

`farm.rl own-rl-0-d2`: start and reference `ctl-own-6e5` step 2,000, `--name 37 --items 4 --delay 2`, rate 6e-5, the default pool, 170 steps (20 of value warm-up, 3 that only measure, 147 of policy). Faynt's line had about 100 policy steps under delay before its 2-frame level (E33). A checkpoint every 25 steps.

## Judged by

- **`farm.rl_eval` every 25 steps,** 48 games each at 2 frames: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, and Faynt's line at 2 frames.
- **Dolphin league at 2 frames** for the best checkpoint, 16 games each against E41's five opponents, against 672 (E41), and 1,391 (Faynt's line).

## Result

## Verdict
