"""Random sample of public-domain organism silhouettes, polite rate, 512 px rasters."""
import json,random,urllib.request as U,time,os,concurrent.futures as F,sys,io
B='https://api.phylopic.org';D='ext/phylopic'
def get(u,n=3):
    for a in range(n):
        try: return U.urlopen(U.Request(u,headers={'User-Agent':'shape-research/1.0'}),timeout=30).read()
        except Exception as e: err=e;time.sleep(1.5*(a+1))
    raise err
q='&build=564&filter_license_by=false&filter_license_nc=false&filter_license_sa=false'
C={'plant':('a10adc11-40d4-4b9e-8967-d995fdcd641a',8)}
rng=random.Random(7);meta={}
for name,(cl,np_) in C.items():
    h=json.loads(get(f'{B}/images?filter_clade={cl}{q}'));P=h['totalPages'];pages=rng.sample(range(P),min(np_,P));print(name,h['totalItems'],P,flush=True)
    for p in pages:
        d=json.loads(get(f'{B}/images?filter_clade={cl}{q}&page={p}&embed_items=true'))
        for x in d['_embedded']['items']:
            r=x['_links']['rasterFiles'][-1]['href'];meta.setdefault(x['uuid'],dict(url=r,name=(x['_links'].get('specificNode') or {}).get('title'),set=[]))['set'].append(name)
        time.sleep(.2)
json.dump(meta,open(f'{D}/meta_plant.json','w'));print(len(meta),'to fetch',flush=True)
def one(k):
    f=f'{D}/{k}.png'
    if not os.path.exists(f): open(f,'wb').write(get(meta[k]['url']))
    return 1
with F.ThreadPoolExecutor(4) as ex:
    ok=0
    for r in ex.map(lambda k:(one(k) if True else 0),list(meta)): ok+=r
print('ok',ok)
