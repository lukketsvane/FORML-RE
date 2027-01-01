import sys;sys.path[:0]=['work','deep/places']
from hand import *
from joined import place
def auc(E,sets,base,R,rng,B=300,cap=6):
    srt=[np.sort(E[i][base[i]]) for i in range(len(E))];o={}
    for n,M in sets.items():
        s=np.full(len(E),np.nan)
        for i in range(len(E)):
            j=np.flatnonzero(M[i])
            if len(j) and len(srt[i])>9: s[i]=1-np.searchsorted(srt[i],E[i][j]).mean()/len(srt[i])
        t=pd.DataFrame({'s':s,'R':R}).dropna()
        if len(t)<20: continue
        a=t.groupby('R').s.agg(['sum','size']);w=np.minimum(a['size'],cap)/a['size'];S=(a['sum']*w).to_numpy();N=(a['size']*w).to_numpy();b=[S[k].sum()/N[k].sum() for k in rng.integers(len(S),size=(B,len(S)))];o[n]=(100*S.sum()/N.sum(),*(100*np.percentile(b,[2.5,97.5])),len(t),len(a))
    return o
def matched(E,sets,base,R,src,rng,B=300,cap=6,full=False):
    """as auc, but the likeness of j to i is judged among far figures out of the same archive as j"""
    u,c=np.unique(src,return_inverse=True);n=len(E);U=np.full((n,n),np.nan,np.float32)
    for i in range(n):
        for a in range(len(u)):
            f=np.sort(E[i][base[i]&(c==a)]);j=c==a
            if len(f)>=30: U[i,j]=1-(np.searchsorted(f,E[i][j])+np.searchsorted(f,E[i][j],'right'))/2/len(f)
    o={}
    for k,M in sets.items():
        X=np.where(M,U,np.nan);t=pd.DataFrame({'s':np.nanmean(X,1),'R':R}).dropna()
        if len(t)<20: continue
        a=t.groupby('R').s.agg(['sum','size']);w=np.minimum(a['size'],cap)/a['size'];S=(a['sum']*w).to_numpy();N=(a['size']*w).to_numpy();b=[S[x].sum()/N[x].sum() for x in rng.integers(len(S),size=(B,len(S)))];o[k]=(100*S.sum()/N.sum(),*(100*np.percentile(b,[2.5,97.5])),len(t),len(a))
    return (o,U) if full else o
def dist(Z): X=Z.to_numpy();X=X/X.std(0);return np.sqrt(((X[:,None]-X[None])**2).sum(-1))
def show(t,o):
    print(t)
    for n,v in o.items(): print(f'   {n:34s} {v[0]:.1f} [{v[1]:.1f} {v[2]:.1f}] n {v[3]} rocks {v[4]}')
if __name__=='__main__' and 'world' not in sys.argv:
    rng=np.random.default_rng(2);also_atlas()
    for kind in ('bronze_age_ship','anthropomorph'):
        q,D=nordic(0,kind);Z=looks(q);V=overlap(np.array([bits(i) for i in q.id]));tw=V>.75;np.fill_diagonal(tw,False);R=q.R.to_numpy();G={n:M&~tw for n,M in groups(q,D).items()};same=R[:,None]==R;print('twins on one rock',(tw&same).sum()//2,'on two',(tw&~same).sum()//2)
        base=G.pop('over 3 km');src=q.source.to_numpy();ss=src[:,None]==src;near=G['.05 to .3 km']|G['.3 to 1 km'];G['up to 1 km, same archive']=near&ss;G['up to 1 km, other archive']=near&~ss;G['same rock, other drawing, same archive']=G['same rock, other drawing']&ss;G['next rock (to .3 km), same archive']=G['.05 to .3 km']&ss;G['next rock, other archive']=G['.05 to .3 km']&~ss;G['1 to 3 km, same archive']=G['1 to 3 km']&ss;G['1 to 3 km, other']=G['1 to 3 km']&~ss;G['same rock, other archive']=G['same rock, other drawing']&~ss
        s=scenes().drop_duplicates('id').set_index('id').reindex(q.id);x=((s.x0+s.x1)/2).to_numpy();y=((s.y0+s.y1)/2).to_numpy();sz=np.maximum(s.x1-s.x0,s.y1-s.y0).to_numpy();P=np.hypot(x[:,None]-x,y[:,None]-y);sd=G['same drawing']&(s.scene.to_numpy()[:,None]==s.scene.to_numpy());P[~sd]=np.inf;c=sd.sum(1);rk=P.argsort(1).argsort(1);many=(c>=4)[:,None];G['nearest in a drawing of 5 or more']=sd&many&(rk==0);G['the farther half of such a drawing']=sd&many&(rk>=(c/2)[:,None])
        rs=np.abs(np.log(sz[:,None]/sz));G['same drawing, sizes within a tenth']=sd&(rs<.1);G['same drawing, sizes twice apart']=sd&(rs>np.log(2))
        show(kind+' all looks',matched(dist(Z),G,base,R,src,rng));show('  only what a pen cannot thicken: limbs, height, line, up, down',matched(dist(Z[['limbs','height','line','up','down','mean']]),G,base,R,src,rng));show('  without the number of limbs, within it',matched(dist(pd.DataFrame({c:Z[c]-np.polyval(np.polyfit(Z.limbs,Z[c],2),Z.limbs) for c in Z if c!='limbs'})),G,base,R,src,rng))
if __name__=='__main__' and 'world' in sys.argv:
    rng=np.random.default_rng(2);also_atlas()
    d=everything();d['place'],_=place(d);d=d[d.ok&(d.half2==0)&d.k.between(3,30)&(d['len']>0)&(d.maxr>0)&d.place.notna()]
    for kind in ('caprid','quadruped_other','anthropomorph','bronze_age_ship'):
        q=d[(d.mclass==kind)];n=q.place.value_counts();q=q[q.place.isin(n[n>=20].index)];q=q.sample(len(q),random_state=1);q=q[q.groupby('place').cumcount()<450].reset_index(drop=True);Z=looks(q);V=overlap(np.array([bits(i) for i in q.id]));tw=V>.75;np.fill_diagonal(tw,False);R=pd.factorize(q.rock)[0];p=pd.factorize(q.place)[0];sr=R[:,None]==R;np.fill_diagonal(sr,False);sp=(p[:,None]==p);src=q.source.to_numpy();ss=src[:,None]==src
        K=km(q.lat.fillna(0).to_numpy(),q.lon.fillna(0).to_numpy());G={'same rock':sr&~tw,'same place, other rock':sp&~(R[:,None]==R)&~tw,'same place, other book':sp&~ss&~tw,'other place, under 100 km':~sp&(K<100)&~tw,'100 to 1000 km':~sp&(K>=100)&(K<1000)&~tw,'1000 to 4000 km':~sp&(K>=1000)&(K<4000)&~tw,'over 4000':~sp&(K>=4000)&~tw}
        show(f'WORLD {kind} {len(q)} '+str(q.place.value_counts().head(12).to_dict()),auc(dist(Z),G,~sp,R,rng))
