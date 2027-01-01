"""The biggest sets of joints on rock, one by one: found against counted, with places kept whole."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from joints import *
from scipy.stats import chi2
import pickle
R=pickle.load(open('work/room.pkl','rb'));SET,Q,ns=R['SET'],R['Q'],R['nsets']
E,M,C,S,Z=sets();E['s']=SET[E.j.to_numpy()];X=E[ns[E.j.to_numpy()]>1];T=pd.concat(Z.values(),ignore_index=True);T['s']=SET[T.j.to_numpy()]
print('figures with a choice',len(X),'sets seen',X.s.nunique())
vc=X.s.value_counts();rng=np.random.default_rng(0)
def g(o,e): m=o>0;return 2*(o[m]*np.log(o[m]/e[m])).sum()
tot=0;df=0;rows=[]
for r,(s,n) in enumerate(vc.head(40).items()):
    ix=np.flatnonzero(SET==s);q=Q[ix];o=np.array([(X.j==i).sum() for i in ix],float);e=n*q;G=g(o,e);d=len(ix)-1
    t=np.array([(T.j==i).sum() for i in ix],float);Gt=g(t,t.sum()*q)
    # places kept whole: variance of found share of the first form
    tot+=G;df+=d;rows.append((G,d))
    if r<8:
        x=X[X.s==s];u,h=np.unique(x['by'],return_inverse=True);Y=np.zeros((len(u),len(ix)));np.add.at(Y,(h,np.searchsorted(ix,x.j.to_numpy())),1.)
        D=Y-Y.sum(1,keepdims=True)*q   # places times forms, centred on the count
        V=D.T@D;w=np.linalg.pinv(V[:-1,:-1]);dd=(o-e)[:-1];W=float(dd@w@dd)
        print(r+1,REV[ix[0]][0],'limbs n',n,'found',o.astype(int).tolist(),'counted',e.round(0).astype(int).tolist(),f'G {G:5.1f} df {d} p {chi2.sf(G,d):.1e} | places kept whole ({len(u)}): p {chi2.sf(W,d):.3f}','| thrown',t.astype(int).tolist(),f'p {chi2.sf(Gt,d):.3f}')
for m in (6,10,20,40):
    a=sum(x for x,_ in rows[:m]);b=sum(y for _,y in rows[:m]);print('first',m,'sets: G',round(a,1),'on',b,f'p {chi2.sf(a,b):.1e}','figures',int(vc.head(m).sum()))
a=sum(x for x,_ in rows[2:6]);
