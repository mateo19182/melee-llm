---
id: E38
title: Our own model: RL at 12 frames against Phillip's tiers
date: 2026-11-29
status: running
result: running
verdict: pending
runs: own-rl-12c
prs:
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

## Judged by

- **`farm.rl_eval` every 100 steps at 12 frames,** 48 games each against E37's four opponents (Phillip's anti-Yoshi Fox and Marth, Phillip's Yoshi, Faynt Arena Yoshi) plus Phillip Diamond and Master as Fox.
- **Training log:** win rate per pool opponent and the KL to the reference.
- **At the end:** `train/own/eval-rl.sh own-rl-12c 01000` (64 games against the fine-tune and E33's RL Yoshi, 32 against each tier) and its Dolphin league.

E37 gained about 0.1 stocks a game per 100 steps against Phillip's anti-Yoshi agents. Twice that by step 300, or a win rate against Master rising past 0.3, means this pool and rate are the recipe and the no-delay branch uses them. The same slope as E37 means the limit is not the pool, and the next lever is the leash or the model.

## Result

## Verdict
