"""What a doubter asked of the eighth round once both halves were open. Nothing here was predicted.
python deep/reach/doubts.py"""
from layers import *
from weight import CODE,IX,grow
CUT=set(json.load(open('work/named.json')));G=np.exp(np.linspace(np.log(.03),np.log(8),61));LG=[{k:np.log(np.maximum(v,1e-12)) for k,v in grow(float(w)).items()} for w in G]
def lands(name,q,B=2000,least=40):
    """does a pair weigh as much in every country? the gain of one weight for each over one for all, against whole sheets dealt anew among the countries"""
    q=q[q.k.between(6,12)];q=q[q.groupby('country').id.transform('size')>=least].reset_index(drop=True);b,names=pd.factorize(q.country);L=np.array([[l[k][IX[k][f]] for l in LG] for k,f in zip(q.k.astype(int),q.form)]);s,_=pd.factorize(q.rock.astype(str)+'#'+q.country.astype(str));f=np.unique(s,return_index=True)[1]
    def gain(b): t=np.zeros((len(names),len(G)));np.add.at(t,b,L);return t.max(1).sum()-L.sum(0).max(),G[t.argmax(1)]
    e,w=gain(b);r=np.random.default_rng(0);x=np.array([gain(r.permutation(b[f])[s])[0] for _ in range(B)]);print(f'{name}: {len(q)} people, gain {e:.1f}, by lot {x.mean():.1f}, chance {(1+(x>=e).sum())/(1+B):.4f};',', '.join(f'{names[i]} {w[i]:.2f} ({(b==i).sum()})' for i in np.argsort(w)))
if __name__=='__main__':
    d=pd.read_pickle('deep/reach/d.pkl');X=np.load('deep/reach/X.npy');p=d[d.mclass.isin(KINDS['people'])&d.k.between(6,12)];src=d.source.astype(str);cut=p.source.astype(str).isin(CUT);print(' '*34,' '.join(f'{s:>19s}' for s in STEPS))
    print('people',len(p),'of them in the 34 books whose names follow the outline',cut.sum(),'with a joint in doubt',(~p.clear).sum())
    for n,q in (('as read',p),('without the 34 books',p[~cut]),('clear',p[p.clear]),('clear, and the name stood in the check by eye',p[p.clear&(p.mclass=='anthropomorph')]),('clear, and the name fell',p[p.clear&(p.mclass=='anthropomorph ?')])):
        print(n,{f'{a} to {b}':int(q.k.between(a,b).sum()) for a,b in ((6,8),(8,12))});share(q,6,8)
        if 'name' not in n: share(q,8,12)
    say('people, as many limbs',Pairs(p.assign(all='x').reset_index(drop=True),pd.get_dummies(p.k).to_numpy(float),['all'],raw=True))
    g=d[d.mclass.isin(KINDS['goats'])]
    for n,q in (('goats',g),('goats without Syunik',g[g.source.astype(str)!='armenia-syunik'])): r=layers(q,6,8);print(f"{n}: strangers {100*r['far']:.1f}, the count {100*r['count']:.1f}, beyond it {100*(r['far']-r['count']):.1f} ({100*(r['far_l'][0]-r['count']):.0f} to {100*(r['far_l'][1]-r['count']):.0f})")
    u=(d.mclass=='bronze_age_ship').to_numpy();say('ships, likeness without a bar',Alike(d[u].reset_index(drop=True),lambda i,Y=X[u]:Y[i]@Y[i].T,['mclass']))
    t=good(pd.read_pickle('deep/ships/tboth.pkl'));t=t[(t.n>=8)&t.id.isin(set(d.id))];H=[np.log(np.asarray(h,float)) for h in t.h];print(len(t),'ships: any two strokes of one ship equally high %.3f'%np.mean([((abs(h[:,None]-h[None])<np.log(1.15)).sum()-len(h))/(len(h)*(len(h)-1)) for h in H]))
    lands('all people',p);lands('without the 34 books',p[~cut])
    for lo,hi in ((6,8),(8,12)): w={k:(lambda n:(n*(n-1)/2).sum())(p[p.k==k].groupby('rock').size().clip(upper=CAP)) for k in range(lo,hi+1)};a,b=grow(.6),grow(1.2);print(f'{lo} to {hi} limbs, a pair weighs .6 in one country and 1.2 in the next: neighbours have one form oftener than strangers by',round(sum(w[k]*.5*((a[k]-b[k])**2).sum() for k in w)/sum(w.values()),3))
    n=d.assign(at=d.lat.round(5).astype(str)+'/'+d.lon.round(5).astype(str)).groupby(['at','mclass','rock']).size().clip(upper=CAP).groupby(level=[0,1]).agg(lambda w:(w.sum()**2-(w**2).sum())/2).groupby(level=0).sum().sort_values(ascending=False);n=n/n.sum();print('the next sheet: five points on the map give',round(n[:5].sum(),2),'ten',round(n[:10].sum(),2),'the first alone',round(n.iloc[0],2),n.index[0])
    a=src.str.startswith(('archive','shfa'));print('sheets',d.rock.nunique(),'of them pages or plates of books',d[~a].rock.nunique())
