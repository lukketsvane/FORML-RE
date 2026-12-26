"""What a fork weighs in the thinnest, the middle and the stoutest third of a crowd, and in crowds thrown by the count and drawn as thick"""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
from weight import *
Q=pd.read_pickle('v11/Q.pkl');Q['c1.0']=Q.cub_t33;Q['k_t33']=Q.k;MAN=['anthropomorph','hunter_warrior']
def three(n,q):
    z=pd.qcut(q.maxr,3,labels=False);o=[kind(n,q[z==t],'by',2000)[1] for t in range(3)];return f"{n:22s} {len(q):5d} | "+' | '.join(f"{int((z==t).sum()):4d} figures {x['w']:.2f} ({x['lo']:.2f} to {x['hi']:.2f})" for t,x in enumerate(o))
if __name__=='__main__':
    P=Q[Q.technique=='painting'];M=Q[Q.mclass.isin(MAN)];A=Q[Q.mclass.isin(['caprid','quadruped_other'])]
    J=[('animals',A),('paintings',P),('people',M),('paintings, Brandberg',P[P.br]),('paintings, elsewhere',P[~P.br]),('people, cut',M[M.technique!='painting']),('people, painted',M[M.technique=='painting']),('ships',Q[Q.mclass=='bronze_age_ship'])]
    print('thinnest, middle, stoutest third');print(*Parallel(3)(delayed(three)(n,q) for n,q in J),sep='\n')
    import pickle,glob
    cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked'];Z=pd.concat([pd.read_pickle('work/more.pkl')[cols],pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=cols).query('al==.5'),pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[]),columns=cols).query('al==1')],ignore_index=True)
    Z=Z[Z.kr.between(6,12)&(Z.c10==Z['read'])];Z=Z.assign(k_t33=Z.kr.astype(int),cub_t33=Z['read']);Z=Z[[c in IX[k] for c,k in zip(Z.cub_t33,Z.k_t33)]].reset_index(drop=True);Z['c1.0']=Z.cub_t33;Z['one']=range(len(Z));print('thrown by the count, drawn and read clear',len(Z))
    for n,q in (('animals',A),('paintings',P),('people',M)):
        e=[0,*np.quantile(q.maxr,[1/3,2/3]),9];o=[(len(z),kind(n,z,'one',2000)[1]) for z in (Z[(Z.maxr>=a)&(Z.maxr<b)] for a,b in zip(e,e[1:]))];print(f"as broad as the {n:10s} | "+' | '.join(f"{m:5d} thrown {x['w']:.2f} ({x['lo']:.2f} to {x['hi']:.2f})" for m,x in o))
