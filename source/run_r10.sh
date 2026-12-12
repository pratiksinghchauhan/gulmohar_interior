#!/bin/bash
# Classic toilets: re-render the toilet views of the FINAL version on the Colab T4 (GPU=1). Resumable.
cd /tmp/claude-0/s/502535891025/scratchpad
export GVAR=f GPU=1
FD=final_f T=tour_f
mkdir -p $FD $T
for v in gbath gvan bath bathfx pbath bath2; do
  [ -f $FD/$v.png ] && continue
  python viz/render.py --view $v --res 1440x900 --samples 128 --out $FD 2>&1 | grep -E "Traceback|Error:|DONE"
done
for p in gbath mbath pbath bath2; do
  [ -f $T/pano_$p.png ] && continue
  python viz/tour.py pano $p --res 3072x1536 --samples 64 2>&1 | grep -E "DONE|Traceback|Error:"
done
for c in 0 1 2; do
  [ -f $T/cut_$c.png ] && continue
  python viz/tour.py cut $c --res 1920x1200 --samples 96 2>&1 | grep -E "DONE|Traceback|Error:"
done
echo R10ALLDONE
