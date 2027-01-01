"""real figures as vector shapes on an A4 page, in millimetres, y down"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from lib2 import *
import os
from shapely.geometry import LineString,Polygon,MultiPolygon,Point,box as sbox
from shapely.ops import unary_union
from shapely import affinity as af
from shell import SIG
BY['()']=[37632]
_R={}
def rec(i,N=1500,sig=None):
    """outline and counted lines of a figure, in one frame: longest side 1, y down"""
    f=S+f'heft/cache/{i}_{N}_{sig}.pkl'
    if (i,N,sig) in _R: return _R[i,N,sig]
    if os.path.exists(f): _R[i,N,sig]=pickle.load(open(f,'rb'));return _R[i,N,sig]
    g=shape(i,sig=sig or SIG.get(i,1.05),N=N)[0];g=af.scale(g,1,-1,origin=(0,0)).simplify(.0006 if N<=1500 else .0002);T=tomask(i);Z=read(mask(i));E=[];A=Z.get('A',{});pos={}
    for (u,v,B),q in zip(Z.get('E',[]),Z.get('path',[])):
        q=np.asarray(q,float);cut=[0]+[int(np.hypot(*(q-b_).T).argmin()) for b_ in B]+[len(q)-1]
        # nodes along this line: u, the bends in order, v
        nodes=[u];w=u
        for b_ in B:
            k=[z for z in A[w] if z>=10**6 and z not in nodes and np.allclose(Z['xy'][z],b_)];nodes.append(k[0]);w=k[0]
        nodes.append(v)
        for (x,y),(a,b) in zip(zip(cut,cut[1:]),zip(nodes,nodes[1:])):
            t=T(q[x:max(y,x+1)+1]-6)*[1,-1];t=np.array(LineString(t).simplify(.0012).coords);E.append((a,b,t));pos[a]=t[0];pos[b]=t[-1]
    # every line meets the others exactly in the joints
    for z,(a,b,t) in enumerate(E): t=t.copy();t[0]=pos[a];t[-1]=pos[b];E[z]=(a,b,t)
    r=dict(i=i,g=g,E=E,A=A,pos=pos);_R[i,N,sig]=r;pickle.dump(r,open(f,'wb'));return r
def heldat(r,n):
    """the points of the figure where its number is n"""
    return [u for u in r['A'] if number(held(r['A'],u))==n]
def d_of(g,nd=2):
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.is_empty or p.geom_type!='Polygon': continue
        for q in [p.exterior,*p.interiors]:
            c=np.round(np.asarray(q.coords)[:-1],nd);out.append('M'+'L'.join(f'{x:g} {y:g}' for x,y in c)+'Z')
    return ''.join(out)
def pl(t,nd=2): return 'M'+'L'.join(f'{x:g} {y:g}' for x,y in np.round(np.asarray(t),nd))
class Fig:
    """a figure fitted into a box on the page; ax, ay: where it stands in the box (0 left/top, .5 middle, 1 right/bottom)"""
    def __init__(s,i,x,y,w,h,ax=.5,ay=.5,rot=0,flip=False,N=1500,sig=None):
        r=rec(i,N,sig);g=r['g'];s.r=r
        if flip: g=af.scale(g,-1,1,origin=(0,0))
        if rot: g=af.rotate(g,rot,origin=(0,0))
        b=g.bounds;s.k=k=min(w/(b[2]-b[0]),h/(b[3]-b[1]));ox=x+(w-k*(b[2]-b[0]))*ax-k*b[0];oy=y+(h-k*(b[3]-b[1]))*ay-k*b[1]
        a=np.radians(rot)
        def T(q):
            q=np.atleast_2d(np.asarray(q,float))*([-1,1] if flip else [1,1])
            if rot: q=q@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
            return q*k+[ox,oy]
        s.T=T;s.g=af.translate(af.scale(g,k,k,origin=(0,0)),ox,oy);s.E=[(u,v,T(t)) for u,v,t in r['E']];s.pos={u:T(p)[0] for u,p in r['pos'].items()};s.A=r['A'];s.b=s.g.bounds
    def body(s,color='#000',extra=''): return f'<path d="{d_of(s.g)}" fill="{color}" fill-rule="evenodd" {extra}/>'
    def lines(s,color=RD,w=.6,only=None): return ''.join(f'<path d="{pl(t)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' for u,v,t in s.E if only is None or only(u,v))
    def ring(s,n=None,r=1.1,w=.5,u=None,color=RD,fill='#fff'):
        if u is None:
            H=heldat(s.r,n);assert H,(s.r['i'],n);u=min(H,key=lambda a:(s.pos[a][1],s.pos[a][0])) if s.pos else H[0]
        p=s.pos[u] if s.pos else [(s.b[0]+s.b[2])/2,(s.b[1]+s.b[3])/2];return f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="{w}"/>'
def txt(x,y,s,size,font='Inter Display',weight=900,anchor='start',color='#000',extra='',track=None):
    """size is the font size in mm"""
    t=f' letter-spacing="{track*size:.3f}"' if track is not None else '';return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{font}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{t} {extra}>{s}</text>'
# ---- the rule's own drawings, straight lines ----
import subprocess,cv2
def rule(n,x,y,w,h,color=RD,lw=.7,dot=None,ax=.5,ay=.5,up=True):
    """the drawing of a number by the rule, out of the page's own program (layout in page/index.html), fitted in a box"""
    A,P=LAY[n];P=np.asarray(P,float);lo,hi=P.min(0),P.max(0);k=min(w/max(hi[0]-lo[0],1e-6 if hi[1]>lo[1] else 1),h/max(hi[1]-lo[1],1e-6 if hi[0]>lo[0] else 1));P=(P-lo)*k;ex=P.max(0);P=P+[x+(w-ex[0])*ax,y+(h-ex[1])*ay]
    o=''.join(f'<path d="{pl([P[u],P[v]])}" stroke="{color}" stroke-width="{lw}" stroke-linecap="round" fill="none"/>' for u in range(len(A)) for v in A[u] if u<v)
    return o+f'<circle cx="{P[0][0]:.2f}" cy="{P[0][1]:.2f}" r="{dot or lw*1.15:.2f}" fill="{color}"/>',P
try: LAY={int(k):v for k,v in json.load(open(S+'kode/layout.json')).items()}
except FileNotFoundError: LAY={}
CSS="""@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}html,body{margin:0;background:#fff}
.p{position:relative;width:210mm;height:297mm;overflow:hidden;break-after:page;background:#fff;color:#000;font:500 10.6pt/1.42 Inter,sans-serif;font-feature-settings:"ss03","cv11" 0}
.p>svg{position:absolute;left:0;top:0;width:210mm;height:297mm;overflow:hidden}.t{position:absolute}
h1{font:900 60pt/.93 "Inter Display";letter-spacing:-.045em;margin:0;text-wrap:balance}h2{font:900 26pt/1 "Inter Display";letter-spacing:-.035em;margin:0}
p{margin:0 0 2.2mm;text-wrap:pretty}.lead{font:500 15pt/1.32 "Inter Display";letter-spacing:-.008em}.s{font-size:7.6pt;line-height:1.38}.r{color:#d8200f}b{font-weight:800}.no{position:absolute;bottom:5mm;font:700 8pt/1 Inter}
"""
FACES=''.join(f'@font-face{{font-family:"{f}";font-weight:{w};font-style:{t};src:url("file://{S}heft/fonts/{n}.ttf")}}' for f,w,t,n in (('Inter',500,'normal','Inter-Medium'),('Inter',500,'italic','Inter-MediumItalic'),('Inter',600,'normal','Inter-SemiBold'),('Inter',700,'normal','Inter-Bold'),('Inter',800,'normal','Inter-ExtraBold'),('Inter Display',500,'normal','InterDisplay-Medium'),('Inter Display',700,'normal','InterDisplay-Bold'),('Inter Display',800,'normal','InterDisplay-ExtraBold'),('Inter Display',900,'normal','InterDisplay-Black')))
folio=lambda n:f'<div class="no" style="{"right" if n%2 else "left"}:14mm">{n}</div>' if 1<n<24 else ''
def html(pages,out):
    b=''.join(f'<section class="p" id="p{n}"><svg viewBox="0 0 210 297" xmlns="http://www.w3.org/2000/svg">{s}</svg>{t}{folio(n)}</section>' for n,s,t in pages)
    open(S+out,'w').write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>666 is a goat</title><style>{FACES}{CSS}</style></head><body>{b}</body></html>')
def parts(F,u,px=14.):
    """cut a placed figure at the joint u: every point goes to the branch whose counted line is nearest. returns [(neighbour, piece)]"""
    A=F.A;b=F.b;pad=2;W_=int((b[2]-b[0]+2*pad)*px);H_=int((b[3]-b[1]+2*pad)*px);o=np.array([b[0]-pad,b[1]-pad]);P=lambda t:np.round((np.asarray(t)-o)*px*16).astype(np.int32)
    M=np.zeros((H_,W_),np.uint8);cv2.fillPoly(M,[P(np.asarray(r.coords)) for p in getattr(F.g,'geoms',[F.g]) for r in [p.exterior,*p.interiors]],255,cv2.LINE_8,4)
    side={}
    for v in A[u]:
        st=[v];seen={u,v}
        while st:
            z=st.pop()
            for w in A[z]:
                if w not in seen: seen.add(w);st.append(w)
        side[v]=seen-{u}
    D_=[]
    for v in A[u]:
        L=np.full((H_,W_),255,np.uint8)
        for a,c,t in F.E:
            if a in side[v] or c in side[v]: cv2.polylines(L,[P(t)],False,0,1,cv2.LINE_8,4)
        D_.append(cv2.distanceTransform(L,cv2.DIST_L2,5))
    lab=np.argmin(D_,0);out=[]
    for k,v in enumerate(A[u]):
        m=((lab==k)&(M>0)).astype(np.uint8);C,H=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);pp=[]
        for c,h in zip(C,H[0]):
            if len(c)<30 or h[3]>=0: continue
            q=c[:,0].astype(float);n=len(q);w=np.exp(-.5*(np.arange(-9,10)/3.5)**2);w/=w.sum();q=np.c_[[np.convolve(np.r_[q[-9:,j],q[:,j],q[:9,j]],w,'valid') for j in (0,1)]].T
            pp.append(Polygon(q/px+o).buffer(0))
        pp=[p for p in pp if p.area>.5];g=unary_union(pp);g=max(getattr(g,'geoms',[g]),key=lambda p:p.area) if pp else g
        out.append((v,g.intersection(F.g.buffer(.02)).simplify(.02)))
    return out
def region(F,sets,px=14.,grow=.0,smooth=3.5):
    """split the body of a placed figure among sets of counted lines: each point goes to the set with the nearest line. sets: lists of (u,v)"""
    b=F.b;pad=2;W_=int((b[2]-b[0]+2*pad)*px);H_=int((b[3]-b[1]+2*pad)*px);o=np.array([b[0]-pad,b[1]-pad]);P=lambda t:np.round((np.asarray(t)-o)*px*16).astype(np.int32)
    M=np.zeros((H_,W_),np.uint8);cv2.fillPoly(M,[P(np.asarray(r.coords)) for p in getattr(F.g,'geoms',[F.g]) for r in [p.exterior,*p.interiors]],255,cv2.LINE_8,4);D_=[]
    for s in sets:
        s={frozenset(e) for e in s};L=np.full((H_,W_),255,np.uint8)
        for a,c,t in F.E:
            if frozenset((a,c)) in s: cv2.polylines(L,[P(t)],False,0,1,cv2.LINE_8,4)
        D_.append(cv2.distanceTransform(L,cv2.DIST_L2,5))
    lab=np.argmin(D_,0);out=[]
    for k in range(len(sets)):
        m=((lab==k)&(M>0)).astype(np.uint8);C,H=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);pp=[]
        for c,h in zip(C,H[0] if H is not None else []):
            if len(c)<30 or h[3]>=0: continue
            q=c[:,0].astype(float);w=np.exp(-.5*(np.arange(-9,10)/smooth)**2);w/=w.sum();q=np.c_[[np.convolve(np.r_[q[-9:,j],q[:,j],q[:9,j]],w,'valid') for j in (0,1)]].T;pp.append(Polygon(q/px+o).buffer(0))
        g=unary_union([p for p in pp if p.area>.15]) if pp else Polygon();out.append(g.buffer(grow).intersection(F.g.buffer(.02)).simplify(.02))
    return out
def ring_of(F,u):
    """lines met at the joint u, each with everything that hangs on it"""
    out=[]
    for v in F.A[u]:
        seen={u,v};st=[v];E=[(u,v)]
        while st:
            z=st.pop()
            for w in F.A[z]:
                if w not in seen: seen.add(w);st.append(w);E.append((z,w))
        out.append((v,E))
    return out
def newline(F,prev):
    """end lines of the figure whose loss leaves the drawing prev"""
    A=F.A;o=[]
    for z in A:
        if len(A[z])==1:
            B={u:[w for w in A[u] if w!=z] for u in A if u!=z};
            if B and free(B)==prev: o.append((A[z][0],z))
    return o
def seglen(F,e): return max([np.hypot(*np.diff(t,axis=0).T).sum() for a,b,t in F.E if {a,b}==set(e)] or [0])
def edit(i,split=(),unbend=(),N=1500,sig=None):
    """the count of a figure as both blind readers have it, where the program merged two joints or saw one bend more.
    split: (joint, a, b): the lines to a and b run together at first; a new joint where they part. unbend: bends to drop"""
    r=rec(i,N,sig);A={u:list(v) for u,v in r['A'].items()};E=list(r['E']);pos=dict(r['pos']);new=5*10**6
    def way(u,v):
        for z,(a,b,t) in enumerate(E):
            if (a,b)==(u,v): return z,t
            if (a,b)==(v,u): return z,t[::-1]
    for u,a,b in split:
        za,ta=way(u,a);zb,tb=way(u,b);L=LineString(tb);k=0
        s=np.linspace(0,1,400);la,lb=LineString(ta),LineString(tb);da=la.length;db=lb.length;m=min(da,db);d=[la.interpolate(x*m).distance(lb.interpolate(x*m)) for x in s];k=next(z for z,x in enumerate(d) if x>.035);x=s[max(k-1,0)]*m;p=np.array(la.interpolate(x).coords[0])
        from shapely.ops import substring
        w=new;new+=1;pos[w]=p;f=lambda l:np.array(substring(l,x,l.length).coords)
        E=[e for z,e in enumerate(E) if z not in (za,zb)]+[(u,w,np.array(substring(la,0,x).coords)),(w,a,np.r_[[p],f(la)[1:]]),(w,b,np.r_[[p],f(lb)[1:]])]
        A[u]=[q for q in A[u] if q not in (a,b)]+[w];A[w]=[u,a,b]
        for q in (a,b): A[q]=[w if x_==u else x_ for x_ in A[q]]
    for z in unbend:
        a,b=A[z];_,ta=way(a,z);_,tb=way(z,b);E=[e for e in E if z not in e[:2]]+[(a,b,np.r_[ta,tb[1:]])];A[a]=[b if q==z else q for q in A[a]];A[b]=[a if q==z else q for q in A[b]];del A[z],pos[z]
    q=dict(i=i,g=r['g'],E=E,A=A,pos=pos);_R[i,N,sig]=q;return q
