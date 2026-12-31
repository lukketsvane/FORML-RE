"""counts the bends of long wavy horns on the tracing's own outline: the middle line of the horn, smoothed by about half its width,
and one bend for every stretch that turns one way by more than 60 degrees in all.   python hornbend.py ROW ..."""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode'];ROWS=[int(x) for x in sys.argv[1:]];sys.argv=['x']
from svg import *
from skimage.morphology import skeletonize
from scipy.ndimage import gaussian_filter1d
import networkx as nx
def middle(i,H=1800,sig=1.):
    """the middle lines of the tracing at high resolution: a graph of its joints and tips, with the points along every line"""
    r=rec(i,2400,sig);g=r['g'];b=g.bounds;k=H/max(b[2]-b[0],b[3]-b[1]);o=np.array([b[0],b[1]])-20/k;M=np.zeros((int((b[3]-b[1])*k)+41,int((b[2]-b[0])*k)+41),np.uint8)
    cv2.fillPoly(M,[np.round((np.asarray(c.coords)-o)*k*16).astype(np.int32) for p in getattr(g,'geoms',[g]) for c in [p.exterior,*p.interiors]],1,cv2.LINE_8,4)
    D=cv2.distanceTransform(M,cv2.DIST_L2,5);K=skeletonize(M>0);ys,xs=np.nonzero(K);ix={(x,y):n for n,(x,y) in enumerate(zip(xs,ys))};G=nx.Graph()
    for (x,y),n in ix.items():
        for dx,dy in ((1,0),(0,1),(1,1),(-1,1)):
            m=ix.get((x+dx,y+dy))
            if m is not None: G.add_edge(n,m,w=np.hypot(dx,dy))
    P=np.c_[xs,ys].astype(float);return g,G,P,D,k,o
def limbs(i,H=1800,sig=1.):
    """every line of the pruned skeleton that ends free, from the tip in to the first joint, longest first"""
    g,G,P,D,k,o=middle(i,H,sig);G=nx.minimum_spanning_tree(G.subgraph(max(nx.connected_components(G),key=len)),weight='w')
    R=lambda v:D[int(P[v][1]),int(P[v][0])]
    def way(t):
        w=[t];
        while True:
            n=[x for x in G[w[-1]] if len(w)<2 or x!=w[-2]]
            if len(n)!=1: return w
            w.append(n[0])
    while True:                                                              # spurs: free lines that hardly leave the body
        T=[way(t) for t in G if G.degree(t)==1];L=[(np.hypot(*np.diff(P[w],axis=0).T).sum(),w) for w in T];S_=[(l,w) for l,w in L if G.degree(w[-1])>2 and l<1.6*R(w[-1])+2]
        if not S_: break
        G.remove_nodes_from(min(S_)[1][:-1])
    return g,P,D,k,o,sorted(((l,w) for l,w in L),reverse=True),G
def bends(q,w,X=60.,sm=.5):
    """points where the line q (pixels, one apart) turns one way by more than X degrees in all; w: half the width of the line"""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=int(d[-1]);t=np.linspace(0,d[-1],n+1);z=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])];s=2*w*sm;z=np.c_[gaussian_filter1d(z[:,0],s,mode='nearest'),gaussian_filter1d(z[:,1],s,mode='nearest')]
    a=np.unwrap(np.arctan2(*np.gradient(z,axis=0).T[::-1]));a=gaussian_filter1d(a,s*.6);da=np.gradient(a);c=int(2*w);o=[]
    sg=np.sign(da);cut=np.flatnonzero(np.diff(sg)!=0);e=np.r_[0,cut+1,len(a)-1]
    runs=[[x,y,a[y]-a[x]] for x,y in zip(e,e[1:]) if y>x]
    # small turns back (under 20 degrees) do not part a bend
    while True:
        j=[m for m in range(1,len(runs)-1) if abs(runs[m][2])<np.radians(20)]
        if not j: break
        m=min(j,key=lambda m:abs(runs[m][2]));runs[m-1:m+2]=[[runs[m-1][0],runs[m+1][1],runs[m-1][2]+runs[m][2]+runs[m+1][2]]]
    for x,y,r in runs:
        if abs(r)>np.radians(X): m=x+int(np.argmax(np.abs(np.cumsum(da[x:y+1]))>=abs(r)/2));o.append((z[m],np.degrees(r)))
    return z,o,[round(np.degrees(r)) for _,_,r in runs]

if __name__=='__main__':
    o='';x=4
    for i in ROWS:
        g,P,D,k,oo,L,G=limbs(i);b=g.bounds;s=min(270/(b[3]-b[1]),190/len(ROWS)/(b[2]-b[0]));f=lambda q:(np.asarray(q)/k+oo-[b[0],b[1]])*s+[x,12];o+=f'<path d="{d_of(af.translate(af.scale(g,s,s,origin=(0,0)),x-s*b[0],12-s*b[1]))}" fill="#bbb"/>';r=[]
        for l,w in L[:2]:
            q=P[w];hw=np.median([D[int(y),int(x_)] for x_,y in q]);z,B,runs=bends(q,hw);o+=f'<path d="{pl(f(z))}" fill="none" stroke="{RD}" stroke-width=".25"/>'
            for n,(p,a) in enumerate(B): c=f([p])[0];o+=f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="1.5" fill="#000"/><text x="{c[0]:.2f}" y="{c[1]+.75:.2f}" font-size="2" fill="#fff" text-anchor="middle" font-family="Inter">{len(B)-n}</text>'
            r.append((len(B),round(l/2/hw,1),[round(a) for _,a in B],[t for t in runs if abs(t)<=60]))
        o+=txt(x,8,f'{i}: {r[0][0]} and {r[1][0]}',3.2,'Inter',600);x+=s*(b[2]-b[0])+6
        print(i);[print('   bends',n,'length in widths',l,'turns',a,'smaller',sm) for n,l,a,sm in r]
    html([(0,o,'')],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/hb','2','0'])
