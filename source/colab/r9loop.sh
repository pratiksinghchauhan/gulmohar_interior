#!/bin/bash
cd /tmp/claude-0/s/502535891025/scratchpad
for i in 1 2 3 4 5 6 7 8; do
  timeout 2000 colab exec -s 4d011e -f x/colab/run.py --timeout 1800 --env "JOB=bash run_r9.sh" 2>&1 | tee -a x/r9gpu.txt
  grep -q R9ALLDONE x/r9gpu.txt && break
  echo "LOOP $i" | tee -a x/r9gpu.txt
  timeout 90 colab restart-kernel -s 4d011e >/dev/null 2>&1
done
echo LOOPEND | tee -a x/r9gpu.txt
