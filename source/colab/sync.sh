#!/bin/bash
# push the scene code to the Colab session and unpack it at the same path
S=/tmp/claude-0/s/502535891025/scratchpad
cd $S && tar -czf x/colab/viz.tgz viz/*.py viz/*.json
colab upload -s $1 x/colab/viz.tgz /content/viz.tgz 2>&1 | tail -1
printf 'import subprocess\nprint(subprocess.run("cd /tmp/claude-0/s/502535891025/scratchpad && tar -xzf /content/viz.tgz && mkdir -p final_f tour_f chk/r7g x && ls viz | wc -l",shell=True,capture_output=True,text=True).stdout)\n' > x/colab/unviz.py
colab exec -s $1 -f x/colab/unviz.py --timeout 120 2>&1 | tail -1
