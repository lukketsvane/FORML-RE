"""Finds head, two arms, two legs and what is left over in every figure called human with five to seven limbs, from the ends of its middle lines alone. One half of the rocks at a time, nothing written.
The hip is where the ways from the two feet and the head meet; a shoulder is where the way from a hand meets the way from the head to the feet. So a hand that holds something is still measured from the shoulder.
aL, aR: the angle of the straight line from shoulder to hand against the line from hip to shoulders: 0 hangs down along the body, 90 straight out, 180 straight up. aL is on the left of the picture."""
import sys,pickle,itertools,json;sys.path.insert(0,'work')
from deep import *
from joblib import Parallel,delayed
def cs(a,b): return float(a@b/max(np.hypot(*a)*np.hypot(*b),1e-9))
class Tree:
    """the middle lines of one figure: where every end sits, and where the ways between three ends meet"""
    def __init__(s,r):
        m=r['m'][.033];N,E=m['N'],m['E'];s.X={int(n[0]):n[1:3]/496. for n in N};s.R={int(n[0]):n[3]/496. for n in N};A={int(n[0]):[] for n in N}
        for u,v,w in E: A[int(u)].append((int(v),w/496.));A[int(v)].append((int(u),w/496.))
        s.A=A;pos=[int(t) for t in r['ord']];s.t=[t for t in pos if len(A.get(t,()))==1];s.k=len(s.t);s.line={int(l['tip']):l['X'][:,:2] for l in r['L']};s.w={int(l['tip']):float(2*np.median(l['X'][:9,2])) for l in r['L']}
        s.par=[];s.D=[]
        for t in s.t:
            p={t:None};d={t:0.};st=[t]
            while st:
                u=st.pop()
                for v,w in A[u]:
                    if v not in d: d[v]=d[u]+w;p[v]=u;st.append(v)
            s.par.append(p);s.D.append(d)
        s.way={}
        for i in range(s.k):
            for j in range(s.k):
                u=s.t[j];w=[]
                while u is not None: w.append(u);u=s.par[i][u]
                s.way[i,j]=set(w)
        s.M={}
        for i,j,l in itertools.combinations(range(s.k),3):
            q=s.way[i,j]&s.way[j,l]&s.way[i,l];m=next(iter(q))
            for z in itertools.permutations((i,j,l)): s.M[z]=m
        s.T=np.array([s.X[t] for t in s.t])
def best(g):
    """tries every way of naming the limbs, keeps the best, and says how far the next one lies behind"""
    T,X,D,M=g.T,g.X,g.D,g.M;o=[]
    for l1,l2 in itertools.combinations(range(g.k),2):
        for h in range(g.k):
            if h in (l1,l2): continue
            H=M[l1,l2,h];hip=X[H];S1,S2=D[l1][H],D[l2][H]
            for a1,a2 in itertools.combinations([i for i in range(g.k) if i not in (l1,l2,h)],2):
                s1,s2=M[a1,h,l1],M[a2,h,l1];b1,b2=X[s1],X[s2];A1,A2=D[a1][s1],D[a2][s2]
                if H in (s1,s2) or D[h][s1]>D[h][H] or D[h][s2]>D[h][H]: continue
                sh=(b1+b2)/2;u=sh-hip;L=np.hypot(*u)
                if L<.04: continue
                v=u/L;n=np.array([-v[1],v[0]]);hb=b1 if D[h][s1]<D[h][s2] else b2;lh=min(D[h][s1],D[h][s2]);m=max(A1,A2,S1,S2,lh)
                s=2*cs(T[h]-hb,v)+cs(T[h]-hip,v)-1.2*(cs(T[l1]-hip,v)+cs(T[l2]-hip,v))
                x1,x2=(T[a1]-sh)@n,(T[a2]-sh)@n;s+=1.5 if x1*x2<0 else -min(1,min(abs(x1),abs(x2))/.1)
                s+=.5*(((T[l1]-hip)@n)*((T[l2]-hip)@n)<0)-2*min(1,abs(D[h][s1]-D[h][s2])/L)
                s-=.6*min(1.5,abs(np.log(A1/A2)))+.6*min(1.5,abs(np.log(S1/S2)))
                s+=1.5*(-v[1])+.8*min(S1,S2)/m+.4*min(A1,A2)/m+.8*min(1,L/.25)-.8*max(0,lh/L-.8)
                o.append((s,h,a1,a2,l1,l2,hip,sh,b1,b2,v,n,L))
    if not o: return None
    o.sort(key=lambda t:-t[0]);return o[0],o[0][0]-(o[1][0] if len(o)>1 else -9)
def one(r):
    if 'err' in r or not r.get('L') or 'ord' not in r: return None
    g=Tree(r)
    if g.k<5 or g.k>7: return None
    z=best(g)
    if z is None: return None
    (s,h,a1,a2,l1,l2,hip,sh,b1,b2,v,n,L),gap=z;T=g.T
    if n[0]<0: n=-n
    if (T[a1]-sh)@n>(T[a2]-sh)@n: a1,a2,b1,b2=a2,a1,b2,b1
    if (T[l1]-hip)@n>(T[l2]-hip)@n: l1,l2=l2,l1
    def ang(b,t,side):
        w=t-b;q=float(np.degrees(np.arctan2(abs(w@n),-(w@v))));return q if (w@n)*side>=0 else (-q if w@v<0 else 360-q)   # an arm across the body goes past 0, or past 180
    s1,s2=g.M[a1,h,l1],g.M[a2,h,l1];H=g.M[l1,l2,h];up=s1 if g.D[h][s1]<g.D[h][s2] else s2
    d=dict(score=s,gap=gap,head=h,armL=a1,armR=a2,legL=l1,legR=l2,trunk=L,tilt=float(np.degrees(np.arctan2(v[0],-v[1]))),aL=ang(b1,T[a1],-1),aR=ang(b2,T[a2],1),gL=ang(hip,T[l1],-1),gR=ang(hip,T[l2],1),lenL=g.D[a1][s1],lenR=g.D[a2][s2],lenH=g.D[h][up],legs=(g.D[l1][H]+g.D[l2][H])/2,thick=g.R[H],hip=hip,sh=sh,v=v,n=n)
    five=(h,a1,a2,l1,l2);rest=[i for i in range(g.k) if i not in five];d['rest']=tuple(rest)
    d['lines']=[np.vstack([X for X in [g.line[t]]]) for t in g.t];d['ways']={nm:np.array([g.X[u] for u in order(g,i,b)]) for nm,i,b in(('head',h,up),('armL',a1,s1),('armR',a2,s2),('legL',l1,H),('legR',l2,H),('trunk',None,(up,H)))}
    for j,e in enumerate(rest):
        q=min((g.M[e,x,y] for x,y in itertools.combinations(five,2)),key=lambda u:g.D[e][u]);p=g.X[q];tr=g.way[h,l1]&g.way[h,l2]
        part=next((nm for nm,i,b in(('head',h,up),('armL',a1,s1),('armR',a2,s2),('legL',l1,H),('legR',l2,H)) if q in g.way[i,h if nm[:3]!='hea' else l1] and g.D[i][q]<g.D[i][b]-1e-9),'trunk')
        i,b={'head':(h,up),'armL':(a1,s1),'armR':(a2,s2),'legL':(l1,H),'legR':(l2,H),'trunk':(h,H)}[part]
        d.update({f'e{j}':e,f'e{j}part':part,f'e{j}at':float((1-g.D[i][q]/max(g.D[i][b],1e-9)) if part!='trunk' else (p-hip)@v/L),f'e{j}len':g.D[e][q],f'e{j}x':float((T[e]-hip)@n/L),f'e{j}y':float((T[e]-hip)@v/L),f'e{j}ang':float(np.degrees(np.arctan2((T[e]-p)@n,-((T[e]-p)@v)))),f'e{j}bx':float((p-hip)@n/L),f'e{j}by':float((p-hip)@v/L)})
    return d
def order(g,i,b):
    if i is None: 
        i=next(j for j in range(g.k) if b[0] in g.D[j]);  # way from the shoulders to the hip
        a,c=b;P={a:None};st=[a]
        while st:
            u=st.pop()
            for v,_ in g.A[u]:
                if v not in P: P[v]=u;st.append(v)
        w=[c]
        while P[w[-1]] is not None: w.append(P[w[-1]])
        return w[::-1]
    w=[b]
    while g.par[i][w[-1]] is not None: w.append(g.par[i][w[-1]])
    return w
def part(a,want):
    o=[]
    for r in pickle.load(open(f'work/g/{a}.pkl','rb')):
        if r['i'] in want:
            z=one(r)
            if z: z['id']=want[r['i']];o.append(z)
    return o
def raw(half2,ks=(5,6,7),jobs=2):
    d=everything();q=d[d.ok&(d.half2==half2)&(d.mclass=='anthropomorph')&d.k.isin(ks)];b=q[~q.only_atlas];want=dict(zip(b.i.astype(int),b.id));o=sum(Parallel(jobs)(delayed(part)(a,want) for a in range(4)),[])
    from atlas_more import A,measure,polys,raster,SIZE;T={}
    for j,i in zip(q.j[q.only_atlas].astype(int),q.id[q.only_atlas]):
        if j//1000 not in T: T[j//1000]=json.load(open(A+f'thumbs-{j//1000}.json'))
        z=one(measure(raster(polys(T[j//1000][j%1000]),SIZE)))
        if z: z['id']=i;o.append(z)
    return pd.DataFrame(o).merge(q,on='id')
if __name__=='__main__':
    import time;t=time.time();P=raw(0);P.to_pickle('deep/people/half0.pkl');print(len(P),time.time()-t);print([(k,s,int(((P.k==k)&(P.score>=s)).sum())) for k in (5,6,7) for s in (5,6,6.5,7)])
