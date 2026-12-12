#!/bin/bash
# The late checkpoints of the no-delay RL run (docs/experiments/E44-own-rl-0.md) against a fixed panel, farm, no delay,
# 64 games each. Appends to /mnt/data/melee/runs/own-rate-ckpts.log; finished matches are skipped on a rerun.
#   train/own/rate-ckpts.sh
R=/home/mateo/projects/ai/melee-llm; K=$R/data/train/runs/ctl-own-6e5/ckpt; L=/mnt/data/melee/runs/own-rate-ckpts.log
cd "$R/train" || exit 1
for p in faynt:yoshi-rl-1-s1000/YOSHI faynt:10M-Arena/FOX faynt:yoshi-rl-1-s400/YOSHI; do
  for s in 1900 2000 1800 1875 1925 1950 1700 1850 1975 1600 1500; do
    grep -qs "step-0$s,.* against $p" "$L" && continue
    PYTHONPATH=. "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run "faynt:$K/step-0$s,name=35,items=4,own=1/YOSHI" "$p" \
      --games 64 --lanes 32 2>&1 | grep "of 64" | sed "s|$R/data/train/runs/||g" >> "$L"
  done
done
echo done >> "$L"
