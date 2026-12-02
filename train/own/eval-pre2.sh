#!/bin/bash
# The end-of-run matches of the retrained base (docs/experiments/E39-own-muon-pretrain.md):
#   train/own/eval-pre2.sh RUN STEP            farm, 64 games a match
#   train/own/eval-pre2.sh RUN STEP dolphin    Dolphin league; needs vendor/Faynt-Tournament/weights/Faynt-RUN
# Name codes are for --delays 0,1,2,3,4 (`python -m own.data 0,1,2,3,4`): Master winner 35 + delay, pro winner
# 45 + delay. E35's base uses 14 (Master winner at no delay).
R=$(cd "$(dirname "$0")/../.." && pwd); K=$R/data/train/runs; O="items=4,own=1"
cd "$R/train" || exit 1
export PATH="$HOME/.local/bin:$PATH"  # uv, missing from a systemd unit's PATH
if [ "$3" = dolphin ]; then
  for o in cpu9-fox "faynt:10M-Base/FOX"; do
    DISPLAY=:99 uv run python -m meleebot.league play "faynt:$1,own=1,name=35,items=4/FOX" --opponents "$o" \
      --games 24 --parallel 4 2>&1 | grep " vs \|rror" | cut -c1-200
  done
  echo done; exit
fi
NEW="faynt:$K/$1/ckpt/step-$2"; OLD="faynt:$K/own-pre-10m-b/ckpt/step-0793457,name=14,$O"
run() {
  echo "== $1 vs $2"
  PYTHONPATH=. "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run "$1" "$2" --games 64 --lanes 32 2>&1 |
    grep -v Warn | tail -3 | sed "s|$K/||g"
}
for c in FOX YOSHI; do
  run "$NEW,name=35,$O/$c" "$OLD/$c"
  run "$NEW,name=35,$O/$c" "faynt:10M-Base/$c"
done
run "$NEW,name=45,$O/FOX" "faynt:10M-Base/FOX"
for d in 1 2 4; do run "$NEW,name=$((35 + d)),delay=$d,$O/YOSHI" "$NEW,name=35,$O/YOSHI"; done
echo done
