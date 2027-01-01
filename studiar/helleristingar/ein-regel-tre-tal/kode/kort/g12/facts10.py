import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
Q=pd.read_pickle('v11/Q.pkl');man=['anthropomorph','hunter_warrior'];P=Q[Q.mclass.isin(man)];w=lambda q:round(float(W[best(vec(q))]),2)
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);m=E.mclass.str.replace(' ?','',regex=False);C=E[m.isin(man)&(E['c1.0']==E.cub_t33)]
def lim(q,by='source',B=6000,s=1):
    r=np.random.default_rng(s);H=np.array([vec(z) for _,z in q.groupby(by)]);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=B)@H;b=W[np.argmax(R@LT.T,1)];return len(H),np.percentile(b,[2.5,97.5]).round(2)
for s in (1,2,3): print(s,'names stand',w(P),lim(P,s=s),'| not Namibia',w(P[P.country!='NA']),lim(P[P.country!='NA'],s=s),'| all clear',w(C),lim(C,s=s))
print('by place, for Table 1: people',lim(P,'by'),'not Namibia',lim(P[P.country!='NA'],'by'))
Q['breadth']=Q.area/Q['len']**2 if 'len' in Q else np.nan
Q['b2']=Q.maxr*2/Q[['w','h']].max(axis=1)
for col in ('breadth','b2','flat','rough'):
    for nm,q in (('animals',Q[Q.mclass.isin(['caprid','quadruped_other'])]),('goats',Q[Q.mclass=='caprid']),('others',Q[Q.mclass=='quadruped_other']),('people',Q[Q.mclass.isin(man)])):
        t=pd.qcut(q[col].rank(method='first'),3,labels=['thin','middle','stout']);print(col,nm,{l:(int((t==l).sum()),w(q[t==l])) for l in ['thin','middle','stout']})
