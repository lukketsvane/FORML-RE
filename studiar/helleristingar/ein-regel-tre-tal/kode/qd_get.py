"""First part of every category file of the public Quick, Draw! sketch set (stroke order kept)."""
import json,urllib.request as U,urllib.parse as P,concurrent.futures as F,os,time,sys
B='https://storage.googleapis.com';H={'User-Agent':'shape-research/1.0'}
def get(u,h={},n=4):
    for a in range(n):
        try: return U.urlopen(U.Request(u,headers={**H,**h}),timeout=40).read()
        except Exception as e: err=e;time.sleep(1.5*(a+1))
    raise err
d=json.loads(get(B+'/storage/v1/b/quickdraw_dataset/o?prefix=full/simplified/&maxResults=1000&fields=items(name,size)'))
C=sorted(x['name'].split('/')[-1][:-7] for x in d['items'] if x['name'].endswith('.ndjson'));print(len(C),'categories',flush=True)
def one(c):
    f='ext/quickdraw/'+c.replace(' ','_')+'.ndjson'
    if os.path.exists(f): return 0
    b=get(B+'/quickdraw_dataset/full/simplified/'+P.quote(c)+'.ndjson',{'Range':'bytes=0-419999'});b=b[:b.rfind(b'\n')+1];open(f,'wb').write(b);return b.count(b'\n')
with F.ThreadPoolExecutor(6) as ex: n=list(ex.map(one,C))
print('drawings',sum(n),'fewest per category',min(n))
