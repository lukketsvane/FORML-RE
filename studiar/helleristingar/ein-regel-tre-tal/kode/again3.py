"""Both chances read off the order of strokes, then the finished forms predicted with nothing fitted."""
import sys;sys.path.insert(0,'work')
from base import *;from again import moves,code;from core import fit1,loglik;from order import *
def shares2(hi,m,n,inner=False):
    """m: beside the last limb, n: on the last limb, otherwise equal chance. inner: also the chance that the new limb lands on an inner stretch, by k before the step"""
    S={((),()):1.};O={};I={}
    for k in range(4,hi+1):
        T={};s=0
        for t,p in S.items():
            near,all_=moves(t);w=[(q,p*m/2) for q in near]+[(all_[0],p*n)]+[(q,p*(1-m-n)/len(all_)) for q in all_]
            for q,x in w:
                T[q]=T.get(q,0)+x
                if inner and () not in q: s+=x
        S=T;I[k-1]=s;ix=index(k,True);v=np.zeros(len(ix))
        for t,p in S.items(): v[ix[code(t)]]+=p
        O[k]=v
    return (O,I) if inner else O
def fit2(k,b):
    """m and n by likelihood from steps: b 1 beside, 2 on the last, 0 elsewhere"""
    from scipy.optimize import minimize
    c=1/(2*k-3)
    def f(x):
        m,n=np.exp(x[0]),np.exp(x[1]);z=1+m+n;m,n=m/z,n/z;r=1-m-n;p=np.where(b==1,m+r*2*c,np.where(b==2,n+r*c,r*(1-3*c)));return -np.log(np.maximum(p,1e-12)).sum()
    x=minimize(f,(-1.,-2.),method='Nelder-Mead').x;m,n=np.exp(x);z=1+m+n;return m/z,n/z
if __name__=='__main__':
    H=pd.read_parquet('work/o_order.parquet');h=H[(H.beside>=0)&(H.k>=4)];m,n=fit2(h.k.to_numpy(float),h.beside.to_numpy());print(f'from the order of strokes: beside {m:.3f} on {n:.3f}')
    T=pd.read_parquet('work/o_sketch.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});T=T[T.share>=.8];O=tab(T);P,I=shares2(12,m,n,True)
    print('finished forms, nothing fitted: explained',round(explained(O,P),3),'misplaced',round(misplaced(O,P),3),'| law',round(explained(O,LAW),3),round(misplaced(O,LAW),3),'| best m alone .917 | alpha',round(explained(O,grow(fit_alpha(O),12)),3))
    h=H[H.k>=4];a=fit_alpha(O);print('lands on an inner stretch, by limbs so far:')
    for k in range(4,10): q=h[h.k==k];print(f'  {k} seen {1-q.limb.mean():.3f} (n {len(q)}) memory rule {I[k]:.3f} equal chance {(k-3)/(2*k-3):.3f} body-preferring rule {a*(k-3)/(a*(k-3)+(1-a)*k):.3f}')
    # what the same two numbers say about carvings
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup]
    for f in ('animal','human','vessel'): o=tab(E[E.family==f]);print(f,'explained by the two chances of the sketches',round(explained(o,P),3),'law',round(explained(o,LAW),3))
    o=tab(E);print('all carvings',round(explained(o,P),3),'law',round(explained(o,LAW),3))
