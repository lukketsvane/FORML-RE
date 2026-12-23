"""Kind against country on the same figures; what one adds when the other is known; who carries the country's share."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng2 import *
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)]
def go(S,name,reps=3):
    S=S.reset_index(drop=True);R={}
    for c in (['mclass'],['country'],['mclass','country']): d,o=run2(S,sp,L,c,reps);R['+'.join(c)]=o['tilt+counts']
    b,K=R['mclass'];_,Q=R['country'];_,B=R['mclass+country'];rng=np.random.default_rng(1);W=rng.multinomial(d.P,np.full(d.P,1/d.P),size=2000).astype(float);s=lambda z:W@sumby(d.p,d.P,z)
    f=lambda x,n:'%s %.1f [%.1f to %.1f]'%(n,100*x.sum()/b.sum(),*(100*np.percentile(s(x)/s(b),[2.5,97.5])))
    print('##',name,'n',d.n,'places',d.P,'| of 100 questions:',f(b-K,'kind'),'|',f(b-Q,'country'),'|',f(b-B,'both'),'|',f(Q-K,'kind less country'),'|',f(Q-B,'kind, country known'),'|',f(K-B,'country, kind known'),round(time.time()-t0,1),flush=True)
    return d,b,K,Q,B
S=C[C.mclass.isin(KIND10)];d,b,K,Q,B=go(S,'ten kinds');E=d.E.reset_index(drop=True)
q=pd.DataFrame(dict(c=E.country,kind=E.mclass,s=b-Q));g=q.groupby('c').agg(n=('s','size'),sum=('s','sum'));g['part, %']=100*g['sum']/g['sum'].sum();print(g.sort_values('sum',ascending=False).round(1).head(8).to_string())
go(S[S.mclass!='bronze_age_ship'],'no ships');go(S[S.country.isin(['SE','NO','RU'])],'only Sweden, Norway, Russia (where the ships are)')
