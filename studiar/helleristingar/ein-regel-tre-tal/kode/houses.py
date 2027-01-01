"""What buildings are for, weighed. Plans with six to twelve limbs from OpenStreetMap, read by city.py. usage: houses.py <file with one city a line> ; prints the outcome of each prediction."""
import sys,os;sys.path.insert(0,'work')
from joints import *
from function import table
from joblib import Parallel,delayed
SEEN='Berlin Karlsruhe Konstanz London Muenchen NewYork Oranienburg Rotterdam Stuttgart Utrecht Wuerzburg Wuppertal'.split()
def broad(f,keep):
    """greatest breadth of the body over the length of the plan, as for the figures: read again from the outline"""
    import city as C
    d=pickle.load(open(f,'rb'));o={}
    for r in d['read']:
        if r['id'] in keep:
            t=C.Tree(C.body(C.draw(np.asarray(r['xy'],float)),2)[0]);t.prune(C.TAU*C.S,1.);o[r['id']]=float(max(t.N[u][2] for u in t.inc if t.inc[u]))/C.S
    return o
def plans(cities):
    F=[f'city/read/{c}.pkl' for c in cities];T=table(F);q=T[T.k_t33.between(6,12)&(T.largest>.8)].copy();q['c2.0']=q['c1.5'];q['j']=oid(q);q=q[q.j>=0];q['use']=q.use.fillna('not known');m={}
    for o in Parallel(3)(delayed(broad)(f,set(q.id[q.city==c])) for f,c in zip(F,cities)): m.update(o)
    q['maxr']=q.id.map(m);return q
def thrown():
    T=pd.concat(sets()[4].values(),ignore_index=True);T['clear']=T['c1.0']==T.read;return T
def beside(q,P,B=200,seed=1):
    """the weight read from lines thrown at equal chance that are as broad and have as many limbs (the nearest eight)"""
    r=np.random.default_rng(seed);pool={k:g for k,g in P.groupby('k_t33')};ix=[]
    for k,m in zip(q.k_t33,q.maxr):
        g=pool[k];ix.append(g.j.to_numpy()[np.argsort(abs(np.log(g.maxr.to_numpy()/m)))[:8]])
    I=np.array(ix);b=[W[int(np.argmax(LL[:,I[np.arange(len(I)),r.integers(8,size=len(I))][r.integers(len(I),size=len(I))]].sum(1)))] for _ in range(B)];return W[int(np.argmax(LL[:,I.ravel()].sum(1)))],*np.percentile(b,[2.5,97.5])
def ratio(z,a,b,m=5):
    """how many times heavier a pair is in use a than in use b of the same city; 95 per cent interval from the likelihood"""
    R=np.exp(np.arange(-2.5,5.01,.05));lW=np.log(W[1:]);L1=LL[1:];tot=np.zeros(len(R));C=0
    for c,g in z.groupby('city'):
        x,y=g[g.use.isin(a)],g[g.use.isin(b)]
        if len(x)<m or len(y)<m: continue
        C+=1;Lx=L1[:,x.j].sum(1);Ly=L1[:,y.j].sum(1);tot+=np.array([np.max(Ly+np.interp(lW+np.log(t),lW,Lx,left=-1e9,right=-1e9)) for t in R])
    if not C: return None
    s=tot-tot.max();ok=R[s>-1.92];return float(R[np.argmax(tot)]),float(ok.min()),float(ok.max()),C
def spared(z):
    """questions per 100 plans, learnt in the other cities: the count, one weight for all, one weight for each use"""
    lw=LL/np.log(2);b=np.zeros(3)
    for c in z.city.unique():
        a=z[z.city!=c];t=z[z.city==c];all_=LL[:,a.j].sum(1);b[0]-=lw[ONE][t.j].sum();b[1]-=lw[int(np.argmax(all_))][t.j].sum()
        for u,s in t.groupby('use'): b[2]-=lw[int(np.argmax(LL[:,a.j[a.use==u]].sum(1)+all_*5/len(a)))][s.j].sum()
    return 100*b/len(z)
def verdict(q,P):
    """the five predictions of forehandsregistrering-6.md"""
    r=ratio(q,['school'],['flats']);print('V  same city, school over flats: x%.2f [%.2f %.2f] in %d cities ->'%r,'held' if r[0]>=2 else 'fell')
    s=q[q.use.isin(['school','hospital','church'])];w=fit(s,'city',200);b=beside(s,P);x=w['w']/b[0];print(f"W  schools, hospitals and churches {say(w)}; lines thrown, as broad {b[0]:.2f} [{b[1]:.2f} {b[2]:.2f}]; ratio {x:.2f} ->",'held' if .6<=x<=1.6 else 'fell')
    a,b=(fit(q[q.use==u],'city',200) for u in ('terrace','flats'));print('X  terraces',say(a),'| flats',say(b),'->','held' if a['w']<=.15 and b['w']<=.5 else 'fell')
    def part(z): r=split(z.j.to_numpy(),200);a,b=r['joints']['bits'],max(r['strung']['bits'],0);return 100*a/(a+b),r['strung']['p']
    A=part(q);n=q.use.value_counts();G={u:part(q[q.use==u]) for u in n.index if n[u]>=200 and u!='not known'};print('Y  in the joints: all %.1f (stringing p %.3f)'%A,'|',', '.join('%s %.1f (p %.3f)'%(u,*v) for u,v in G.items()),'->','held' if A[0]>=95 and min(v[0] for v in G.values())>=90 else 'fell')
    k=q[q.use.isin(['terrace','flats','office','school','hospital','church'])];s=spared(k);x=100*(s[1]-s[2])/s[1];print(f"Z  the use spares {x:.1f} of 100 ({s[0]:.1f}, {s[1]:.1f}, {s[2]:.1f} for 100 plans, n {len(k)}) ->",'held' if 4<=x<=14 else 'fell')
if __name__=='__main__':
    cities=[c for c in open(sys.argv[1]).read().split() if os.path.exists(f'city/read/{c}.pkl')] if len(sys.argv)>1 else SEEN
    q=plans(cities);P=thrown();c=q[q.clear];Pc=P[P.clear];print(len(cities),'cities;',len(q),'plans with six to twelve limbs;',len(c),'clear');q.to_parquet('city/houses_%s.parquet'%('seen' if len(sys.argv)<2 else 'sealed'))
    U=['terrace','flats','office','school','hospital','church','house','not known'];f3=lambda r:'%.2f [%.2f %.2f]'%tuple(r[:3])
    verdict(q,P)
    for n,z,p in (('all, close joints left open',q,P),('clear',c,Pc)):
        print(n)
        for u in U+['ALL']:
            s=z if u=='ALL' else z[z.use==u]
            if len(s)<15: continue
            six=s[s.k_t33==6];print(f"  {u:10s}",say(fit(s,'city',200)),'| lines thrown, as broad',f3(beside(s,p)),f"| breadth {2*s.maxr.median():.2f}",end='')
            if n=='clear': print(f" | six limbs {len(six)}, three pairs {sum(PAIR[6][IX[6][t]]==3 for t in six.cub_t33)}",end='')
            r=split(s.j.to_numpy(),100);a,b=r['joints'],r['strung'];print(f" | joints {1000*a['bits']:.0f} strung {1000*b['bits']:.1f} (p {b['p']:.2f}) share {100*a['bits']/max(a['bits']+max(b['bits'],0),1e-9):.0f}",flush=True)
        for a,b in ((['school'],['flats']),(['school','hospital'],['flats']),(['school'],['terrace']),(['flats'],['terrace']),(['church'],['flats']),(['church'],['school'])):
            r=ratio(z,a,b);print('  same city,','+'.join(a),'over','+'.join(b),':','none' if r is None else f'x{r[0]:.2f} [{r[1]:.2f} {r[2]:.2f}] in {r[3]} cities')
        k=z[z.use.isin(['terrace','flats','office','school','hospital','church'])];s=spared(k);print(f'  questions for 100 plans of known use, n {len(k)}: count {s[0]:.1f}, one weight {s[1]:.1f}, by use {s[2]:.1f}; the use spares {s[1]-s[2]:.1f}, {100*(s[1]-s[2])/s[1]:.1f} of 100')
