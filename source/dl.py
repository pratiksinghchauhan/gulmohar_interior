import json, os, sys, urllib.request, concurrent.futures as cf
op=urllib.request.build_opener(); op.addheaders=[("User-Agent","Mozilla/5.0 (X11; Linux x86_64) interior-viz")]; urllib.request.install_opener(op)
BASE='/tmp/claude-0/s/502535891025/scratchpad/assets'
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path)>0: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(4):
        try:
            urllib.request.urlretrieve(url, path); return
        except Exception as e:
            err=e
    print('FAIL',url,err)
def files(aid):
    return json.load(urllib.request.urlopen(f'https://api.polyhaven.com/files/{aid}'))
def model(aid, res='1k'):
    f=files(aid)['gltf'][res]['gltf']
    d=f'{BASE}/models/{aid}'
    jobs=[(f['url'], f'{d}/{aid}.gltf')]
    for rel,v in f['include'].items(): jobs.append((v['url'], f'{d}/{rel}'))
    return jobs
def tex(aid, res='2k'):
    f=files(aid); d=f'{BASE}/tex/{aid}'; jobs=[]
    for key,name in [('Diffuse','diff'),('Rough','rough'),('nor_gl','nor'),('Displacement','disp'),('AO','ao'),('arm','arm')]:
        if key in f and res in f[key]:
            fmt='jpg' if 'jpg' in f[key][res] else list(f[key][res])[0]
            jobs.append((f[key][res][fmt]['url'], f'{d}/{name}.{fmt}'))
    return jobs
def hdri(aid,res='2k'):
    f=files(aid)['hdri'][res]['hdr']; return [(f['url'], f'{BASE}/hdri/{aid}.hdr')]
models=sys.argv[1].split(',') if sys.argv[1] else []
texs=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else []
hdris=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else []
jobs=[]
with cf.ThreadPoolExecutor(12) as ex:
    futs=[ex.submit(model,m) for m in models]+[ex.submit(tex,t) for t in texs]+[ex.submit(hdri,h) for h in hdris]
    for fu in futs:
        try: jobs+=fu.result()
        except Exception as e: print('ERR',e)
with cf.ThreadPoolExecutor(16) as ex:
    list(ex.map(lambda j: get(*j), jobs))
print('done',len(jobs))
