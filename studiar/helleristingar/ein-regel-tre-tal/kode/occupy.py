"""How many different forms should turn up among N figures, if the count (with or without rows) is all there is? Uses only the number of figures at each number of limbs; the forms are not opened."""
import sys,json;sys.path.insert(0,'work')
from base import *;from fig_count import forks
from alpha import grow
rng=np.random.default_rng(20261222)
def occ(p,N,B=4000):
    x=rng.multinomial(N,p,size=B);d=(x>0).sum(1);return d.mean(),np.quantile(d,[.025,.975])
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet',columns=['share','media_type','mclass','dup','k_t33','half','source','site'] );E=D[usable(D)&~D.dup]
    n=E.k_t33.value_counts();W=.17;Y=grow(0.,16);out={}
    for k in range(6,17):
        N=int(n.get(k,0));F=forms(k,True);p=law(k,cubic=True);one=np.array([forks(c)==2 for c in F],float);m=(1-W)*p+W*one;u=np.ones(len(F))/len(F)
        a=occ(p,N);b=occ(m,N);c=occ(u,N);y=occ(Y[k],N);out[k]=dict(N=N,forms=len(F),count=[a[0],*a[1]],rows=[b[0],*b[1]],equal=c[0],yule=y[0])
        print(k,'figures',N,'forms',len(F),'| count %.1f [%d-%d]'%(a[0],*a[1]),'| with rows %.1f [%d-%d]'%(b[0],*b[1]),'| all equal %.1f'%c[0],'| Yule %.1f'%y[0],'| one axis by count %.3f'%p[one>0].sum())
    json.dump(out,open('work/occupy_pred.json','w'),indent=1)
