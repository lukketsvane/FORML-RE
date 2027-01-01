import sys;sys.path.insert(0,'work');sys.path.insert(0,'work');sys.argv=['x']
from draw import *
import pickle
from strung2 import S0,PR,KEY,cn
import pandas as pd
E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(6,12)].copy();E['q']=[KEY.get((int(k),cn(c))) for k,c in zip(E.k_t33,E['c1.0'])];E=E[E.q.notna()];E['s']=[q[0] for q in E.q];E['j']=[q[1] for q in E.q];E=E[E.s.map(lambda s:s in PR)];top=E.s.value_counts();s0=top.index[0]
q=E[E.s==s0].copy();q['mid']=q.j==int(np.argmin(PR[s0]));print(len(q),q.mid.sum(),PR[s0],q.k_t33.unique());q=q[(q.share>=.97)&(q.holes<=1)&(q.rough<1.12)] if 'rough' in q else q;print(len(q),q.mid.sum());q.to_pickle('work/strung0.pkl')
