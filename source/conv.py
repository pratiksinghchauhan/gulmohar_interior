from PIL import Image
import os, glob
SUF = '_f' if os.environ.get('GVAR') == 'f' else ('_b' if os.environ.get('GBUDGET') == '1' else '')
src = '/tmp/claude-0/s/502535891025/scratchpad/final' + SUF; dst = '/tmp/claude-0/s/502535891025/scratchpad/site' + SUF + '/img'
os.makedirs(dst, exist_ok=True)
for f in glob.glob(src + '/*.png'):
    n = os.path.basename(f)[:-4]
    im = Image.open(f)
    if n.startswith('plan_'):
        im.convert('RGB').save(f'{dst}/{n}.png', optimize=True)
    else:
        im.convert('RGB').save(f'{dst}/{n}.jpg', quality=86, optimize=True, progressive=True)
print(sorted(os.listdir(dst)))
