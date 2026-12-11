import subprocess
print(subprocess.run("ls /tmp/claude-0/s/502535891025/scratchpad; ls /tmp/claude-0/s/502535891025/scratchpad/viz | wc -l; nvidia-smi --query-gpu=name,utilization.gpu --format=csv",shell=True,capture_output=True,text=True).stdout)
