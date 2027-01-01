"""Weights for the drawings from the whole order of growth, not only from the finished form: how a drawing is built (limbs on the body, or on limbs) also decides whether it comes out clear."""
import sys;sys.path.insert(0,'work')
from sim import *
AL=np.array((.0,.2,.35,.5,.65,.8,.9,1.))
R=sims();H=pickle.load(open('work/hist.pkl','rb'));assert len(H)==len(R)==24000
# step from n limbs: kind 0 inner, 1 lone, 2 in a pair; L lone limbs before
def lp_al(h,al):
    s=0.
    for j,(kd,L) in enumerate(h):
        n=j+3;inn=n-3;t=n
        if al==0: w=[0.,1.,1.];tot=t
        elif al==1:
            if inn==0: w=[1.,1.,1.];tot=t
            else: w=[1.,0.,0.];tot=inn
        else: w=[al,1-al,1-al];tot=al*inn+(1-al)*t
        s+=np.log(max(w[kd],1e-300)/tot)
    return s
def lp_w(h,w):
    s=0.
    for j,(kd,L) in enumerate(h):
        n=j+3
        if n<4: s+=-np.log(3.);continue
        L_=L if n>4 else 0;s+=np.log((w if kd==1 and n>4 else 1.)/(w*L_+(2*n-3-L_)))
    return s
import os
P_='work/lpal.npy'
if os.path.exists(P_): LA=np.load(P_)
else: LA=np.array([[lp_al(H[i],a) for a in AL] for i in range(len(R))]);np.save(P_,LA)
MIX=np.log(np.exp(LA-LA.max(1,keepdims=True)).mean(1))+LA.max(1)
# steps as arrays for speed
MAXS=10;KD=np.full((len(R),MAXS),-1);LN=np.zeros((len(R),MAXS))
for i in range(len(R)):
    for j,(kd,L) in enumerate(H[i]): KD[i,j]=kd;LN[i,j]=L
def lpw(w):
    n=np.arange(MAXS)+3.;use=(KD>=0)&(n>=4);lone=np.where(n>4,LN,0);return np.where(use,np.where((KD==1)&(n>4),np.log(w),0.)-np.log(w*lone+2*n-3-lone),0.).sum(1)
def hw(w,base=None,pk=None,post=True):
    """history weights, then set so that the drawn forms follow the law exactly"""
    x=np.exp(lpw(w)-MIX);x=x if base is None else x*base
    if post: g=P5[wi(w)];n=np.bincount(R.ti,weights=x,minlength=NT);x=x*np.where(n>0,g/np.where(n>0,n,1),0)[R.ti]
    else: n=np.bincount(R.k,weights=x,minlength=13);x=x/n[R.k]
    if pk is None: pk=np.bincount(R.k,minlength=13)/len(R)
    return x*np.asarray(pk)[R.k]
if __name__=='__main__':
    t=np.array([lp_w(H[i],.3) for i in range(200)]);print('two ways of the same sum',np.abs(t-lpw(.3)[:200]).max())
    print('without setting the forms: w that fits the drawn forms, against w asked');print([(w,round(float(true_fit(R,hw(w,post=False))),2)) for w in (1/8,1/4,1/2,1,2,4,8)])
    c=R.clear.to_numpy();s6=c&(R.k_t33==6).to_numpy();p3=np.array([s and PAIR[6][r-OFF[6]]==3 for r,s in zip(R.ri,s6)]);t6=(R.k==6).to_numpy();tp=np.array([PAIR[k][IX[k][x]] for k,x in zip(R.k,R.true)])
    print('drawn w | clear, by drawn form | read clear | strict | all | n effective | read six: one in | law one in | clear of 100 drawn with six limbs: rows, pairs')
    rng=np.random.default_rng(3);out=[]
    for w in (1/32,1/16,1/9,1/8,1/6,1/4,1/3,1/2,1/2**.5,1,2**.5,1.75,2,3,4,8,16):
        x=hw(w);b=[]
        for _ in range(60): m=rng.multinomial(len(R),np.ones(len(R))/len(R)).astype(float);b.append(read_fit(R,hw(w,base=m)))
        lo,hi=np.percentile(b,[2.5,97.5]);r=lambda p:100*x[t6&(tp==p)&c].sum()/x[t6&(tp==p)].sum()
        out.append((w,true_fit(R,x,c),read_fit(R,x),lo,hi,read_fit(R,x,'strict'),read_fit(R,x,'in'),x[c].sum()**2/(x[c]**2).sum(),x[s6].sum()/x[p3].sum()));print('%.3f | %.2f | %.2f [%.2f %.2f] | %.2f | %.2f | %.0f | %.1f | %.1f | %.0f %.0f'%(*out[-1],(w+6)/w,r(2),r(3)),flush=True)
    pickle.dump(out,open('work/curve_hist.pkl','wb'))
