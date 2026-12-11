import subprocess
print(subprocess.run("cd /tmp/claude-0/s/502535891025/scratchpad && grep -c \"round 8\" viz/house.py viz/furn.py && grep -c bathfx viz/render.py run_r8.sh",shell=True,capture_output=True,text=True).stdout)
