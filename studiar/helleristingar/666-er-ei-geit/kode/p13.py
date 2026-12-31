"""a hundred limbs drawn by lot beside a hundred lines that stand alone"""
from svg import *
import random
sys.path[:0]=[S+'kode']
def limbs_of(i):
    """all lines of a figure that end free: (joint, way out to the end, bends)"""
    A=rec(i)['A'];o=[]
    for u in A:
        if len(A[u])<3: continue
        for v in A[u]:
            w=[u,v]
            while len(A[w[-1]])==2: w.append([x for x in A[w[-1]] if x!=w[-2]][0])
            if len(A[w[-1]])==1: o.append(w)
    return o
def way(i,w):
    """the counted line along the nodes w, starting at the joint"""
    q=[]
    for a,b in zip(w,w[1:]):
        t=next(t if (p,r)==(a,b) else t[::-1] for p,r,t in rec(i)['E'] if {p,r}=={a,b});q+=list(t if not q else t[1:])
    return np.array(q)
def lot(seed=12):
    """a hundred limbs and a hundred single lines by lot, all at least four times as long as they are wide"""
    f=S+f'heft/cache/lotall_{seed}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    d=pd.concat([pd.read_pickle(S+f'tal/length_{p}.pkl') for p in range(4)]);d=d[d.len/d.w>=4];R=np.random.default_rng(seed);L=[];K=[]
    q=d[d.kind=='limb'];q=q.iloc[R.permutation(len(q))]
    for i,l,n in zip(q.row,q.len,q.b):
        if len(L)==100: break
        Z=read(mask(int(i)));k=[z for z,p in enumerate(Z['path']) if abs(np.hypot(*np.diff(np.asarray(p,float),axis=0).T).sum()-l)<1e-6]
        if len(k)!=1: print('not found',i);continue
        u,v,_=Z['E'][k[0]];w=[w for w in limbs_of(int(i)) if {w[0],w[-1]}=={u,v}]
        if len(w)!=1 or len(w[0])-2!=n: print('other count',i);continue
        L.append((int(i),w[0]))
    q=d[d.kind=='lone'];K=[int(i) for i in q.row.iloc[R.permutation(len(q))[:100]]]
    pickle.dump((L,K),open(f,'wb'));return L,K
def piece(i,w=None):
    """the limb w of figure i cut out of its body and stood on its joint; without w the whole line, stood on end"""
    F=Fig(i,0,0,60,60);q=way(i,w) if w else None
    if w:
        e=set(map(frozenset,zip(w,w[1:])));t=F.T(q);a,b=region(F,[[x for x in map(tuple,e)],[(p,r) for p,r,_ in F.E if frozenset((p,r)) not in e]]) if len(e)<len(F.E) else (F.g,None)
        a=max(getattr(a,'geoms',[a]),key=lambda p:p.area) if not a.is_empty else F.g
        L=LineString(t);d=np.array(L.interpolate(L.length*(.45 if len(w)==2 else .3)).coords[0])-t[0];n=len(w)-2
    else:
        a=F.g;c=np.asarray(unary_union(a).minimum_rotated_rectangle.exterior.coords);s1,s2=c[1]-c[0],c[2]-c[1];d=s1 if np.hypot(*s1)>=np.hypot(*s2) else s2;d=d if d[1]<0 else -d;t=None;n=len(F.A)-2
    return af.rotate(a,-90-np.degrees(np.arctan2(d[1],d[0])),origin=(0,0)),n
def page():
    f=S+'heft/cache/p13all.pkl'
    if os.path.exists(f): G=pickle.load(open(f,'rb'))
    else:
        L,K=lot();G=([piece(i,w) for i,w in L],[piece(i) for i in K]);pickle.dump(G,open(f,'wb'))
    print([sum(n>1 for g,n in P) for P in G]);o='';cw,ch=8.7,17.4;y0=84
    for z,(x0,P,s1) in enumerate(((14,G[0],'A hundred limbs'),(109,G[1],'A hundred lines on their own'))):
        o+=txt(x0,y0-5,s1,5,'Inter Display',800,track=-.02)
        for k,(g,n) in enumerate(P):
            b=g.bounds;s=min((cw-1.5)/(b[2]-b[0]),(ch-3)/(b[3]-b[1]));x=x0+(k%10)*cw;y=y0+(k//10)*ch;h=af.translate(af.scale(g,s,s,origin=(0,0)),x+cw/2-s*(b[0]+b[2])/2,y+ch-1.5-s*b[3]);o+=f'<path d="{d_of(h)}" fill="{RD if n>1 else "#000"}" fill-rule="evenodd"/>'
    F=Fig(65404,152,36,44,25,1,1,N=2400);h=[w for w in limbs_of(65404) if len(w)>3];e={frozenset(q) for w in h for q in zip(w,w[1:])};assert len(h)==2
    o+=F.body()+f'<path d="{d_of(region(F,[[tuple(q) for q in e],[(a,b) for a,b,_ in F.E if frozenset((a,b)) not in e]],grow=.04)[0])}" fill="{RD}" fill-rule="evenodd"/>'+txt(F.b[0],F.b[3]+5,'One exception: horns at',3.2,'Inter',500)+txt(F.b[0],F.b[3]+9.2,'Mont Bego. Turn the page.',3.2,'Inter',500)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">A limb bends once.</h1>'
    t+='<div class="t lead" style="left:14mm;top:39mm;width:126mm;font-size:12.4pt;line-height:1.36">A line on its own may wriggle as it likes, and one in four bends twice or more (red). A line that belongs to something, an arm, a leg, a horn, a tail, the prow of a ship, has at most one elbow. Only one limb in forty has two.</div>'
    t+='<div class="t" style="left:14mm;top:260.5mm;width:88mm;font-size:9pt;line-height:1.42">Drawn by lot from the limbs and the single lines on rocks that are at least four times as long as they are wide, each cut out and stood on end. A bend is a turn of more than 60 degrees, so ripples do not count. With shorter limbs as well, one in ninety bends twice.</div><div class="t" style="left:109mm;top:260.5mm;width:87mm;font-size:9pt;line-height:1.42">Limbs are shorter than lines that stand alone, and that is part of it. But at the same length, up to thirty times their width, two bends are still less than half as common in a limb. Of the thirteen countries with the most limbs, twelve have them on about two limbs in a hundred, or fewer. France has five, most of them horns at Mont Bego.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(13,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.3','13'])
