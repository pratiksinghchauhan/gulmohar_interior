# run a shell job on the Colab VM, streaming its output (keeps the exec alive)
import subprocess, os, sys
cmd = os.environ['JOB']
p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd='/tmp/claude-0/s/502535891025/scratchpad')
for line in p.stdout:
    if any(k in line for k in ('DONE', 'Error', 'Traceback', 'GPU', 'gpu fail', 'line ', 'JOB', 'Fra:1 ')) and 'CUEW' not in line:
        print(line.rstrip(), flush=True)
print('JOBEXIT', p.wait(), flush=True)
