---
id: E44
title: Our own model: the full RL run at no delay, delay after
date: 2026-12-10
status: running
result:
verdict:
runs: ctl-own-6e5
prs:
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

## Verdict
