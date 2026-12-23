"""How many figures have any order of joints to choose at all, by kind? And what could the order have held?"""
import sys,time;sys.dont_write_bytecode=True
t0=time.time();sys.path.insert(0,'work')
from joints import *
print('import',round(time.time()-t0,1))
E,M,C,S,Z=sets();print('sets',round(time.time()-t0,1))
c=E.catalogue;p=E.technique=='painting';Mm=M[M.set.str.contains('mammal')];Mo=M[~M.set.str.contains('mammal|plant')]
J=dict(ships=E[c=='bronze_age_ship'],goats=E[c=='caprid'],four=E[c=='quadruped_other'],painted=E[p],people=E[c=='anthropomorph'],allrock=E,mammals=Mm,otheranimals=Mo,chairs=C,thrown=pd.concat(Z.values()))
import pickle
N=LL.shape[1];nsets=np.zeros(N);H=np.zeros(N);Q=np.zeros(N);SET=np.zeros(N,int)-1;off=0
for g,ix,cc,pp,_ in CLS:
    pj=np.bincount(cc,weights=pp);q=pp/pj[cc];n=np.bincount(cc)
    h=np.bincount(cc,weights=-q*np.log2(q));nsets[ix]=n[cc];H[ix]=h[cc];Q[ix]=q;SET[ix]=off+cc;off+=len(n)
pickle.dump(dict(nsets=nsets,H=H,Q=Q,SET=SET,j={k:v.j.to_numpy() for k,v in J.items()}),open('work/room.pkl','wb'))
for n,q in J.items():
    j=q.j.to_numpy();ch=nsets[j]>1
    clr=(q['c1.0']==q['cub_t33']).to_numpy() if 'cub_t33' in q else np.zeros(len(j),bool)
    print(f"{n:13s} n {len(j):6d} | with an order to choose {ch.sum():6d} = {100*ch.mean():5.1f} of 100 | questions about order, by the count, per 100 figures {100*H[j].mean():5.1f} | clear {clr.sum():5d}, of them with a choice {100*ch[clr].mean() if clr.any() else 0:5.1f}, questions per 100 clear {100*H[j][clr].mean() if clr.any() else 0:5.1f}")
print(round(time.time()-t0,1))
