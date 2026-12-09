#!/bin/bash
# The matches of the end of the RL comparison (docs/experiments/E42-rl-control.md), farm, no delay, 64 games each:
#   train/own/eval-rl-control.sh
R=/home/mateo/projects/ai/melee-llm; K=$R/data/train/runs
cd "$R/train" || exit 1
ours() { echo "faynt:$K/$1,name=35,items=4,own=1/YOSHI"; }
START=$(ours own-yoshi2-ft/ckpt/step-0015258); EXPERT=faynt:10M-Expert/YOSHI
run() {
  echo "== $1 vs $2"
  PYTHONPATH=. "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run "$1" "$2" --games 64 --lanes 32 2>&1 |
    grep -v Warn | tail -3 | sed "s|$K/||g"
}
run "$(ours ctl-own-3e5/ckpt/step-00250)" "$START"
run "$(ours ctl-own-6e5/ckpt/step-00250)" "$START"
run "faynt:$K/ctl-expert/ckpt/step-00250/YOSHI" "$EXPERT"
echo done
