"""How alike two outlines are. A figure is filled, set upright as it stands with its longest side at 54 of 64 px, its short side drawn out to the square root of its share (so that a ship is more than a bar), and seen twice: near (blur 1.2 px) and far (how close the ink is, 2.5 px). Likeness = the mean of the two correlations, as it stands or mirrored."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/twins')
import numpy as np,pandas as pd,cv2;cv2.setNumThreads(1)
from near import geo,xyz,km,C
RADII=[0,50,300,1000]
def table(h):
    from deep import everything,AVOID
    d=everything();d=d[(d.half2==h)&d.ok&(d.k>=4)&(d.share>=.97)&(d.rough<1.2)&(d.ink/d.area>=.85)&~d.id.isin(AVOID)].drop_duplicates('id').reset_index(drop=True)
    e=((d.country=='RU')&(d.lon<60))|d.source.str.contains('onega|kanozero|kola');d['land']=d.continent.where(~e,'Europe');return geo(d)
def mask(fid,n=64,s=54,up=4,power=.5):
    from draw import outline
    P=[p*[1,-1] for p in outline(fid)];q=np.vstack(P);e=np.ptp(q,0);f=(e.min()/e.max())**(power-1);z=np.array([f,1.]) if e[0]<e[1] else np.array([1.,f])
    im=np.zeros((n*up,n*up),np.uint8);cv2.fillPoly(im,[np.round((p*z*s+n/2)*up*16-8).astype(np.int32) for p in P],255,cv2.LINE_8,4);return cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA)
def masks(ids): return np.stack([mask(f) for f in ids])
def nrm(X): X-=X.mean(1,keepdims=True);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;return X*np.float32(.5**.5)
def feat(M):
    A=np.empty((len(M),1600),np.float32);B=np.empty((len(M),1024),np.float32)
    for i,m in enumerate(M):
        m=np.ascontiguousarray(m);A[i]=cv2.resize(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2),(40,40),interpolation=cv2.INTER_AREA).ravel()
        D=cv2.distanceTransform((m<100).astype(np.uint8),cv2.DIST_L2,5);B[i]=cv2.resize(np.exp(-(D/2.5)**2/2),(32,32),interpolation=cv2.INTER_AREA).ravel()
    return np.hstack([nrm(A),nrm(B)])
def all_against_all(d,M,B=800,K=6):
    X=feat(M);Y=feat(M[:,:,::-1]);U=xyz(d);c=d.land.map({x:i for i,x in enumerate(C)}).values;src=pd.factorize(d.source)[0];rk=pd.factorize(d.rock)[0];N=len(d);idx=[np.where(c==j)[0] for j in range(6)]
    J=np.zeros((N,6,K),np.int32);V=np.zeros((N,6,K),np.float32);RJ=np.zeros((N,4),np.int32);RV=np.zeros((N,4),np.float32);FAR=np.zeros((N,4),np.float32)
    for a in range(0,N,B):
        s=np.maximum(X[a:a+B]@X.T,X[a:a+B]@Y.T);bad=(src[a:a+B,None]==src[None])|(rk[a:a+B,None]==rk[None]);s[bad]=-1;D=6371*np.arccos(np.clip(U[a:a+B]@U.T,-1,1))
        for j in range(6):
            t=s[:,idx[j]];o=np.argpartition(-t,K,1)[:,:K];v=np.take_along_axis(t,o,1);q=np.argsort(-v,1);J[a:a+B,j]=idx[j][np.take_along_axis(o,q,1)];V[a:a+B,j]=np.take_along_axis(v,q,1)
        for r,R in enumerate(RADII):
            s[D<R]=-1;RJ[a:a+B,r]=s.argmax(1);RV[a:a+B,r]=s.max(1);ok=~bad&(D>=R);FAR[a:a+B,r]=(ok&(c[a:a+B,None]!=c[None])).sum(1)/np.maximum(ok.sum(1),1)
    return dict(J=J,V=V,RJ=RJ,RV=RV,FAR=FAR)
if __name__=='__main__':
    assert sys.argv[1]=='0'
    from deep import also_atlas
    also_atlas();d=table(0);M=masks(d.id);np.save('deep/twins/M0.npy',M);d.to_parquet('deep/twins/D0.parquet');print(len(d),d.land.value_counts().to_dict(),flush=True)
    np.savez('deep/twins/N0.npz',**all_against_all(d,M))
