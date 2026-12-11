import subprocess
r = subprocess.run("pip install -q bpy==5.3.1 2>&1 | tail -3; mkdir -p /tmp/claude-0/s/502535891025/scratchpad; python -c 'import bpy;print(bpy.app.version_string)'", shell=True, capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-2000:])
