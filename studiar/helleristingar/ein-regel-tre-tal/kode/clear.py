"""No joint in doubt: the same cut for carvings, sketches and living things. A joint is in doubt when two joints lie closer than t local half-breadths."""
import sys,pickle,json;sys.path.insert(0,'work')
from base import *;from core import code,loglik,fit1;from final import TAU;from again import shares;from again3 import shares2
def codes(f):
    R=pickle.load(open(f,'rb'));o=[]
    for r in R:
        m=r['m'][TAU];o.append((code(m['N'],m['E'],1.),code(m['N'],m['E'],1.5)))
    return o
if __name__=='__main__':
    rng=np.random.default_rng(0);G={}
    for n,f in (('sketches, all words','o_sketch'),('sketches 61-180, animals','o_fresh1'),('living things','o_organisms'),('random blobs','o_random')):
        T=pd.read_parquet(f'work/{f}.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});c=codes(f'work/{f}.pkl')
        if len(c)!=len(T): print('length',n,len(c),len(T));continue
        T['c1.0'],T['c1.5']=[x[0] for x in c],[x[1] for x in c];T=T[T.share>=.8];G[n]=T
        if f=='o_organisms': G['mammals']=T[T.set.str.contains('mammal')]
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];G['carvings']=E;G['carved humans']=E[E.family=='human'];G['carved animals']=E[E.family=='animal'];G['carved vessels']=E[E.family=='vessel'];G['carved symbols']=E[E.family=='symbol']
    P=shares2(12,.348,.155);fm=lambda O:fit1(lambda m:loglik(O,shares(12,m)),0.,.98,n=22);out={}
    for n,T in G.items():
        T=T[T.k_t33.between(6,12)]
        for c in ('all','c1.0','c1.5'):
            q=T if c=='all' else T[T[c]==T.cub_t33]
            if len(q)<40: print(f'{n:26s} {c:5s} n {len(q)}');continue
            O=tab(q);a=fit_alpha(O);m=fm(O);out[n+' | '+c]=dict(n=len(q),law=explained(O,LAW),alpha=a,by_alpha=explained(O,grow(a,12)),m=m,by_m=explained(O,shares(12,m)),by_steps=explained(O,P));r=out[n+' | '+c];print(f'{n:26s} {c:5s} n {len(q):6d} ({len(q)/len(T):.2f}) law {r["law"]:6.3f} alpha {a:.3f} ({r["by_alpha"]:.3f}) m {m:.3f} ({r["by_m"]:.3f}) steps {r["by_steps"]:.3f}')
    json.dump(out,open('work/clear.json','w'),indent=1)
