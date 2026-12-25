"""The way of cutting out, tried on chairs that have been read already: photographs from the V&A itself against the cut-outs in the repository. No new chair is read here."""
import sys,json,os,urllib.request,time;from concurrent.futures import ThreadPoolExecutor
D='ext/museum/vam/';os.makedirs(D,exist_ok=True);UA={'User-Agent':'Mozilla/5.0 (research script)'}
import random
ids=[f[7:-7] for f in sorted(os.listdir(os.environ.get('STOLAR_NN','figures/stolar-nn'))) if f.startswith('objekt_O') and f[8].isdigit()];random.seed(3);ids=random.sample(ids,int(sys.argv[1]))
def one(i):
    try:
        x=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.vam.ac.uk/v2/museumobject/{i}',headers=UA),timeout=40).read());u=x['meta']['images']['_iiif_image'];b=urllib.request.urlopen(urllib.request.Request(u+'full/!900,900/0/default.jpg',headers=UA),timeout=60).read();open(D+i+'.jpg','wb').write(b);return i
    except Exception as e: return None
with ThreadPoolExecutor(8) as p: r=[x for x in p.map(one,ids) if x]
print('photographs',len(r),'of',len(ids))
