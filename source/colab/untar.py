import subprocess
print(subprocess.run("cd /content && cat part_* > assets.tar && ls -la assets.tar && cd /tmp/claude-0/s/502535891025/scratchpad && tar -xf /content/assets.tar && du -sh assets && rm /content/part_*",shell=True,capture_output=True,text=True))
