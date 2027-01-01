"""What the archive's drawing of a rock shows and the database leaves out: cup marks, lines, and figures that were lost. The figures of the database are laid on the drawing, and what they do not cover is traced.
Letters, frames, scale bars, arrows and torn edges are struck out by eye (OUT), and the thin lines of cracks by their thinness. Gives rest.json, which pages.py and fig_parts.py lay down in grey. python deep/rocks/rest.py [look]"""
import sys;sys.path.insert(0,'deep/rocks')
from whole import *
import os,urllib.request
from scipy.ndimage import binary_dilation as dil,distance_transform_edt as edt,label,gaussian_filter,find_objects
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from skimage.measure import find_contours,approximate_polygon
IIIF='https://img.dh.gu.se/shfa/static/shfa/iiif/%s.tif/full/%d,/0/default.jpg'
# name, the drawing in the atlas, drawing at the Swedish Rock Art Research Archives, breadth asked for
Z={'arendal':('c169211e',(),'e6d1dc31-5e12-46ce-8f97-c798ae3988be',2178),'overby':('d06605e6',(),'03d204ea-8f54-4cfc-82ab-ac6ccaf50bf5',3000),'rished':('00c6dd2c',('_013',),'dff298e3-dcfb-4dd1-90b6-57d441a57388',2673),'tegneby':('3b821caa',(),'cf35945e-3f54-4a77-8e34-d6c5db93af80',1956)}
# struck out by eye, as boxes on the picture (left, top, right, bottom): letters, frames, scale bars, arrows, cracks, torn edges
OUT={'arendal':((0,0,520,130),(180,2540,340,2700),(860,2690,2178,3000),(480,2890,1760,3000),(1560,440,1810,610),(1640,650,1700,720),(1610,770,1650,880),(230,700,420,880),(0,2440,400,2900)),
     'overby':((0,0,320,80),(2850,1130,2930,1300),(0,2000,3000,2191)),
     'rished':((0,0,60,3000),(2600,0,2673,3000),(0,0,2673,115),(0,2830,2673,3000),(1800,2600,2000,2700)),
     'tegneby':((0,0,60,120),(1915,0,1956,1281),(0,1215,1956,1281),(1800,950,1956,1281))}
def picture(n):
    f=f'ext/shfa/{n}.jpg'
    if not os.path.exists(f): os.makedirs('ext/shfa',exist_ok=True);open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(IIIF%Z[n][2:],headers={'User-Agent':'shape-research/1.0'}),timeout=120).read())
    I=np.array(Image.open(f).convert('RGB')).astype(float);return gaussian_filter((I.mean(2)<128).astype(float),1.2)>.5
def polys(n):
    if n=='tegneby':
        S=scenes();g=S[S.scene=='ate:'+Z[n][0]]
    else: g=union(Z[n][0],Z[n][1])
    return [placed(r.path,r.a,r.tx,r.ty) for r in g.itertuples()]
def mask(P,s,o,shape):
    m=np.zeros(shape,bool)
    for f in P:
        im=np.zeros(shape,bool)
        for p in f:
            if len(p)<3: continue
            g=Image.new('1',shape[::-1]);ImageDraw.Draw(g).polygon([tuple(v) for v in p*s+o],fill=1,outline=1);im^=np.array(g)
        m|=im
    return m
def register(P,D):
    """scale and shift that lay the figures on the drawing: by Fourier at an eighth of the size, then finer and finer"""
    A=np.vstack([p for f in P for p in f]);lo,hi=A.min(0),A.max(0);H,W=D.shape;k=8;d=D[:H//k*k,:W//k*k].reshape(H//k,k,W//k,k).mean((1,3));F=np.fft.rfft2(d,s=(2*d.shape[0],2*d.shape[1]));best=(-1,)
    for s in np.linspace(.3,1.02,145)*W/k/(hi-lo)[0]:
        sh=tuple((((hi-lo)*s)[::-1]+2).astype(int))
        if sh[0]>d.shape[0]*1.05: continue
        m=mask(P,s,-lo*s,sh).astype(float);C=np.fft.irfft2(F*np.conj(np.fft.rfft2(m,s=(2*d.shape[0],2*d.shape[1]))));j=np.unravel_index(C.argmax(),C.shape);v=C.max()/m.sum()
        if v>best[0]: best=(v,s*k,[(a if a<b else a-2*b)*k for a,b in zip(j,d.shape)])
    _,s,(oy,ox)=best;x=np.array([s,ox-lo[0]*s,oy-lo[1]*s]);E=edt(~D);A=np.vstack([p for f in P for p in f]);c=(lo+hi)/2;R=np.linalg.norm(hi-lo)/2;In=edt(D);G=np.minimum(E+In,12.)
    def cost(u):
        q=(A-c)*(x[0]*(1+u[0]/(R*x[0])))+c*x[0]+x[1:]+u[1:];i=np.clip(q.round().astype(int),0,[W-1,H-1]);return G[i[:,1],i[:,0]].mean()
    b=min((minimize(cost,[a,e,f],method='Nelder-Mead',options=dict(initial_simplex=np.array([[a,e,f]]+[[a+r*8,e+g*8,f+h*8] for r,g,h in np.eye(3)]),xatol=.05,fatol=1e-4)) for a in (-12,0,12) for e in (-8,0,8) for f in (-8,0,8)),key=lambda r:r.fun);u=b.x;s=x[0]*(1+u[0]/(R*x[0]));o=c*x[0]+x[1:]+u[1:]-c*s;print('mean distance between outline and drawing %.2f dots'%b.fun,'scale %.3f'%s);return s,o
def rest(n,look=False):
    D=picture(n);P=polys(n);s,o=register(P,D);M=mask(P,s,o,D.shape);left=D&~dil(M,iterations=5);O={}
    for a,b,c,d in OUT[n]: left[b:d,a:c]=False
    # figures that are dotted on the drawing because they are hard to see on the rock: keep the dots that lie in crowds
    l,c=label(left);B=find_objects(l);small=np.zeros(c+1,bool);xy=np.zeros((c+1,2))
    for i,q in enumerate(B,1): h,w=q[0].stop-q[0].start,q[1].stop-q[1].start;small[i]=max(h,w)<=18;xy[i]=(q[1].start+q[1].stop)/2,(q[0].start+q[0].stop)/2
    k=np.where(small)[0];t=cKDTree(xy[k]);crowd=np.zeros(c+1,bool);crowd[k]=np.array([len(u) for u in t.query_ball_point(xy[k],26)])>=9;dots=crowd[l] if n=='arendal' else np.zeros_like(left)
    solid=left&~dots;L,c=label(dil(solid,iterations=2));T=edt(solid);left=solid
    for i in range(1,c+1):
        g=(L==i)&left
        if g.sum()<45 or T[g].max()<2.6-.5*(g.sum()<150): continue
        ys,xs=np.where(g);y0,x0=max(0,ys.min()-6),max(0,xs.min()-6);h=g[y0:ys.max()+7,x0:xs.max()+7];Q=[]
        for q in find_contours(gaussian_filter(np.pad(h,3).astype(float),1.1),.5):
            q=approximate_polygon(q,.45)
            if len(q)>3: Q.append(((q[:,::-1]-3+[x0,y0]-o)/s).round(3).tolist())
        if Q: O[i]=(Q,float(xs.mean()),float(ys.mean()),int(g.sum()))
    if dots.any():
        Q=[((approximate_polygon(q,.3)[:,::-1]-o)/s).round(3).tolist() for q in find_contours(gaussian_filter(dots.astype(float),.7),.4) if len(q)>5];O[0]=(Q,0.,0.,int(dots.sum()))
    if look:
        im=np.full(D.shape+(3,),255,np.uint8);im[D]=(200,200,200);im[M]=(0,0,0)
        for i in O: im[(L==i)&left if i else dots]=(230,60,40)
        I=Image.fromarray(im);d=ImageDraw.Draw(I);from PIL import ImageFont;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
        for i,(Q,x,y,a) in O.items(): d.text((x+10,y-38),str(i),fill=(20,60,220),font=F)
        I.save(f'chk/me/rest-{n}.png')
    return {i:v[0] for i,v in O.items()},{i:v[1:] for i,v in O.items()}
if __name__=='__main__':
    J={}
    for n in Z:
        q,w=rest(n,'look' in sys.argv);J[n]=list(q.values());print(n,len(q),'pieces')
    json.dump(J,open('deep/rocks/rest.json','w'))
