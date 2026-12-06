---
id: E41
title: Our own model: RL at 2 frames of delay
date: 2026-12-03
status: done
result: 1,000 steps at learning rate 3e-5, none undone; best at step 700, falling back after. Step 700 beats its start model 62 of 64 at 2 frames and rates 672 Elo on Dolphin (start model 520), but loses 1 of 64 to Faynt's line with 125 RL steps under the same delay, which rates 1,391
verdict: RL at a small delay works on our model and costs nothing at delays 0 and 1, but our model is not the route to the bot. The stomped bot is built on Faynt's line at 2 frames; our model stays a side track
runs: own-rl-d2
prs: 143, 144, 145, 146, 147
follows: E40, E38
---

## Question

Two questions, the first decides whether the second gets asked:

1. **Is the fragility fixed where it mattered?** On E36's Yoshi, RL at Faynt's learning rate (1e-4) moved the policy by a KL of 0.02 to 0.04 per update and the guard undid every step ([E37](E37-own-rl-12.md)); it only held at 1e-5, a tenth of the progress per step. [E40](E40-own-yoshi2.md)'s Yoshi reacts to a weight nudge like Faynt's own models. Does RL on it hold at 1e-4?
2. **Does RL at 2 frames of delay make a Yoshi that beats the strong opponents?** At no delay, RL from Faynt's Arena model (`yoshi-rl-1`) is the best player of the league (1,472 Elo) and collapses under any delay. A host in AWS N. Virginia plays stomped.dev 1 or 2 frames behind, so 2 frames is the delay to train at.

## Setup

`farm.rl own-rl-d2 --init` and `--ref` `own-yoshi2-ft/ckpt/step-0015258`, `--name 37 --items 4 --delay 2`, 1,000 steps:

- **Delay:** 2 frames from the first step; the model reads its own last pad and is told the Master-winner code of delay 2 (37). In E40 this model at 2 frames won 30 of 64 against itself at no delay.
- **Learning rate:** 1e-4, the trainer's default and the paper's (Adam on the whole network). Everything else at the defaults of E32, Faynt's 10M "leash" settings: 2,048 frames a lane per step, two PPO epochs, log-ratio clip 0.01, KL to the reference 0.003 each way, behaviour KL 0.3, guard 0.005, 20 value-only steps and 3 measuring steps first.
- **Pool:** E38's 64 lanes: 24 of self-play; 16 against Phillip's anti-Yoshi agents and Phillip's Yoshi (Fox 4, Marth 4, Falco 2, Sheik 2, Peach 2, Yoshi 2); 24 against Phillip's all-character tiers (Platinum as Fox 2 and Falco 2; Diamond as Fox 4, Marth 2, Sheik 2 and Captain Falcon 2; Master as Fox 4, Marth 2, Falco 2 and Peach 2). Phillip plays at 18 frames.

Checked before launch (`--check`, 19 measuring steps with the default pool): the learner reproduces the actor's action probabilities to 1e-6. In those steps the start model won none of its games against Phillip's anti-Yoshi agents at 2 frames and about half its self-play.

### The first launch and what it measured (12-03)

`own-rl-d2` at 1e-4 crashed at its first policy update (step 24): the GPU ran out of memory, other services on the machine holding 16 of its 24 GB. `farm.rl --seat-groups N` now splits each rollout's seats into N groups for the gradient pass; one and two groups gave identical step metrics.

Before relaunching, the first policy step was measured on each model in one small setup (`--pool self:8 --frames 512 --value-warmup 1 --zero-steps 1`, delay 2; KL from the rollout policy to the updated one, the number the guard reads):

| Model | Learning rate | First step | Second step |
|---|---|---|---|
| Faynt 10M Base | 1e-4 | 0.0002 | 0.00008 |
| Faynt 10M Expert, where Faynt started RL | 1e-4 | 0.0009 | 0.0004 |
| Faynt 10M Arena | 1e-4 | 0.0024 | 0.0012 |
| E40's Yoshi | 1e-4 | 0.0071, undone | 0.0096, undone |
| E36's Yoshi (no delay) | 1e-4 | 0.028, undone | 0.016, undone |
| E40's Yoshi | 5e-5 | 0.0022 | 0.0009 |
| E40's Yoshi | 3e-5 | 0.0009 | 0.0003 |

So question 1 is answered before the run: **no, not at 1e-4.** E40's Yoshi moves 4 times less than E36's and still 8 times more than Faynt's Expert, about a factor of 3 in learning rate. The random nudge of E39 (`own.train.health`) put it at Faynt's level; along the gradient it is not, so that number is too kind a test.

**The run is relaunched at `--lr 3e-5 --seat-groups 4`,** where the first step matches Faynt's Expert at 1e-4. With the full pool its first two policy steps moved the policy by 0.00033 and 0.00016 and were kept; a step takes about 170 seconds, so 1,000 steps are about 47 hours. The go-or-stop at step 100 stands with the rate changed: no step undone.

## Judged by

**At step 100 (about 4 hours): go on or stop.**

- No policy step undone by the guard, and each update moves the policy by a KL in Faynt's range (about 0.00001 to 0.0001; E37 at this rate: 0.02 to 0.04). If the first steps are undone, the run restarts at 3e-5 and the fix is only partial.

**`farm.rl_eval` every 100 steps at 2 frames, 48 games each:** Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master as Fox, Faynt 10M Arena as Yoshi, and `yoshi-rl-1` step 1000 as Yoshi (the last two play with no delay).

- A clear rise against these within 300 steps means the run goes on to 1,000. No rise by step 300 means stop and look at the pool and the penalty before more steps.

**At the end:** against the start model at 2 frames (64 games); the same model read at delays 0 and 1 (RL at one delay may cost the others); **Dolphin league** at 2 frames against the roster's Yoshi rivals and anti-Yoshi agents.

## Result

**The 1,000 steps ran (12-03 to 12-05) and no policy step was undone.** Each update moved the policy by a KL of 0.00001 to 0.00003 after the first two (0.0003, 0.00015), Faynt's range. KL to the start model grew steadily to 0.30; entropy rose from 0.65 to 0.98. The unit was restarted three times by the machine and resumed.

Wins of 48 at 2 frames (`farm.rl_eval`; mean stock margin in brackets for the best and last checkpoint):

| Step | Phillip anti-Yoshi Fox | Phillip Yoshi | Phillip Master Fox | Faynt 10M Arena Yoshi | `yoshi-rl-1` Yoshi |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 4 | 5 | 0 |
| 100 | 1 | 1 | 19 | 12 | 0 |
| 200 | 5 | 5 | 25 | 20 | 0 |
| 300 | 3 | 6 | 28 | 25 | 0 |
| 400 | 2 | 6 | 26 | 21 | 0 |
| 500 | 2 | 7 | 28 | 29 | 0 |
| 600 | 6 | 10 | 31 | 33 | 0 |
| 700 | 7 (-1.46) | 13 (-1.00) | 36 (+0.85) | 31 (+0.48) | 0 (-3.40) |
| 800 | 5 | 12 | 28 | 24 | 0 |
| 900 | 6 | 15 | 32 | 25 | 0 |
| 1000 | 1 (-1.90) | 7 (-1.62) | 23 (+0.06) | 21 (-0.29) | 0 (-3.65) |

- **RL at 2 frames works on our model:** from 4 and 5 wins of 48 to 36 and 31 against Phillip's Master Fox and Faynt's Arena Yoshi by step 700.
- **It peaks around step 600 to 700 and falls back.** Training reward per minute says the same: -0.62 over the first 100 steps, 0.31 over steps 701 to 800, 0.17 over the last 100. Step 1000 is about where step 200 was. The cause is not found; the drift from the start model and the entropy were still rising.
- **The hardest opponents stay out of reach:** at most 7 of 48 against the anti-Yoshi Fox, 15 against Phillip's Yoshi, and none in 528 games against `yoshi-rl-1` at no delay.

**The matches of the end** (`train/own/eval-rl-d2.sh`, farm, 64 games each, 12-06):

| Match | Delay | Wins of 64 | Stocks a game |
|---|---|---|---|
| Step 700 against the start model | 2 | 62 | +2.11 |
| Step 1000 against the start model | 2 | 61 | +1.73 |
| Step 700 against the start model | 0 | 64 | +2.16 |
| Step 700 against the start model | 1 | 62 | +2.28 |
| Step 700 against `yoshi-rl-2-delay` step 125 (Faynt's line, E33's 2-frame level) | 2 | 1 | -2.48 |
| Step 700 against `yoshi-rl-1` step 1000 (Faynt's line, never trained with delay) | 2 | 15 | -0.95 |

- **RL at 2 frames cost nothing at delays 0 and 1:** step 700 beats its start model as clearly there as at 2.
- **Faynt's line is far ahead at the same 2 frames.** E33's checkpoint, 125 RL steps under delay on top of `yoshi-rl-1`, beat our best checkpoint 63 of 64. Against the evaluator's opponents at 2 frames it won 51 of 64 (anti-Yoshi Fox), 59 (Phillip's Yoshi) and 60 (Master Fox), where our step 700 won 7, 13 and 36 of 48.

**Dolphin league at 2 frames** (16 games against each, 12-06):

| Opponent | Our step 700 | `yoshi-rl-2-delay` step 125 |
|---|---|---|
| CPU 9 Fox | 15 | 16 |
| HAL's aMSa Yoshi | 14 | 16 |
| Phillip's Master Fox | 11 | 16 |
| Phillip's anti-Yoshi Fox | 0 | 14 |
| Phillip's Yoshi | 0 | 14 |
| **Elo (80 games)** | **672** | **1,391** |

Dolphin agrees with the farm. Our start model rated 520 with no delay, so RL added about 150 Elo. Faynt's line at 2 frames is second in the league, behind the same line at no delay (1,499).

## Verdict

- **RL at 2 frames works on our own model and holds at delays 0 and 1.** About 150 Elo in 700 steps at a third of Faynt's learning rate, no step undone.
- **It is not the route to the bot.** At the same 2 frames, Faynt's line (`yoshi-rl-2-delay` step 125) rates 1,391 against our 672 and wins 63 of 64 head to head. Faynt's Arena model carries Faynt's own RL; ours starts from imitation, and 1,000 of our steps do not make that up.
- **Next:** more RL on Faynt's line at 2 frames with the wider pool of E38, then the league at delays 1 to 3. `Faynt-yoshi-rl-2-d2` is the bot to beat.
- **Open on our model:** why it falls back after step 700, and why its first PPO step is 8 times Faynt's.
