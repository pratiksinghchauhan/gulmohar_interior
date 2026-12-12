#!/bin/bash
cd /tmp/claude-0/s/502535891025/scratchpad
for i in 1 2 3 4 5 6 7 8; do
  timeout 2000 colab exec -s 61df4f -f x/colab/run.py --timeout 1800 --env "JOB=bash run_r10.sh" 2>&1 | tee -a x/r10gpu.txt
  grep -q R10ALLDONE x/r10gpu.txt && break
  echo "LOOP $i" | tee -a x/r10gpu.txt
  timeout 90 colab restart-kernel -s 61df4f >/dev/null 2>&1
done
echo LOOPEND | tee -a x/r10gpu.txt
