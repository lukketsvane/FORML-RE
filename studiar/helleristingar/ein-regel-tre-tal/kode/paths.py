import json,gzip,glob,pickle,re,sys
V='/home/user/petroglyf.iverfinne.no/website/public/vector-data/'
idx=json.load(open(V+'index.json'))
P={}
for c in idx['chunks']:
    d=json.load(gzip.open(V+c['file'])); P.update(d)
print(len(P), 'missing', sum(r[0] not in P for r in idx['records']))
pickle.dump(P,open('work/paths.pkl','wb'),protocol=5)
import collections
cmd=collections.Counter(); n=0
for k,v in P.items():
    cmd.update(set(re.findall('[A-Za-z]',v[1]))-set('e'));
    n=max(n,len(v))
print(cmd, 'max tuple',n)
L=sorted(len(v[1]) for v in P.values()); print('path chars median',L[len(L)//2],'p95',L[int(.95*len(L))],'max',L[-1])
