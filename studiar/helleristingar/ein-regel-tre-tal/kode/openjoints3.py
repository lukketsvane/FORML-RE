"""Alpha and the share of rows with every crowded joint left open and the joint sizes taken as given: no program has chosen an order anywhere."""
import sys,json;sys.path.insert(0,'work')
from openjoints2 import *
@lru_cache(None)
def classes(k,m): return [(d,np.array(I)) for d,I in sizes(k,m).items() if len(I)>1]
def loglik_in(O,C):
    """likelihood of the arrangement within each class of joint sizes"""
    s=0.
    for (k,m),o in O.items():
        p=C[(k,m)]
        for d,I in classes(k,m):
            x=o[I]
            if x.sum()>0: s+=float((x*np.log(np.maximum(p[I],1e-300)/max(p[I].sum(),1e-300))).sum())
    return s
G=np.round(np.arange(0,1.0001,.02),3);CA=None;CW=None
def grids():
    global CA,CW
    if CA is None: CA=[chances(grow(float(a),12)) for a in G];CW=[chances(rows(float(min(w,.999)))) for w in G]
def peak(L):
    """maximum of a parabola through the best grid point and its neighbours, and the interval where the likelihood is within 1.92"""
    i=int(np.argmax(L));x=G[i]
    if 0<i<len(G)-1:
        a,b,c=L[i-1],L[i],L[i+1];q=a-2*b+c;x=G[i]+.02*.5*(a-c)/q if q<0 else x
    ok=G[np.array(L)>max(L)-1.92];return float(x),float(ok.min()),float(ok.max())
def fit(O):
    grids();a=peak([loglik_in(O,c) for c in CA]);w=peak([loglik_in(O,c) for c in CW]);return a,w
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];E=E[E.half==int(sys.argv[1])]
    for n,q in [('all',E),('human',E[E.family=='human']),('person',E[E.mclass=='anthropomorph']),('animal',E[E.family=='animal']),('vessel',E[E.family=='vessel']),('symbol',E[E.family=='symbol']),('painted',E[E.technique=='painting']),('not painted',E[E.technique!='painting']),('caprid',E[E.mclass=='caprid']),('other four-legged',E[E.mclass=='quadruped_other']),('sun',E[E.mclass=='sun_wheel']),('rider',E[E.mclass=='rider']),('hunter',E[E.mclass=='hunter_warrior'])]:
        print(f'{n:18s}',' | '.join('%s a %.2f [%.2f-%.2f] w %.2f [%.2f-%.2f]'%((c,)+a+w) for c in ('c1.0','c1.5','c2.0') for a,w in [fit(seen(q,c))]),'| closed reading a %.2f'%fit_alpha(tab(q)),flush=True)
