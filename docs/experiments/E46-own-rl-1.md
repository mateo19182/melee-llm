---
id: E46
title: Our own model: RL against much stronger opponents
date: 2026-12-12
status: done
result: stopped at step 15, in the value warm-up, before any policy step
verdict: launched on two wrong choices. The start, step 2,000, loses to `yoshi-rl-1` 9 of 64 where step 1,900 wins 41; and a quarter of the pool was opponents it beats every game. To be redone after the late checkpoints are rated
runs: own-rl-1
prs: 152
follows: E44
---

## Question

[E44](E44-own-rl-0.md)'s model wins 99% of its training games against the pool's Phillip agents, so that pool has nothing left to teach, and it still loses to Faynt's RL Yoshi (9 of 48 against `yoshi-rl-1`, 1,499 Elo). **Does it keep climbing when half its games are against opponents stronger than itself?**

## Setup

`farm.rl own-rl-1`, from `ctl-own-6e5` step 2,000, at no delay (RL under delay degrades, E43), `--name 35 --items 4`, rate 6e-5, 2,000 steps. The reference of the leash stays the imitation model (`own-yoshi2-ft` step 15,258), so the pull is still toward human play.

The one thing that changes is the pool, 64 lanes:

| Opponent | Dolphin Elo | Lanes |
|---|---|---|
| Self-play | | 24 |
| `yoshi-rl-1` step 1,000, Yoshi | 1,499 | 12 |
| `yoshi-rl-1` step 400, Yoshi | 1,268 | 4 |
| Faynt 10M Arena, Fox | 1,297 | 8 |
| Phillip's anti-Yoshi Fox | 1,114 | 4 |
| Phillip's super-gm Fox | 1,011 | 4 |
| Phillip's anti-Yoshi Marth, Sheik, Falco | 892 to 902 | 4, 2, 2 |

Faynt's models are opponents only; the learner and its weights are ours.

## Judged by

- **`farm.rl_eval` every 100 steps,** 48 games each at no delay: `yoshi-rl-1` step 1,000, Faynt Arena Fox, Phillip's anti-Yoshi Fox, and two opponents outside the pool, Phillip's Yoshi and Faynt Arena Yoshi.
- **Training log:** win rate per pool opponent, entropy. Two evaluations in a row below the best stop the run for a look.
- At the end, the best checkpoint at 2 frames by its name code against Faynt's line at 2 frames (64 games, farm; E44's model won 2), then the Dolphin league at 2 frames.

## Result

Stopped by hand at step 15. No checkpoint was written.

Fresh farm matches against `yoshi-rl-1` step 1,000, 64 games at no delay, of E44's run: step 1,900 won 41, step 1,925 won 14, step 2,000 won 9. Step 2,000 beats step 1,900 head to head 55 of 64 (E44). So the late checkpoints differ a lot against a given opponent, and a head-to-head win does not rank them.

## Verdict

Not a test of the question. `train/own/rate-ckpts.sh` rates the late checkpoints against a fixed panel first; the run is redone from what that shows, with a pool of self-play, past checkpoints and only the opponents it does not yet beat.
