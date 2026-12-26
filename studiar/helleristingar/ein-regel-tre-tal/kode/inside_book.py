"""One kind against another inside one and the same book, all figures, joints left open: books with at least forty of each. For people only the books are used where the name does not follow the outline (named.py)."""
import sys,json;sys.path.insert(0,'work')
from openw import *
CUT=set(json.load(open('work/named.json')))
lw=lambda q:LL[:,q.j.to_numpy()].sum(1);w=lambda q:float(W[int(np.argmax(lw(q)))]);SH=np.arange(-80,81)
def prof(a,b):
    """for every ratio the best that both weights of one book can do"""
    o=np.full(len(SH),-1e18)
    for i,h in enumerate(SH): lo,hi=max(0,-h),min(len(W),len(W)-h);o[i]=(b[lo:hi]+a[lo+h:hi+h]).max()
    return o
def ratio(A,B,S_,Bt=300,seed=2):
    step=np.log2(W[1]/W[0]);P=[(A[A.src==x],B[B.src==x]) for x in S_];rows=[(x,len(a),len(b),round(w(a),2),round(w(b),2)) for x,(a,b) in zip(S_,P)];best=2**(step*SH[int(np.argmax(sum(prof(lw(a),lw(b)) for a,b in P)))]);r=np.random.default_rng(seed);G=[np.array([LL[:,g.j.to_numpy()].sum(1) for _,g in q.groupby('by')]) for a,b in P for q in (a,b)];b=[]
    for _ in range(Bt): b.append(2**(step*SH[int(np.argmax(sum(prof(*(g[r.integers(len(g),size=len(g))].sum(0) for g in (G[i],G[i+1]))) for i in range(0,len(G),2))))]))
    return rows,best,np.percentile(b,[2.5,97.5])
if __name__=='__main__':
    E,M,C,S,Z=sets();E['src']=E.source.astype(str);c=E.catalogue;An=E[c.isin(['quadruped_other','caprid'])];o={}
    for n,a,b in (('people over animals',E[c=='anthropomorph'],An),('ships over animals',E[c=='bronze_age_ship'],An),('goats over other animals',E[c=='caprid'],E[c=='quadruped_other'])):
        s=[x for x in sorted(set(a.src)&set(b.src)) if (a.src==x).sum()>=40 and (b.src==x).sum()>=40]
        for t,q in (('all',s),('name by eye',[x for x in s if x not in CUT]),('name by the outline',[x for x in s if x in CUT])):
            if not q: continue
            r,best,ci=ratio(a,b,q);o[n+', '+t]=dict(books=len(q),ratio=best,lo=ci[0],hi=ci[1],higher=sum(x[3]>x[4] for x in r));print(f'{n:26s} {t:20s} {len(q):2d} books: {best:.2f} [{ci[0]:.2f} {ci[1]:.2f}] higher in {sum(x[3]>x[4] for x in r)}',flush=True)
            if t=='name by eye': [print('      ',x) for x in r]
    json.dump(o,open('work/inside_book.json','w'),indent=1)
