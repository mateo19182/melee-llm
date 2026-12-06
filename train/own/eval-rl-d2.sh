#!/bin/bash
# The matches of the end of the RL run at 2 frames (docs/experiments/E41-own-rl-d2.md), farm, 64 games each:
#   train/own/eval-rl-d2.sh
# Our name codes: Master winner 35 + delay. Faynt's models have no delay input and read their own last pad (own=1).
R=$(cd "$(dirname "$0")/../.." && pwd); K=$R/data/train/runs; O="items=4,own=1"
cd "$R/train" || exit 1
ours() { echo "faynt:$K/$1,name=$((35 + $2)),delay=$2,$O/YOSHI"; }
theirs() { echo "faynt:$K/$1,delay=2,own=1/YOSHI"; }
START=own-yoshi2-ft/ckpt/step-0015258; BEST=own-rl-d2/ckpt/step-00700; LAST=own-rl-d2/ckpt/step-01000
RL2=$(theirs yoshi-rl-2-delay/ckpt/step-00125); RL1=$(theirs yoshi-rl-1/ckpt/step-01000)
run() {
  echo "== $1 vs $2"
  PYTHONPATH=. "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run "$1" "$2" --games 64 --lanes 32 2>&1 |
    grep -v Warn | tail -3 | sed "s|$K/||g"
}
run "$(ours $BEST 2)" "$(ours $START 2)"
run "$(ours $LAST 2)" "$(ours $START 2)"
for d in 0 1; do run "$(ours $BEST $d)" "$(ours $START $d)"; done
# Faynt's line at the same 2 frames: E33's delay run at its 2-frame level, and E32's no-delay RL Yoshi
run "$(ours $BEST 2)" "$RL2"
run "$(ours $BEST 2)" "$RL1"
for p in phillip:fox_d18_vs_yoshi_v3/FOX phillip:yoshi_d18_ditto/YOSHI phillip:master/FOX; do run "$RL2" "$p"; done
echo done
