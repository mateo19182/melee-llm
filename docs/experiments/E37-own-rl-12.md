---
id: E37
title: Our own model: RL at 12 frames
date: 2026-11-28
status: done
result: 1,000 steps in 25 hours at learning rate 1e-5 (the first run at 1e-4 undid every step). At 12 frames step 1000 beats its start model 61 of 64 and E33's RL Yoshi 63 of 64, Phillip Gold 29 of 32 and Platinum 20 of 32, and Faynt Arena Yoshi 19 of 48 (start: 1); against Phillip's anti-Yoshi agents and Yoshi 3 of 144, losing by about a stock less. On Dolphin at 12 frames 24 of 24 against CPU 9, 19 of 24 against HAL's aMSa Yoshi, 539 Elo over 144 games
verdict: RL on our own model works and the gain is general, not only against the pool. With 12 frames of delay it now rates above HAL's aMSa Yoshi and Phillip's Platinum and Diamond tiers; Phillip's specialised agents are still far out of reach. The pool was too strong and the learning rate too low: E38 changes both
runs: own-rl-12, own-rl-12b
prs: 128, 132, 133, 134
follows: E36, E33
---

## Question

Stage 3 of the [plan](../own-model.md), the 12-frame branch first: does RL in the farm turn the Yoshi fine-tune (E36), which imitation trained at 12 frames from the start, into a bot that beats Phillip's agents at that delay? E33 tried the same RL from Faynt's no-delay model and needed about 450 steps for each extra frame; here the start model already plays at 12 frames (41 of 64 against E33's result) and has never won a game against Phillip's Yoshi.

## Setup

`farm.rl own-rl-12 --init` and `--ref` E36's `own-yoshi-ft/ckpt/step-0122070`, `--name 19 --items 4 --delay 12`, 1,000 steps (about 40 hours):

- **Delay:** 12 frames from the first step, no ladder. The model reads its own last pad.
- **Credit:** an action's advantage is the one measured on the frame it lands on (`--shift`, the default since PR #128). The value network reads the present state.
- **Penalty:** Faynt's two KL terms toward the start model at 0.003 each, as in E32 and E33.
- **Opponents:** the default pool of 64 lanes: 32 of self-play and 32 against Phillip's five anti-Yoshi agents and Phillip's Yoshi, which play at 18 frames.
- Everything else at the defaults of E32 (Faynt's 10M "leash" settings): 2,048 frames a lane per step, learning rate 1e-4, two PPO epochs.

Checked before launch (`--check`, 2 steps): the learner reproduces the actor's action probabilities to 3e-6.

### The first run did nothing (11-28)

`own-rl-12` ran 119 steps in 3 hours without changing the model. Each of its 96 policy updates moved the policy by a KL of 0.02 to 0.04, the guard undoes any step over 0.005, and so every one was undone: the weight folders at steps 25 to 100 are byte for byte the start model, and the step-100 evaluation repeated step 0 exactly. With Faynt's models the same learning rate (1e-4) moves the policy by about 0.0001 a step (E33); ours reacts some 200 times more strongly. Stopped and kept.

**`own-rl-12b`** is the same run with `--lr 1e-5`. Its first policy steps move the policy by 0.00001 to 0.00014 and are kept; the KL to the start model was 0.0005 after seven of them.

## Judged by

- **`farm.rl_eval` every 100 steps at 12 frames,** 48 games each against Phillip's anti-Yoshi Fox and Marth, Phillip's Yoshi and Faynt Arena Yoshi (which plays with no delay). The start model won 0 of 64 against Phillip's Yoshi.
- **Against the start model** at 12 frames, 64 games, at the end. Winning the pool while losing to the model it came from would mean it only learned the pool.
- **Training log:** win rate per opponent, and the KL to the start model (E33 ended at 0.33).
- **Dolphin league** for the best checkpoint, at 12 frames, against the roster's Yoshi rivals and anti-Yoshi agents.

A clear rise against Phillip within the first 300 steps means the run goes on to 1,000 and the no-delay branch follows the same recipe. No rise by step 300 means the pool is too strong to learn from, and the pool changes (weaker Phillip tiers, past versions of itself) before more steps.

## Result

**The run.** `own-rl-12b` finished its 1,000 steps on 11-29 at 13:20, 25 hours at about 90 seconds a step, with no restarts and no step undone. The KL to the start model grew steadily to 0.11 (E33 ended at 0.33) and each step moved the policy by about 0.00001.

**During the run, at 12 frames, 48 games each** (`farm.rl_eval`; wins, mean stock margin):

| Step | Phillip Fox | Phillip Yoshi | Phillip Marth | Faynt Arena Yoshi |
|---|---|---|---|---|
| 0 | 0, −3.40 | 0, −3.19 | 0, −3.33 | 1, −2.71 |
| 100 | 0, −3.10 | 0, −2.85 | 1, −2.73 | 2, −2.08 |
| 200 | 0, −2.88 | 0, −2.65 | 0, −2.85 | 5, −1.58 |
| 300 | 0, −2.96 | 0, −2.42 | 1, −2.73 | 4, −1.50 |
| 400 | 1, −2.54 | 0, −2.29 | 0, −2.83 | 9, −1.00 |
| 500 | 0, −2.75 | 0, −2.40 | 0, −2.90 | 8, −1.35 |
| 600 | 1, −2.52 | 1, −2.46 | 0, −2.94 | 10, −0.98 |
| 700 | 0, −2.65 | 0, −2.25 | 1, −2.58 | 12, −0.92 |
| 800 | 0, −2.73 | 0, −2.44 | 0, −2.81 | 11, −0.94 |
| 900 | 0, −2.65 | 2, −2.02 | 0, −2.62 | 19, −0.40 |
| 1000 | 1, −2.50 | 2, −1.96 | 0, −2.88 | 19, −0.58 |

At step 300 the margins had risen but the wins had not; the run went on because the trend was steady. In its own training games it won 1 of about 910 against Phillip's agents in steps 24 to 124 and 8 of about 740 in the last 100.

**Step 1000 in the farm at 12 frames** (now `train/own/eval-rl.sh`, which adds Diamond and Master as Fox; logs `/mnt/data/melee/runs/own-rl-12b-final.log` and `own-rl-12b-probe.log`):

| Opponent | Games | Wins | Stocks a game |
|---|---|---|---|
| Its start model (E36's fine-tune) | 64 | 61 | +2.12 |
| E33's `yoshi-rl-3-ladder` step 1795 | 64 | 63 | +2.17 |
| Phillip Silver, Fox | 32 | 32 | +2.25 |
| Phillip Gold, Fox | 32 | 29 | +1.78 |
| Phillip Platinum, Fox | 32 | 20 | +0.56 |
| Phillip Diamond, Marth | 32 | 19 | +0.53 |
| Faynt Arena Fox (no delay) | 32 | 0 | −3.31 |

**Dolphin league at 12 frames, 24 games each** (`train/own/eval-rl.sh own-rl-12b 01000 dolphin`, log `/mnt/data/melee/runs/own-rl-12b-dolphin.log`):

| Opponent | Wins | Stocks a game |
|---|---|---|
| CPU 9 (Fox) | 24 | +2.71 |
| HAL's aMSa Yoshi | 19 | +1.29 |
| Phillip Platinum, Fox | 15 | +0.50 |
| Phillip Diamond, Fox | 17 | +0.88 |
| Phillip's Yoshi | 1 | −2.29 |
| Phillip's anti-Yoshi Fox | 0 | −2.75 |

League rating 539 Elo over these 144 games (CPU 9 = 0; HAL's aMSa Yoshi 391, Phillip Diamond Fox 437, Phillip's Yoshi 932, Phillip's anti-Yoshi Fox 1,042).

The first league run was wrong: the Dolphin Faynt bot ignored `delay=12`, so the model was told it had 12 frames of delay while its pads landed at once, and it won 4 of 24 against CPU 9. PR #134 added the option; those 96 games were removed from the league (copy at `/mnt/data/melee/runs/league-games-before-rl12b-fix.jsonl`).

## Verdict

RL on our own model works. One day of it took the fine-tune from 262 Elo at no delay to 539 Elo at 12 frames, and the gain holds against opponents it never trained with (its start model, E33's Yoshi, HAL, Phillip's tiers), on Dolphin as in the farm.

- It is the first 12-frame Yoshi here that beats HAL's aMSa Yoshi, to which the fine-tune lost 17 of 24 at no delay.
- Phillip's specialised agents remain far above it: the rule's "clear rise against Phillip" showed up in the margins only. Half the pool was opponents it almost never beat, which is a poor signal to learn from.
- The learning rate that keeps steps under the guard (1e-5) moves the policy a tenth as much per step as Faynt's models move, and the run was still improving against Faynt Arena Yoshi when it ended.

E38 continues from step 1000 with Phillip's Platinum, Diamond and Master tiers in the pool and a learning rate of 3e-5. The no-delay branch waits for the recipe E38 settles.
