#!/bin/bash
# Round 8: render the FINAL version on the Colab T4 (GPU=1). Resumable: skips outputs that exist.
cd /tmp/claude-0/s/502535891025/scratchpad
export GVAR=f GPU=1
FD=final_f T=tour_f
mkdir -p $FD $T
for v in mstudy bathfx gseat pseat pward master master2 kitchen stair1 gbath bath pbath bath2 office guest parents living dining handwash backyard pooja pooja_out terrace understair; do
  [ -f $FD/$v.png ] && continue
  python viz/render.py --view $v --res 1440x900 --samples 128 --out $FD 2>&1 | grep -E "Traceback|Error:|DONE"
done
for v in dining living; do
  [ -f $FD/${v}_eve.png ] && continue
  python viz/render.py --view $v --evening --res 1440x900 --samples 128 --out $FD 2>&1 | grep -E "Traceback|Error:|DONE"
done
for p in living dining kitchen understair guest gbath backyard lounge parents pdress pbath master mdress mbath balcony office bath2 terrace terrace2 pooja; do
  [ -f $T/pano_$p.png ] && continue
  python viz/tour.py pano $p --res 3072x1536 --samples 64 2>&1 | grep -E "DONE|Traceback|Error:"
done
for c in 0 1 2; do
  [ -f $T/cut_$c.png ] && continue
  python viz/tour.py cut $c --res 1920x1200 --samples 96 2>&1 | grep -E "DONE|Traceback|Error:"
done
echo R8ALLDONE
