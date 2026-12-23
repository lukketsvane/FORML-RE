"""Reads the strokes along the hull of a ship. 1, the limbs give the hull's line and the side the strokes stand on. 2, the ship is straightened along that line. 3, it is sliced at every height, and the height is kept where the most strokes are cut, steadily. 4, the posts at the ends are taken away."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from read import *
Z=1000
def strokes(fid,g,full=False):
    r=comb(g)
    if r is None: return None
    q,u,n,M=r;P=[p*[1,-1]+.516 for p in outline(fid)];im=ras(P,Z);th=g.dir.values[q];p=g.p.values[q];T=g[['x','y']].values[q];B=T-p[:,None]*np.c_[np.cos(th),np.sin(th)]
    A=np.vstack(P);s0,s1=(A@u).min(),(A@u).max();sb,vb=B@u,B@n;c=np.polyfit(sb,vb,2 if len(q)>=5 else 1);med=np.median(p)
    if np.ptp(sb)<.12*(s1-s0): return None
    ss=np.arange(s0-.01,s1+.01,1/Z);base=np.polyval(c,np.clip(ss,sb.min(),sb.max()));H=np.arange(-.10,min(.75,max(.3,3.2*med+.1)),1/Z)
    def runs(j,W=None):
        a=(w if W is None else W)[j].astype(np.int8);e=np.diff(np.r_[0,a,0]);S=np.where(e==1)[0];E=np.where(e==-1)[0]
        if len(S)==0: return S,E
        k=np.r_[True,S[1:]-E[:-1]>3];S,E=S[k],E[np.r_[k[1:],True]];k=E-S>3;return S[k],E[k]
    kept=None
    for turn in (0,1):
        X=(ss[None,:]*u[0]+(base+H[:,None])*n[0])*Z+40;Y=(ss[None,:]*u[1]+(base+H[:,None])*n[1])*Z+40;w=cv2.remap(im*255,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)>127
        j0=int(.10*Z)-int(.35*med*Z);j1=int(.10*Z+med*1.0*Z);J=np.arange(max(j0,0),max(j1,j0+8));v_=w[J].astype(np.uint8);K=np.ones((1,4),np.uint8);v_=cv2.morphologyEx(cv2.morphologyEx(v_,cv2.MORPH_CLOSE,K,borderValue=0),cv2.MORPH_OPEN,K,borderValue=0);C=(v_[:,0]>0)+((v_[:,1:]>v_[:,:-1]).sum(1));need=max(3,int((.06 if turn==0 else .15)*med*Z));j=None
        for m in sorted(set(C),reverse=True):
            if m<3: break
            ok=np.r_[0,(C==m).astype(int),0];e=np.diff(ok);a=np.where(e==1)[0];b=np.where(e==-1)[0]
            if (b-a).max()>=need: i=np.argmax(b-a);j=J[(a[i]+b[i]-1)//2];steady=int((b-a).max());break
        if turn==1 and (j is None or m<kept[0]): m,base,w,j,steady=kept
        if j is None: return None
        if turn==0:
            kept=(m,base,w,j,steady)   # the hull's line again, from the feet of the pieces cut: down each piece to where it opens into the hull
            S,E=runs(j);wm=np.median(E-S);F=[]
            for a,b in zip(S,E):
                x=(a+b)//2;y=j;wa=max(b-a,.7*wm)
                while y>1:
                    r=w[y-1];lo_,hi_=max(a-2,0),min(b+2,len(r));z=np.where(r[lo_:hi_])[0]
                    if len(z)==0: break
                    l=lo_+z[0];h=lo_+z[-1]
                    while l>0 and r[l-1] and h-l<3*wa+9: l-=1
                    while h<len(r)-1 and r[h+1] and h-l<3*wa+9: h+=1
                    if h-l>1.9*wa+3: break
                    a,b=l,h+1;y-=1
                F.append((ss[x],base[x]+H[y]))
            F=np.array(F);v=F[:,1].copy()
            for t in range(len(v)): v[t]=np.median(F[max(0,t-2):t+3,1])
            if len(v)>4: v=np.r_[v[0],(v[:-2]+v[1:-1]+v[2:])/3,v[-1]]
            base=np.interp(ss,F[:,0],v)
    S,E=runs(j);nn,lab,st,_=cv2.connectedComponentsWithStats(w[j:].astype(np.uint8),connectivity=8);ht=[]
    for a,b in zip(S,E):
        l=lab[0,a:b];l=l[l>0];ht.append((st[l[0],1]+st[l[0],3])/Z if len(l) else 0)
    ht=np.array(ht);foot=(j-int(.10*Z))/Z;c0=(S+E)/2/Z;wd=(E-S)/Z;L=len(ss)/Z-.02;keep=np.ones(len(S),bool);lo,hi=0,len(S)
    for side in (0,1):
        for t in range(2):
            if hi-lo<4: break
            x=lo if side==0 else hi-1;inn=slice(lo+1,hi) if side==0 else slice(lo,hi-1);gs=np.diff(c0[inn]);gap=(c0[lo+1]-c0[lo]) if side==0 else c0[hi-1]-c0[hi-2];end=(c0[x]-.01 if side==0 else L+.01-c0[x])/L
            big=ht[x]>1.5*np.median(ht[inn]) or wd[x]>2.2*np.median(wd[inn]);far=gap>2.2*np.median(gs) and end<.12
            if big or far or end<.03:
                if side==0: lo+=1
                else: hi-=1
            else: break
    # loose posts further in are no strokes either: a piece twice as high as the rest splits nothing, it stays, but is marked
    o=dict(n=hi-lo,c=c0[lo:hi]-.01,w=wd[lo:hi],h=ht[lo:hi]+max(foot,0),L=L,nl=lo,nr=len(S)-hi,comb=len(q),steady=steady/Z,med=med,hmax=float(ht.max()),up=float(-n[1]),runs=len(S),postl=float(ht[:lo].max()) if lo else 0,postr=float(ht[hi:].max()) if hi<len(S) else 0,ux=float(u[0]),
      bend=float(c[0]) if len(c)==3 else 0.)
    o['nv']=[float(n[0]),float(-n[1])]
    if full: o.update(w_=w,j=j,ss=ss)
    # points for drawing, in the frame of outline(): y up
    s=ss[0]+c0;bb=np.interp(s,ss,base)+foot;XY=np.outer(s,u)+np.outer(bb,n);o['xy']=(XY-.516)*[1,-1];o['lo'],o['hi']=lo,hi;return o
