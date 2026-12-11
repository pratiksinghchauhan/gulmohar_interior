"""tour/*.png -> site/tour/*.jpg ; cutaways auto-cropped to the house."""
from PIL import Image, ImageChops, ImageFilter
import glob, os
SUF = '_f' if os.environ.get('GVAR') == 'f' else ('_b' if os.environ.get('GBUDGET') == '1' else '')
S = '/tmp/claude-0/s/502535891025/scratchpad/tour' + SUF; D = '/tmp/claude-0/s/502535891025/scratchpad/site' + SUF + '/tour'
os.makedirs(D, exist_ok=True)
for f in sorted(glob.glob(S + '/cut_[0-2].png')):
    im = Image.open(f).convert('RGB')
    w, h = im.size
    bg = Image.new('RGB', im.size, im.getpixel((w // 2, 6)))
    diff = ImageChops.difference(im, bg).convert('L').filter(ImageFilter.MedianFilter(5)).point(lambda x: 255 if x > 40 else 0)
    bb = diff.getbbox() or (0, 0, w, h)
    if f.endswith('cut_2.png'): bb = (0, 290, w, h - 20)
    m = 40
    x0, y0, x1, y1 = max(0, bb[0] - m), max(0, bb[1] - m), min(w, bb[2] + m), min(h, bb[3] + m)
    # keep 16:9-ish minimum height
    im.crop((x0, y0, x1, y1)).save(f'{D}/{os.path.basename(f)[:-4]}.jpg', quality=86, optimize=True, progressive=True)
    print(os.path.basename(f), (x0, y0, x1, y1))
for f in sorted(glob.glob(S + '/pano_*.png')):
    Image.open(f).convert('RGB').save(f'{D}/{os.path.basename(f)[:-4]}.jpg', quality=82, optimize=True)
    print(os.path.basename(f))
