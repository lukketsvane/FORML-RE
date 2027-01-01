"""Half h of the drawings of whole Nordic rocks, joined to the readings."""
import sys;sys.path.insert(0,'work')
from deep import *
import matplotlib.pyplot as plt
def load(h):
    d=everything();s=scenes();s=s.drop(columns=['country']).merge(d.drop(columns=['source','site','name'],errors='ignore'),on='id',how='left');s=s[s.half2==h].copy()
    s['cx']=(s.x0+s.x1)/2;s['cy']=(s.y0+s.y1)/2;s['bw']=s.x1-s.x0;s['bh']=s.y1-s.y0;s['big']=s[['bw','bh']].max(axis=1);s['n']=s.groupby('scene').id.transform('size');return s.reset_index(drop=True)
def rockdraw(ax,q,x,y,w,h,color=INK,turn=False,colors=None):
    """all the figures of a drawing in their places, fitted into the box x,y,w,h (mm, y up)"""
    X0,X1,Y0,Y1=q.x0.min(),q.x1.max(),q.y0.min(),q.y1.max();W,H=X1-X0,Y1-Y0
    if turn: W,H=H,W
    c=min(w/W,h/H);mx,my=x+w/2,y+h/2
    for i,r in enumerate(q.itertuples()):
        P=[(p-[(X0+X1)/2,(Y0+Y1)/2])*c for p in placed(r.path,r.a,r.tx,r.ty)]
        P=[np.c_[mx-p[:,1],my-p[:,0]] if turn else np.c_[mx+p[:,0],my-p[:,1]] for p in P]
        ax.add_patch(PathPatch(compound(P),facecolor=colors[i] if colors is not None else color,edgecolor='none',lw=0))
    return c
def merged(h):
    """load(h) with the two tracings of one drawing (frame and candidate) laid together: a figure from the second is left out where its box already is taken. Column rockid = the drawing"""
    f=f'deep/rocks/merged{h}.parquet';import os
    s=load(h);s['draw']=s.scene.str.replace('ate:','').str[:8];s['second']=s.scene.str.startswith('ate:');keep=np.ones(len(s),bool)
    for z,q in s.groupby('draw'):
        # greedy: ok first, then larger; drop a figure if at least .6 of the smaller of two boxes is shared and the boxes are of like size
        q=q.assign(o=(q.ok.fillna(False).astype(int)*2+(~q.second).astype(int)),ar=q.bw*q.bh).sort_values(['o','ar'],ascending=False);B=[]
        for r in q[['x0','y0','x1','y1','second']].itertuples():
            ar=(r.x1-r.x0)*(r.y1-r.y0);d=False
            for b in B:
                if b[5]==r.second: continue
                w=min(r.x1,b[2])-max(r.x0,b[0]);hh=min(r.y1,b[3])-max(r.y0,b[1])
                if w>0 and hh>0 and w*hh>.5*min(ar,b[4]) and w*hh>.35*max(ar,b[4]): d=True;break
            if d: keep[r.Index]=False
            else: B.append((r.x0,r.y0,r.x1,r.y1,ar,r.second))
    s=s[keep].copy();s['n']=s.groupby('draw').id.transform('size');return s.reset_index(drop=True)
from PIL import Image,ImageDraw
from scipy.spatial import ConvexHull
def posts(P,L=700):
    """the posts of a ship: turn its long axis level, lay a line across it at every height, and take the line that cuts the most separate strokes. Returns length (pixels of the drawing), angle, count, the middle distance between neighbouring strokes as a share of the length, height share of that line, and places of strokes (0..1)"""
    X=np.vstack(P);H=X[ConvexHull(X).vertices];E=np.diff(np.vstack([H,H[:1]]),axis=0);t=np.arctan2(E[:,1],E[:,0]);best=None
    for a in t:
        R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);Q=H@R.T;w=np.ptp(Q,0)
        if best is None or w.prod()<best[0]: best=(w.prod(),a+(0 if w[0]>=w[1] else np.pi/2))
    a=(best[1]+np.pi/2)%np.pi-np.pi/2;R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);Q=[p@R.T for p in P];q=np.vstack(Q);lo=q.min(0);hi=q.max(0);l=hi[0]-lo[0];c=L/l
    im=np.zeros((int((hi[1]-lo[1])*c)+3,L+3),bool)
    for p in Q:
        if len(p)<3: continue
        m=Image.new('1',(im.shape[1],im.shape[0]));ImageDraw.Draw(m).polygon([tuple(v) for v in (p-lo)*c+1],fill=1);im^=np.array(m)
    d=np.diff(np.pad(im,((0,0),(1,1))).astype(int),axis=1);n=(d==1).sum(1)
    if n.max()==0: return l,a,0,np.nan,np.nan,np.array([])
    # broken scan lines at the edge of a level hull flicker: ask that the count holds over three lines
    m=np.minimum(np.minimum(n[:-2],n[1:-1]),n[2:]) if len(n)>4 else n;j=int(np.argmax(m))+(1 if len(n)>4 else 0);b=np.where(d[j]==1)[0];e=np.where(d[j]==-1)[0];z=(b+e)/2/L
    return l,a,len(z),float(np.median(np.diff(z))) if len(z)>1 else np.nan,j/len(n),z
def fleet(h):
    """every ship of the merged drawings, with its posts"""
    s=merged(h);q=s[(s.name=='bronze_age_ship')&(s.k>=2)&~s.id.isin(AVOID)].copy();o=[posts(placed(r.path,r.a,r.tx,r.ty)) for r in q.itertuples()];q['L']=[v[0] for v in o];q['turn']=[v[1] for v in o];q['c']=[v[2] for v in o];q['gap']=[v[3] for v in o];q['at']=[v[4] for v in o];q['z']=[v[5] for v in o];return q
from scipy.ndimage import minimum_filter1d
def strokes(P,turn,L=700,hold=12,gap=4):
    """the second reading: the ship laid level, strokes that a level line cuts apart (at least gap/L of the length between them) and that stay apart over hold/L of the length"""
    a=turn;R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);Q=[p@R.T for p in P];q=np.vstack(Q);lo=q.min(0);hi=q.max(0);c=L/(hi[0]-lo[0]);im=np.zeros((int((hi[1]-lo[1])*c)+3,L+3),bool)
    for p in Q:
        if len(p)<3: continue
        m=Image.new('1',(im.shape[1],im.shape[0]));ImageDraw.Draw(m).polygon([tuple(v) for v in (p-lo)*c+1],fill=1);im^=np.array(m)
    n=[]
    for w in im:
        d=np.diff(np.r_[0,w.astype(int),0]);b=np.where(d==1)[0];e=np.where(d==-1)[0];n.append(0 if len(b)==0 else 1+int((b[1:]-e[:-1]>=gap).sum()))
    n=np.array(n);return int(minimum_filter1d(n,min(hold,len(n)),mode='constant').max())
def good(h):
    """the ships whose strokes can be counted: named a ship, usable, not a rough tracing, at least five limbs and four separate strokes; from drawings with at least three such"""
    s=merged(h);q=s[(s.name=='bronze_age_ship')&s.ok&(s.k>=5)&(s.rough<1.08)&~s.id.isin(AVOID)].copy();o=[];
    for r in q.itertuples(): P=placed(r.path,r.a,r.tx,r.ty);v=posts(P);o.append((v[0],v[1],strokes(P,v[1])))
    q['L'],q['turn'],q['c']=zip(*o);q=q[q.c>=4];q=q[q.groupby('draw').id.transform('size')>=3].copy();q['m']=np.sqrt(q.k*q.c)
    l=limbs();l=l[l.id.isin(q.id)];q['line']=q.id.map(l.groupby('id').b.median())*q.big;q['step']=q.L/q.m;return q.reset_index(drop=True)
def grow(q,y,B=1000):
    """how y grows with the length of the ship among the ships of one drawing: the exponent, and 95 in 100 by drawing sites again"""
    x=np.log(q.L);v=np.log(q[y].astype(float));a=x-x.groupby(q.draw).transform('mean');b=v-v.groupby(q.draw).transform('mean');S=(a*b).groupby(q.site).sum().values;V=(a*a).groupby(q.site).sum().values;rs=np.random.RandomState(0);T=[(lambda i:S[i].sum()/V[i].sum())(rs.randint(0,len(S),len(S))) for _ in range(B)];return S.sum()/V.sum(),*np.percentile(T,[2.5,97.5])
def couples(q,ratio=1.5):
    """pairs of ships in one drawing, one at least ratio times as long: how often the longer has more strokes (ties half), every drawing weighing as much as its number of ships"""
    o=[]
    for z,g in q.groupby('draw'):
        L,m=g.L.values,g.m.values;i,j=np.where(L[:,None]>=ratio*L[None,:])
        if len(i): o.append((g.site.iloc[0],(m[i]>m[j]).mean()+.5*(m[i]==m[j]).mean(),len(g),len(i)))
    return pd.DataFrame(o,columns=['site','share','n','pairs'])
from scipy.ndimage import gaussian_filter1d
def smooth(P):
    """polygons traced in steps of a pixel, without the steps; others as they are"""
    e=np.vstack([np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in P]);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=e.min(1)<1e-3*l
    if l[flat].sum()/l.sum()<.6: return P
    px=np.percentile(l[flat],10);o=[]
    for p in P:
        q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if s[-1]<9*px: continue
        t=np.arange(0,s[-1],px/4);o.append(np.c_[[gaussian_filter1d(np.interp(t,s,q[:,i]),5.,mode='wrap') for i in (0,1)]].T)
    return o or P
def level(r,axis=True):
    """a ship laid level, as polygons with the lower left corner at 0,0 (y up), in pixels of the drawing"""
    P=smooth(placed(r.path,r.a,r.tx,r.ty));a=r.turn;R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);X=[p@R.T*[1,-1] for p in P];lo=np.vstack(X).min(0);return [p-lo for p in X]
def put(ax,P,x,y,c,color=INK): ax.add_patch(PathPatch(compound([p*c+[x,y] for p in P]),facecolor=color,edgecolor='none',lw=0));return np.vstack(P).max(0)*c
def step(P,turn,L=700,hold=12,gap=4):
    """the middle distance from stroke to neighbouring stroke along the line that cuts most of them, in shares of the length"""
    a=turn;R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);Q=[p@R.T for p in P];v=np.vstack(Q);lo=v.min(0);hi=v.max(0);c=L/(hi[0]-lo[0]);im=np.zeros((int((hi[1]-lo[1])*c)+3,L+3),bool)
    for p in Q:
        if len(p)<3: continue
        m=Image.new('1',(im.shape[1],im.shape[0]));ImageDraw.Draw(m).polygon([tuple(u) for u in (p-lo)*c+1],fill=1);im^=np.array(m)
    M=[]
    for w in im:
        d=np.diff(np.r_[0,w.astype(int),0]);b=np.where(d==1)[0];e=np.where(d==-1)[0]
        if len(b)==0: M.append(np.array([]));continue
        k=np.r_[True,b[1:]-e[:-1]>=gap];M.append((b[k]+np.r_[e[:-1][k[1:]],e[-1]])/2)
    n=np.array([len(m) for m in M]);mf=minimum_filter1d(n,min(hold,len(n)),mode='constant');j=int(mf.argmax());g=[np.median(np.diff(M[i])) for i in range(max(0,j-hold//2),min(len(n),j+hold//2)) if n[i]==mf[j]];return np.median(g)/L if g else np.nan
