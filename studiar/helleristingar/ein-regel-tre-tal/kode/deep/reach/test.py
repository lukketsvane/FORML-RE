"""Round eight. By hand, by eye, by heart, by itself: how far does each kind of likeness reach? All as shares: of a hundred pairs so many are alike.
python deep/reach/test.py 0|1 reads one half of the rocks and says what it finds."""
from lib import *
import json,os
sys.path.insert(0,'deep/ships')
from stats import good,r1
from core import law
KINDS={'people':['anthropomorph','anthropomorph ?','hunter_warrior'],'goats':['caprid','caprid ?'],'ships':['bronze_age_ship','bronze_age_ship ?'],'other four-legged':['quadruped_other','quadruped_other ?']}
LANDS=['Africa','Asia','Europe','N America','S America','Oceania']
def load(h):
    """one half, without the drawings that stand in the database twice. what has a twin in the first half is left out of the second"""
    d=table(h);X=look(d)[1];e=table(0) if h==1 else None;t=twice(d,X,e,look(e)[1] if h==1 else None);print('half',h,len(d),'figures, drawn twice',int(t.sum()));return d[~t].reset_index(drop=True),X[~t]
def north(d):
    """Scandinavian archives where a rock has a point of its own on the map"""
    n=lambda v:v.map(lambda x:len(repr(float(x)).split('.')[1])).to_numpy();A=['archive:atlas','archive:shfa','archive:unimus','archive:wikimedia','archive:altarockart','archive:digitaltmuseum','shfa','shfa-hi']
    return d.country.isin(['SE','NO','DK']).to_numpy()&((pd.to_numeric(d.geo_precision_m,errors='coerce')<=50).to_numpy()|(d.source.isin(A).to_numpy()&(np.maximum(n(d.lat),n(d.lon))>=4)))
def hand(h,d,tol=1.15):
    """ships with eight strokes or more. two strokes are alike if they are equally high to within 15 of 100, each measured by the length of its ship"""
    f=f'deep/ships/t{h}.pkl'
    if os.path.exists(f): t=pd.read_pickle(f)
    else: from table import table as read;t=read(h)
    t=good(t);t=t[(t.n>=8)&t.id.isin(set(d.id))].reset_index(drop=True);t['rock']=d.set_index('id').rock.reindex(t.id).to_numpy();t['all']='x';H=[np.log(np.asarray(v,float)/L) for v,L in zip(t.h,t.L)];o={'steps':np.array([np.mean(np.concatenate([abs(v[l:]-v[:-l])<np.log(tol) for v in H if len(v)>l])) for l in range(1,7)])}
    v=np.concatenate(H).astype(np.float32);n=np.array([len(x) for x in H]);st=np.r_[0,np.cumsum(n)[:-1]];G=np.add.reduceat(np.add.reduceat((abs(v[:,None]-v[None])<np.log(tol)).astype(np.float32),st,0),st,1)/np.outer(n,n)
    print(len(t),'ships with eight strokes or more. two strokes 1 to 6 apart alike in height',o['steps'].round(3));o['two']=say('two strokes of two ships',Alike(t,lambda i:G[np.ix_(i,i)],['all']))
    r=np.random.default_rng(0);S=lambda V,l:np.mean([r1(x,l)-np.mean([r1(r.permutation(x),l) for _ in range(20)]) for x in (np.asarray(v,float) for v in V) if len(x)>l+4 and np.ptp(x)>0])
    for k,V in (('height',t.h),('breadth',t.w),('gap',[np.diff(c) for c in t.c])): o[k]=np.array([S(V,l) for l in (1,2,3)]);print(f'  {k} goes with the next, the next but one, the third, over the same shuffled',o[k].round(3))
    return o
def eye(d,X):
    """two of a kind are alike in look if they are as near as the nearest fifth of strangers of the kind"""
    T=nearest(d,X);o={};m=d.mclass.to_numpy();g=lambda u,**k:(lambda q,Y,c:Alike(q,lambda i:(Y[i]@Y[i].T)>=T[c[i[0]]],['mclass'],**k))(d[u].reset_index(drop=True),X[u],m[u])
    o['look']=say('alike in look',g(np.ones(len(d),bool)))
    for k,v in KINDS.items(): u=d.mclass.isin(v).to_numpy();o[k]=say(f'  {k}, {u.sum()}',g(u))
    for k in LANDS: u=(d.continent==k).to_numpy();o[k]=say(f'  {k}, {u.sum()}',g(u))
    u=north(d);print('Scandinavia: one sheet, another of the same rock (to 30 m), to 1 km, 1 to 3 km, farther');o['north']=say(f'  alike in look, {u.sum()}',g(u,edges=np.array([.03,1,3,21000.])));o['limbs']=say('as many limbs',Alike(d,lambda i:d.k.to_numpy()[i][:,None]==d.k.to_numpy()[i][None],['mclass']));return o
TABLES=['australia-port-hedland','pacific-vanuatu-melanesia','mont-bego','mallery-1886-1893','steward-1929','owens-valley-werlhof1965','holmberg-1848']
def beside(d,X,B=1000):
    """on one sheet, with one pen and one tracer: are two of a kind that stand near each other more alike than two that stand far apart? in the archives by their places on the drawing,
    without those that touch, in the books by their numbers on the page. books that set figures out by type are left out, and so are drawings that are nearly the same. against the same figures dealt out anew among the places"""
    Y=inkind(d,X);Y=Y/np.sqrt((Y**2).sum(1).mean());T=nearest(d,X);S=scenes().drop_duplicates('id').set_index('id').reindex(d.id)[['x0','y0','x1','y1']].to_numpy(float);num=pd.to_numeric(d.id.str.extract(r'(\d+)$')[0],errors='coerce').to_numpy(float);src=d.source.astype(str);arch=src.str.startswith(('archive','shfa')).to_numpy();r=np.random.default_rng(0);R=[]
    for (_,m),i in d[~src.isin(TABLES)].groupby(['rock','mclass']).groups.items():
        i=np.array(i);A=arch[i[0]];i=i[np.isfinite(S[i,0] if A else num[i])];n=len(i)
        if n<3: continue
        u,v=np.triu_indices(n,1);C=X[i]@X[i].T;K=Y[i]@Y[i].T;K[C>.95]=np.nan;K=np.where(np.isfinite(K),K,np.nanmean(K[u,v]) if np.isfinite(K[u,v]).any() else 0)
        if A: q=S[i];x,y=(q[:,0]+q[:,2])/2,(q[:,1]+q[:,3])/2;D=np.hypot(x[u]-x[v],y[u]-y[v]);k=(np.maximum(q[u,0],q[v,0])>np.minimum(q[u,2],q[v,2]))|(np.maximum(q[u,1],q[v,1])>np.minimum(q[u,3],q[v,3]))
        else: D=abs(num[i][u]-num[i][v]);k=D>0
        u,v,D=u[k],v[k],D[k]
        if len(D)<3: continue
        lo,hi=np.quantile(D,[1/3,2/3]);a,b=D<=lo,D>=hi;w=min(n,CAP);p=np.argsort(r.random((B,n)),1);f=lambda P:K[P[:,u[a]],P[:,v[a]]].mean(1)-K[P[:,u[b]],P[:,v[b]]].mean(1);E=(C>=T[m])&(C<=.95);R.append((A,w*(w-1)/2,f(np.arange(n)[None])[0],f(p),E[u[a],v[a]].mean(),E[u[b],v[b]].mean(),K[u[a],v[a]].mean(),K[u[b],v[b]].mean()))
    o=[]
    for t,k in (('all sheets',[1]*len(R)),('  drawings in archives',[x[0] for x in R]),('  pages of books',[not x[0] for x in R])):
        q=[x for x,y in zip(R,k) if y];w=np.array([x[1] for x in q]);w=w/w.sum();e=w@np.array([x[2] for x in q]);L=w@np.array([x[3] for x in q]);o+=[e,(1+(L>=e).sum())/(1+B)];print(f'{t}, {len(q)} groups: nearest third {w@[x[6] for x in q]:.3f}, farthest {w@[x[7] for x in q]:.3f}, difference {e:.3f}, by lot {L.mean():.3f}, chance {o[-1]:.4f}. alike of 100: {100*(w@[x[4] for x in q]):.1f} and {100*(w@[x[5] for x in q]):.1f}')
    return np.array(o)
def heart(d):
    """do two figures show the same thing? named kinds only"""
    m=d.mclass.str.replace(' ?','',regex=False).replace({'hunter_warrior':'anthropomorph'});u=~m.isin(['unclassified_motif','scene_composite']);o={}
    for n,k in (('what',u),('noships',u&~m.isin(['bronze_age_ship','stone_age_boat']))): o[n]=say({'what':'one thing drawn','noships':'  without ships'}[n],Pairs(d[k].assign(all='x').reset_index(drop=True),pd.get_dummies(m[k]).to_numpy(float),['all'],raw=True))
    return o
def share(q,lo,hi,B=300):
    """two of one kind with as many limbs: do they have one form? every number of limbs weighs as much at every step as on one sheet"""
    q=q[q.k.between(lo,hi)].reset_index(drop=True);C=[];L=[]
    for k,g in q.groupby('k'):
        if len(g)<10: continue
        p=Pairs(g.reset_index(drop=True).assign(all='x'),pd.get_dummies(g.form).to_numpy(float),['all'],raw=True);D=p.D.sum(0)
        if D[0]>0 and D[5]>0: C.append((p,D[0]));L.append((law(int(k),cubic=True)**2).sum())
    w=np.array([c[1] for c in C]);f=lambda V:np.array([(w*np.nan_to_num(V[:,j])).sum()/(w*np.isfinite(V[:,j])).sum() for j in range(6)]);e=f(np.array([p.at() for p,_ in C]));l=np.nanpercentile([f(np.array([p.at(np.random.default_rng(1000*j+i).poisson(1,p.K).astype(float)) for i,(p,_) in enumerate(C)])) for j in range(B)],[2.5,97.5],0);c=(w*L).sum()/w.sum()
    print(f'{lo} to {hi} limbs, one form             ',' '.join(f'{x:6.3f}({a:5.2f},{b:5.2f})' for x,a,b in zip(e,*l)),'by the count %.3f'%c,flush=True);return np.r_[e,c]
def dealt(d,lo=8,hi=12,B=200):
    """how often two of one kind with as many limbs from one sheet have one form, and the same when the forms are dealt out anew among the sheets of the book"""
    m=d.mclass.str.replace(' ?','',regex=False).replace({'hunter_warrior':'anthropomorph'});q=d.assign(m=m)[d.k.between(lo,hi)&~m.isin(['unclassified_motif','scene_composite','geometric'])].reset_index(drop=True);c=pd.factorize(q[['source','m','k']].astype(str).agg('|'.join,axis=1))[0];g=pd.factorize(pd.Series(c).astype(str)+'#'+q.rock.astype(str))[0];n=np.bincount(g);w=np.minimum(n,CAP).astype(float);W=np.where(n>1,w*(w-1)/2,0);F=pd.factorize(q.form)[0];K=F.max()+1
    def s(f): t=np.zeros(len(n));u,v=np.unique(g.astype(np.int64)*K+f,return_counts=True);np.add.at(t,u//K,v*(v-1.));return (np.where(n>1,t/np.maximum(n*(n-1.),1),0)*W).sum()/W.sum()
    r=np.random.default_rng(1);o=np.argsort(c,kind='stable');X=[]
    for _ in range(B): p=np.empty_like(F);p[o]=F[np.lexsort((r.random(len(c)),c))];X.append(s(p))
    e=s(F);x=np.array([e,np.mean(X),np.mean(np.array(X)>=e)]);print('8 to 12 limbs, two of a kind on one sheet, one form; dealt out anew; chance',x.round(3));return x
def run(h):
    d,X=load(h);print(len(d),'figures on',d.name.nunique(),'rocks and pages,',d.rock.nunique(),'sheets,',d.mclass.nunique(),'kinds');print(' '*34,' '.join(f'{s:>19s}' for s in STEPS));out=hand(h,d);out.update(eye(d,X));out['beside']=beside(d,X);out.update(heart(d));p=d[d.mclass.isin(KINDS['people'])];print('two people with as many limbs');out['few']=share(p,6,8);out['many']=share(p,8,12);out['dealt']=dealt(d);json.dump({k:np.asarray(v,float).tolist() for k,v in out.items()},open(f'deep/reach/out{h}.json','w'));return out
def verdict(o):
    s=o['steps'];l=o['look'];f=.2;n=o['north'];w=o['what'];r=[
     ('1  by hand: two strokes side by side on a hull are alike in height 55 to 72 times in 100, and two that are three apart at least 5 times fewer',.55<=s[0]<=.72 and s[0]-s[2]>=.05,s[:3]),
     ('2  by hand: two strokes of two ships on one sheet are alike at most 33 times in 100',o['two'][0]<=.33,o['two'][:1]),
     ('3  by hand: over the same strokes shuffled, a stroke goes with the next in height by at least .15 and in breadth by at least .07, and with the next but one by less than half of that',o['height'][0]>=.15 and o['breadth'][0]>=.07 and o['height'][1]<o['height'][0]/2 and o['breadth'][1]<o['breadth'][0]/2,np.r_[o['height'][:2],o['breadth'][:2]]),
     ('4  by eye: two of a kind on one sheet are alike in look 28 to 40 times in 100, where strangers are 20 times',.28<=l[0]<=.40,l[:1]),
     ('5  by eye: on another sheet from the same place less than half of that surplus is left',l[1]-f<(l[0]-f)/2,l[1:2]),
     ('6  by eye: at 400 to 1,000 km it is 16 to 26',.16<=l[4]<=.26,l[4:5]),
     ('7  by eye: people, goats, ships and other four-legged animals are each alike on one sheet at least 5 times in 100 more than on the next of the place',all(o[k][0]-o[k][1]>=.05 for k in KINDS),np.concatenate([o[k][:2] for k in KINDS])),
     ('8  by eye: so they are, by any margin, on each of six continents',all(o[k][0]>o[k][1] for k in LANDS),np.concatenate([o[k][:2] for k in LANDS])),
     ('9  by eye: in Scandinavia, on one sheet at least 28, on another rock within a kilometre at most 26, and on another sheet of the same rock between the two',n[0]>=.28 and n[2]<=.26 and n[0]>n[1]>n[2],n),
     ('10 by eye: on one sheet, with one pen and one tracer, the nearest third of the pairs are more alike than the farthest third, more than 95 of 100 deals of the same figures among the same places would give',o['beside'][0]>0 and o['beside'][1]<.05,o['beside'][:2]),
     ('11 by heart: two figures on one sheet show the same thing at least 50 times in 100',w[0]>=.5,w[:1]),
     ('12 by heart: to 100 km and from 100 to 400 km at least 10 times in 100 more than beyond 1,000 km',min(w[2:4])-w[5]>=.10,w[[2,3,5]]),
     ('13 by heart: at 400 to 1,000 km at least 8 times in 100 fewer than at 100 to 400 km',w[3]-w[4]>=.08,w[3:5]),
     ('14 by itself: two people with six to eight limbs, as many, share a form as often on one sheet as when more than 1,000 km apart, to within 5 of 100, and there as often as the count says, to within 6',abs(o['few'][0]-o['few'][5])<=.05 and abs(o['few'][5]-o['few'][6])<=.06,o['few'][[0,5,6]]),
     ('15 by itself: so do people with eight to twelve limbs, to within 8 and 6',abs(o['many'][0]-o['many'][5])<=.08 and abs(o['many'][5]-o['many'][6])<=.06,o['many'][[0,5,6]]),
     ('16 by eye, a little, in form as well: with eight to twelve limbs two of a kind on one sheet share a form oftener than if the forms were dealt out anew in the book, by 1 of 100 or more',o['dealt'][0]-o['dealt'][1]>=.01,o['dealt'])]
    for n,ok,v in r: print('HELD ' if ok else 'FELL ',n,np.round(v,3))
    print(sum(x[1] for x in r),'of',len(r),'held')
if __name__=='__main__': verdict(run(int(sys.argv[1])))
