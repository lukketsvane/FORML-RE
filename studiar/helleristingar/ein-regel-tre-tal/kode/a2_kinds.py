"""Every kind against drawings as thick as that kind and with as many limbs: the read weight turned back into a drawn weight; and what the count itself reads as."""
import sys,time;sys.path.insert(0,'work')
from mis import *
GW=np.array([1/64,1/32,1/16,1/9,1/6,1/4,1/3,1/2,1/2**.5,1,2**.5,2,3,4,8,16]);LW={w:np.exp(lpw(w)-MIX) for w in GW};RK=R.k.to_numpy();TI=R.ti.to_numpy();RI=R.ri.to_numpy();K1=R.k_t33.to_numpy()
def wts(w,base,pk):
    x=LW[w]*base;n=np.bincount(TI,weights=x,minlength=NT);g=P5[wi(w)];r=np.where(n>0,g/np.where(n>0,n,1),0);x=x*r[TI];s=np.bincount(RK,weights=x,minlength=13);return x*np.where(s>0,pk/np.where(s>0,s,1),0)[RK]
def limbs(w,base,want,sel):
    """true shares of limbs that give the wanted shares among those read clear"""
    pk=np.zeros(13);pk[5:]=1/8;x=wts(w,base,np.where(np.arange(13)>4,1.,0.));M=np.zeros((13,13));s=sel&(K1>=6)&(K1<=12);np.add.at(M,(RK[s],K1[s]),x[s])
    for _ in range(60):
        p=pk@M;pk=pk*(M@np.where(want>0,want/np.where(p>0,p,1),0));pk/=pk.sum()
    return pk
def curve(base,want,sel):
    y=[]
    for w in GW: x=wts(w,base,limbs(w,base,want,sel));y.append(fit(RI[sel],x[sel]))
    return np.maximum.accumulate(np.array(y))
def back(y,read):
    ly=np.log2(y)+np.arange(len(y))*1e-6;r=np.log2(read)
    if r<=ly[0]: return GW[0]*.99
    if r>=ly[-1]: return GW[-1]*1.01
    return 2**np.interp(r,ly,np.log2(GW))
def kinds():
    E=rock();E=E[E.k_t33.between(6,12)];br=E.source.astype(str).str.contains('brandberg')
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.k_t33.between(6,12)].copy();S=pd.read_parquet('work/o_sketch_open.parquet');S=S[(S.share>=.8)&S.k_t33.between(6,12)].copy();M['by']=M.key;S['by']=S.set
    for q in (M,S): q['clear']=q['c1.0']==q.cub_t33;q['strict']=q['c1.5']==q.cub_t33
    P=E.technique=='painting';H=E.mclass=='anthropomorph'
    return dict(ships=E[E.mclass=='bronze_age_ship'],goats=E[E.mclass=='caprid'],four=E[E.mclass=='quadruped_other'],painted=E[P],painted_else=E[P&~br],people=E[H],people_else=E[H&~br],mammals=M[M.set.str.contains('mammal')],others=M[~M.set.str.contains('mammal|plant')],sketches=S)
if __name__=='__main__':
    t0=time.time();sel=R.clear.to_numpy();J=kinds();names=sys.argv[1:] or list(J);rng=np.random.default_rng(11)
    print('kind | thickness (median, clear) | read w [95] | drawn w [95] | the count reads as [95] | six limbs: found one in, the count read by the program one in')
    for n in names:
        q=J[n];c=q[q.clear];want=np.bincount(c.k_t33,minlength=13)/len(c);b0=thick(R,q.maxr);i=idx(c.k_t33,c.cub_t33);r=fit(i);y=curve(b0,want,sel);one=y[list(GW).index(1.)]
        u,h=np.unique(np.asarray(c.by),return_inverse=True);X=np.zeros((len(u),n0));np.add.at(X,(h,i),1.);D_=[];O_=[];R_=[]
        for _ in range(30):
            rr=W[int(np.argmax(LP@X[rng.integers(len(u),size=len(u))].sum(0)))];yy=curve(b0*rng.multinomial(len(R),np.ones(len(R))/len(R)),want,sel);D_.append(back(yy,rr));O_.append(yy[list(GW).index(1.)]);R_.append(rr)
        ci_=lambda v:'[%.2f %.2f]'%tuple(np.percentile(v,[2.5,97.5]));x=wts(1.,b0,limbs(1.,b0,want,sel));s6=sel&(K1==6);p3=np.array([s and PAIR[6][z-OFF[6]]==3 for z,s in zip(RI,s6)]);six=c[c.k_t33==6];t=sum(PAIR[6][IX[6][z]]==3 for z in six.cub_t33)
        print(f"{n:12s} n {len(c)} | {q.maxr.median():.3f} {c.maxr.median():.3f} (drawings clear {np.average(R.maxr[sel],weights=x[sel]):.3f} mean, kind {c.maxr.mean():.3f}) | {r:.2f} {ci_(R_)} | {back(y,r):.2f} {ci_(D_)} | {one:.2f} {ci_(O_)} | {len(six)/max(t,1):.1f}, {x[s6].sum()/x[p3].sum():.1f} | n eff {x[sel].sum()**2/(x[sel]**2).sum():.0f} | {time.time()-t0:.0f}s",flush=True)
