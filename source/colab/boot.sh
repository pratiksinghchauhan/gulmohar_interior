#!/bin/bash
# bootstrap a fresh Colab session $1: bpy, assets, scene code
S=$1; cd /tmp/claude-0/s/502535891025/scratchpad
colab exec -s $S -f x/colab/setup.py --timeout 900 2>&1 | tail -3
cd x/colab
for p in part_*; do for t in 1 2 3 4; do colab upload -s $S $p /content/$p 2>&1 | tail -1 | grep -q Uploaded && break; echo retry $p; sleep 5; done; done
cd ../..
colab exec -s $S -f x/colab/untar.py --timeout 600 2>&1 | tail -2
bash x/colab/sync.sh $S
echo BOOTDONE
