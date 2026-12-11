import subprocess
print(subprocess.run("cd /tmp/claude-0/s/502535891025/scratchpad && tar -xzf /content/viz.tgz && mkdir -p final_f tour_f chk/r7g x && ls viz | wc -l",shell=True,capture_output=True,text=True).stdout)
