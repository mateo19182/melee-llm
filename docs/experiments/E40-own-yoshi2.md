---
id: E40
title: Our own model: Yoshi fine-tune of the retrained base
date: 2026-12-02
status: done
result: positive
verdict: adopted
runs: own-yoshi2-ft
prs: 141, 142
follows: E39, E36
---

## Question

[E39](E39-own-muon-pretrain.md) gave a base that is stronger than E35's and about 250 times less sensitive to weight changes. Does fine-tuning it on Yoshi's games give a better Yoshi than [E36](E36-own-yoshi.md)'s fine-tune at no delay, keep 1 or 2 frames of delay free, and keep the base's robustness? This model is where RL at Faynt's learning rate starts.

## Setup

`own.train own-yoshi2-ft --init` `own-pre2-10m/ckpt/step-0099182` with `--character YOSHI --boost 2 --scale 0.1 --frames 1e9 --val-every 500 --val-sixth 1 --ckpt-every 2500 --compile`:

- **Data** as E36: only Yoshi's side of the games with a Yoshi in them (73.5k sides, about 0.6 billion frames); games won by a Master or a pro are used twice per pass. Delays 0 to 4, one per window.
- **Budget:** 1 billion frames as E36, here 15,259 steps of 65,536 frames, about 3 hours.
- **Optimizer:** E39's (Muon and AdamW, weight decay on every parameter), new state, both learning rates at a tenth: 1% warm-up, then cosine from 10% to 1% of E39's peak. The base ended at 10%, so the fine-tune continues where it stopped. This is the shape of Faynt's own second stage, whose first round ran its multiplier from 0.1 down to 0.001 (paper, Expert stage).
- **Validation:** every Yoshi side of the validation split (754 windows), at every delay, with the health numbers.

What we leave out of Faynt's second stage: its staged data mix ending on Master winners only (Yoshi has too few), distillation from a larger model (we have none) and checkpoint selection by Master-winner loss.

## Judged by

**Validation on Yoshi at no delay** (`python -m own.check FOLDER --character YOSHI --val-sixth 1`), measured before the run:

| Model | Loss at delay 0 | Head input norm | KL from the nudge |
|---|---|---|---|
| E39 base, the start | 0.7917 (0.7915 at delay 4) | 2.09 | 0.0000025 |
| E35 base | 0.7879 | 119.8 | 0.00057 |
| E36 fine-tune | 0.7162 | 128.6 | 0.00059 |

- Loss below 0.7162. A loss that rises while the training loss falls means the Yoshi games are being memorised; then an earlier weight folder is the result.
- Head input norm at or below 10 and KL from the nudge at or below 0.00001.

**Farm, Yoshi, 64 games a match** (`train/own/eval-yoshi2.sh`), with the Master-winner and the pro-winner code:

- Against the E39 base as Yoshi (E36's fine-tune won 56 of 64 against its base).
- Against E36's fine-tune at no delay: level or better passes, 40 of 64 is clearly better.
- Against Faynt's 10M Base (E36: 62 to 64; the E39 base: 62).
- Delays 1, 2 and 4 against itself at no delay, and delay 2 against E36's fine-tune at no delay.

**Dolphin league** (the judge), Yoshi at no delay with the pro-winner code, 24 games each: CPU 9 and HAL's aMSa Yoshi (E36: 20 and 7).

## Result

**The run** ended on 12-03 at 01:20 at step 15,258 (1e9 / 65,536 rounds down), no rollbacks. It was killed twice on 12-02 (13:11 at step 9,400 and 17:27 at step 9,600) when the whole machine ran out of memory, and resumed from `last.pt` each time; the third start ran with 3 data workers and `Restart=on-failure` at unchanged speed (100,000 to 113,000 frames a second).

| Step | Validation on Yoshi at delay 0 | Delay 2 | Delay 4 | Head input norm | KL from the nudge |
|---|---|---|---|---|---|
| 0 (the base) | 0.7917 | 0.7915 | 0.7915 | 2.09 | 0.0000025 |
| 500 | 0.7361 | 0.7354 | 0.7357 | 2.25 | 0.0000027 |
| 2,500 | 0.7128 | 0.7121 | 0.7121 | 2.31 | |
| 5,000 | 0.7043 | 0.7034 | 0.7035 | 2.38 | |
| 9,500 | 0.6963 | 0.6956 | 0.6958 | 2.43 | 0.0000038 |
| 15,000 | 0.6936 | 0.6928 | 0.6931 | 2.50 | 0.0000043 |
| E36 fine-tune | 0.7162 | | | 128.6 | 0.00059 |

The loss fell throughout, so the Yoshi games were not memorised.

**Farm, Yoshi, 64 games a match, step 15,258** (log `/mnt/data/melee/runs/own-yoshi2-ft-final.log`):

| Fine-tune (code, delay) | Opponent | Won | Stocks a game |
|---|---|---|---|
| Master winner, 0 | The E39 base | 56 | +1.56 |
| Master winner, 0 | E36's fine-tune | 51 | +0.97 |
| Pro winner, 0 | The E39 base | 45 | +0.67 |
| Pro winner, 0 | E36's fine-tune | 43.5 | +0.75 |
| Master winner, 0 | Faynt 10M Base | 64 | +2.97 |
| Master winner, 1 | Itself at no delay | 28 | -0.23 |
| Master winner, 2 | Itself at no delay | 30 | -0.06 |
| Master winner, 4 | Itself at no delay | 20 | -0.59 |
| Master winner, 2 | E36's fine-tune at no delay | 47 | +0.84 |

**Dolphin league, Yoshi at no delay, 24 games each:**

| Code | CPU 9 | HAL's aMSa Yoshi | League Elo |
|---|---|---|---|
| Master winner (35) | 23 of 23 (one game did not connect to Dolphin) | 14 of 24, 0.71 to 0.63 stocks | 524 |
| Pro winner (45) | 23 of 24 | 5 of 24, 0.33 to 1.00 stocks | 306 |
| E36's fine-tune, pro winner (18) | 20 of 24 | 7 of 24 | 286 |

HAL's aMSa Yoshi stands at 432. The Master-winner match ran as the unit `own-yoshi2-ft-dolphin35` after the farm showed that code to be the stronger one; the script now uses it.

## Verdict

Adopted: `own-yoshi2-ft` step 15,258 with the Master-winner code is our Yoshi and RL's starting model.

- **Every bar passed.** Lower loss than E36's fine-tune, 51 of 64 against it in the farm, 64 of 64 against Faynt's Base, and the robustness of the base is kept (head input norm 2.5, KL from a nudge 0.0000043).
- **It is the first of our imitation Yoshis above HAL's aMSa Yoshi on Dolphin** (14 of 24, 524 Elo against 432). 24 games is a small sample; the rating will settle as it plays more of the league.
- **The name code matters now.** With five delays and this recipe the Master-winner code is far better than the pro-winner code (in E36 they played the same). The pro code's only Yoshi data is aMSa's games, read from few sources; use 35 + delay.
- **One or two frames of delay cost at most a quarter of a stock a game,** and at 2 frames it still beats E36's fine-tune at no delay 47 of 64.

Next: RL from this model at delay 0 to 2 with Faynt's learning rate, the test of the fragility fix.
