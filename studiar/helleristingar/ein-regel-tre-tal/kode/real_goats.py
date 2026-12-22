"""Goats, sheep and their close kin among the outlines of real mammals: are they rows, as the carved goats are? Clear or not, since only two are clear. A carved goat with as many limbs, clear or not, stands beside each."""
import sys,json;sys.path.insert(0,'work')
from base import *
KIN=r'^(?:Capra|Ovis|Rupicapra|Oreamnos|Ammotragus|Hemitragus|Pseudois|Ovibos|Budorcas|Capricornis|Naemorhedus|Nilgiritragus|Myotragus|Arabitragus)\b'
one={k:forms(k,True)[int(np.argmin(feats(k,True)[:,2]))] for k in range(6,13)}
M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.set.str.contains('mammal')&M.k_t33.between(6,12)];q=M[M.name.fillna('').str.contains(KIN,regex=True)];x=int(sum(one[k]==c for k,c in zip(q.k_t33,q.cub_t33)))
D=pd.read_parquet('work/D.parquet');G=D[usable(D)&~D.dup&(D.mclass=='caprid')&D.k_t33.between(6,12)];p=G.assign(line=[one[k]==c for k,c in zip(G.k_t33,G.cub_t33)]).groupby('k_t33').line.mean();P=[float(p[k]) for k in q.k_t33];d=np.ones(1)
for v in P: d=np.convolve(d,[1-v,v])
r=dict(mammals=len(M),kin=len(q),names=sorted(q.name.tolist()),clear=int((q['c1.0']==q.cub_t33).sum()),on_one_line=x,carved_would_give=float(sum(P)),p=float(d[:x+1].sum()),carved=len(G));print(r);json.dump(r,open('work/real_goats.json','w'),indent=1)
