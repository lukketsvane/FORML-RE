"""All steps from drawings 1-180: the numbers of the habit, the weight of the body, and what comes after what. Description, not a test."""
import sys,json;sys.path.insert(0,'work')
from strict_test import *
A=pd.concat([pd.read_pickle(f'work/o_clear{i}.pkl') for i in (0,1,2)]).reset_index(drop=True);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];rng=np.random.default_rng(0);o={}
for n,H,C in (('all',A,E),('1.0',A[A.clear10==1],E[E['c1.0']==E.cub_t33]),('1.5',A[A.clear15==1],E[E['c1.5']==E.cub_t33])):
    h=habit(H);O=tab(C);P=two(h['w'],h['m1']);a,m=alpha(H);q=[alpha(H.iloc[rng.integers(0,len(H),len(H))])[0] for _ in range(60)];o[n]=dict(h,all_steps=len(H),alpha=a,alpha_lo=float(np.percentile(q,2.5)),alpha_hi=float(np.percentile(q,97.5)),from_strokes=explained(O,P),misplaced=misplaced(O,P),law=explained(O,LAW));print(n,{k:round(float(v),3) for k,v in o[n].items()},flush=True)
K=known(A).sort_values('j');S=[]
for _,g in K.groupby('key'): b,p=g.b.values,g.p.values;S+=[(b[i-1],b[i],p[i]) for i in range(1,len(g))]
S=np.array(S,float);o['after']={k:dict(n=int((S[:,0]==s).sum()),beside=float(S[S[:,0]==s,1].mean()),chance=float(S[S[:,0]==s,2].mean())) for s,k in ((0,'elsewhere'),(1,'beside'))};print(o['after']);o['steps']=len(A);o['sketches']=int(A.key.nunique());print(len(A),A.key.nunique());json.dump(o,open('work/pooled.json','w'),indent=1)
