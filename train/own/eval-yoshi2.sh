#!/bin/bash
# The matches of the Yoshi fine-tune of the retrained base (docs/experiments/E40-own-yoshi2.md):
#   train/own/eval-yoshi2.sh RUN STEP            farm, 64 games a match
#   train/own/eval-yoshi2.sh RUN STEP dolphin    Dolphin league; needs vendor/Faynt-Tournament/weights/Faynt-RUN
# Name codes as in eval-pre2.sh: Master winner 35 + delay, pro winner 45 + delay; E36's fine-tune uses 14.
R=$(cd "$(dirname "$0")/../.." && pwd); K=$R/data/train/runs; O="items=4,own=1"
cd "$R/train" || exit 1
export PATH="$HOME/.local/bin:$PATH"  # uv, missing from a systemd unit's PATH
if [ "$3" = dolphin ]; then
  DISPLAY=:99 uv run python -m meleebot.league play "faynt:$1,own=1,name=35,items=4/YOSHI" \
    --opponents cpu9-fox,hal-amsa-yoshi --games 24 --parallel 4 2>&1 | grep " vs \|rror" | cut -c1-200
  echo done; exit
fi
NEW="faynt:$K/$1/ckpt/step-$2"; BASE="faynt:$K/own-pre2-10m/ckpt/step-0099182,name=35,$O/YOSHI"
OLD="faynt:$K/own-yoshi-ft/ckpt/step-0122070,name=14,$O/YOSHI"
run() {
  echo "== $1 vs $2"
  PYTHONPATH=. "$R/vendor/Faynt-Tournament/.venv/bin/python" -m farm.run "$1" "$2" --games 64 --lanes 32 2>&1 |
    grep -v Warn | tail -3 | sed "s|$K/||g"
}
for code in 35 45; do
  run "$NEW,name=$code,$O/YOSHI" "$BASE"
  run "$NEW,name=$code,$O/YOSHI" "$OLD"
done
run "$NEW,name=35,$O/YOSHI" "faynt:10M-Base/YOSHI"
for d in 1 2 4; do run "$NEW,name=$((35 + d)),delay=$d,$O/YOSHI" "$NEW,name=35,$O/YOSHI"; done
run "$NEW,name=37,delay=2,$O/YOSHI" "$OLD"
echo done
