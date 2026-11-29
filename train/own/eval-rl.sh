#!/bin/bash
# End-of-run matches of an RL run at 12 frames (docs/experiments/E37-own-rl-12.md, E38):
#   train/own/eval-rl.sh RUN STEP        e.g. train/own/eval-rl.sh own-rl-12b 01000
# 64 farm games against the fine-tune it descends from and E33's RL Yoshi, then 32 against Phillip's tiers.
# `eval-rl.sh RUN STEP dolphin` plays the Dolphin league instead (24 games each); it needs
# vendor/Faynt-Tournament/weights/Faynt-RUN -> the checkpoint.
R=$(cd "$(dirname "$0")/../.." && pwd); K=$R/data/train/runs; O="name=19,delay=12,items=4,own=1"
cd "$R/train" || exit 1
if [ "$3" = dolphin ]; then
  DISPLAY=:99 uv run python -m meleebot.league play "faynt:$1,own=1,name=19,delay=12,items=4/YOSHI" --games 24 --parallel 4 \
    --opponents cpu9-fox,hal-amsa-yoshi,phillip-yoshi-ditto,phillip-fox-vs-yoshi,phillip-plat-fox,phillip-diamond-fox
  exit
fi
run() {
  PYTHONPATH=. MELEE_WEB_DATA=$R/data "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run \
    "faynt:$K/$1/ckpt/step-$2,$O/YOSHI" "$3" --games "$4" --lanes 32 2>&1 | grep -v Warn | tail -1 | sed "s|$K/||g"
}
run "$1" "$2" "faynt:$K/own-yoshi-ft/ckpt/step-0122070,$O/YOSHI" 64
run "$1" "$2" "faynt:$K/yoshi-rl-3-ladder/ckpt/step-01795,delay=12,own=1/YOSHI" 64
for o in silver/FOX gold/FOX plat/FOX diamond/FOX diamond/MARTH master/FOX; do run "$1" "$2" "phillip:$o" 32; done
run "$1" "$2" "faynt:10M-Arena/FOX" 32
echo done
