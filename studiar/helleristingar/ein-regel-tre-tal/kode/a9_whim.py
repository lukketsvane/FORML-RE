"""Makers with whims: body or limbs. Exact, by growing (form, whim) together."""
import sys;sys.path.insert(0,'work')
from mlib import *
import numpy as np
T={k:table(k) for k in range(4,17)};IX={k:{r['code']:i for i,r in enumerate(T[k])} for k in T}
Mb={};Ml={}
for k in range(4,16):
    Mb[k]=np.zeros((len(T[k]),len(T[k+1])));Ml[k]=np.zeros_like(Mb[k])
    for i,r in enumerate(T[k]):
        A=read(r['code'])
        for u,v in stretches(A):
            tip=len(A[u])==1 or len(A[v])==1;(Ml if tip else Mb)[k][i,IX[k+1][canon(add(A,u,v))]]+=1
    Mb[k]/=k-3;Ml[k]/=k
P0={k:np.array([r['p'] for r in T[k]]) for k in T};ROW={k:np.array([r['row'] for r in T[k]]) for k in T}
beta=lambda k:(k-3)/(2*k-3)
def chain(rho,hi=12):
    """at each step the old whim is kept with chance rho, else a new one is drawn so that the makers as a whole give each stretch its share"""
    s={};p=np.zeros((2,1));p[0]=beta(4);p[1]=1-beta(4)
    for k in range(4,hi):
        p=np.stack([p[0]@Mb[k],p[1]@Ml[k]]);s[k+1]=p.sum(0)
        if k+1<hi:
            b=(beta(k+1)-rho*beta(k))/(1-rho) if rho<1 else None
            t=p.sum(0)
            if rho<1: p=np.stack([rho*p[0]+(1-rho)*b*t,rho*p[1]+(1-rho)*(1-b)*t])
    return s
def kept(q,hi=16):
    a=np.ones(1);b=np.ones(1);s={}
    for k in range(4,hi): a=a@Mb[k];b=b@Ml[k];s[k+1]=q*a+(1-q)*b
    return s
row=lambda s,k:float(s[k][ROW[k]].sum());tv=lambda s,k:float(abs(s[k]-P0[k]).sum()/2)
if __name__=='__main__':
    s=chain(0.);print('fresh whims equal the count, largest gap',max(abs(s[k]-P0[k]).max() for k in range(5,13)))
    print('fair share of body whims',{k:round(beta(k),3) for k in range(4,12)},'mean over steps 4-9 %.3f, 4-11 %.3f'%(np.mean([beta(k) for k in range(4,10)]),np.mean([beta(k) for k in range(4,12)])))
    print('all on limbs: rows',{k:round(100*row(kept(0.),k),2) for k in(6,8,10,12)},'count',{k:round(100*float(P0[k][ROW[k]].sum()),2) for k in(6,8,10,12)})
    for q in(.3,1/3,.35,.375,.4,.42,.5): s=kept(q);print('kept, body makers %.3f'%q,'rows of 100:',{k:round(100*row(s,k),1) for k in(6,7,8,9,10,11,12)},'of 100 misplaced at 10: %.0f, 12: %.0f'%(100*tv(s,10),100*tv(s,12)))
    print('whim kept with chance rho from limb to limb (fair as a whole at every step)')
    for rho in(0,.1,.25,.5,.75,.9,.95,1.): s=chain(rho);print('rho',rho,{k:round(100*row(s,k),1) for k in(8,10,12)},'misplaced',round(100*tv(s,10),1),round(100*tv(s,12),1))
    # a whim that looks at the figure: fair as a whole, but not among those with the same figure before them
    p={4:np.ones(1)}
    for k in range(4,12):
        r=p[k][ROW[k]].sum();bk=beta(k);pb=np.where(ROW[k],min(1,bk/r),0.) ;rest=bk-(p[k]*pb).sum()
        if rest>1e-12: pb=np.where(ROW[k],1.,rest/(1-r))
        p[k+1]=(p[k]*pb)@Mb[k]+(p[k]*(1-pb))@Ml[k];assert abs((p[k]*pb).sum()-bk)<1e-9
    print('fresh whims that look at the figure (body for rows first), rows of 100',{k:round(100*float(p[k][ROW[k]].sum()),1) for k in(6,8,10,12)})
    # who stands before a row
    for k in(8,10,12): b=.35/(.35+.65*row(kept(0.),k));print('kept whims .35: of those with a row at',k,'body makers %.2f'%b)
    # habits of the earlier draft: half favour the body 4:1 (per stretch), half the limbs 4:1
    def alpha(al):
        p=np.ones(1);o={}
        for k in range(4,12): p=(al*(k-3)*(p@Mb[k])+(1-al)*k*(p@Ml[k]))/(al*(k-3)+(1-al)*k);o[k+1]=p
        return o
    a,b=alpha(.8),alpha(.2);print('half .8, half .2: rows at 10: %.1f, 12: %.1f'%(50*(a[10][ROW[10]].sum()+b[10][ROW[10]].sum()),50*(a[12][ROW[12]].sum()+b[12][ROW[12]].sum())))
