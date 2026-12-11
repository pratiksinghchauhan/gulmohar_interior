import glob, os, tarfile, subprocess
S='/tmp/claude-0/s/502535891025/scratchpad'
os.makedirs(S+'/pk', exist_ok=True)
from PIL import Image
n=0
for d in ('final_f','tour_f'):
    os.makedirs(f'{S}/pk/{d}', exist_ok=True)
    for f in sorted(glob.glob(f'{S}/{d}/*.png')):
        b=os.path.basename(f)[:-4]
        Image.open(f).convert('RGB').save(f'{S}/pk/{d}/{b}.jpg', quality=95, subsampling=0); n+=1
subprocess.run(f'cd {S}/pk && tar cf ../pk.tar final_f tour_f && cd .. && rm -f pkp_* && split -b 35m -d pk.tar pkp_ && ls -la pkp_* pk.tar', shell=True)
print('PACKED', n)
