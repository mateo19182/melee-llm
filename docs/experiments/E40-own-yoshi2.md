---
id: E40
title: Our own model: Yoshi fine-tune of the retrained base
date: 2026-12-02
status: running
result: running
verdict: pending
runs: own-yoshi2-ft
prs: 141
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

## Verdict
