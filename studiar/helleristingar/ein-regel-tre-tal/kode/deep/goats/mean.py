"""a figure in the goat's own frame, and the mean goat of a place"""
from parts import *
OFF=.5403
def inframe(f):
    """polygons of the figure: hindmost leg at 0,0, foot of the horn at 1,0, head to the right, y up"""
    q=lines()[f];r=read(q);a=r['right']*r['side'];up=-r['down'];M=np.c_[a,up];leg=sorted(r['legs'],key=lambda j:q[j][4][0,:2]@a);o=q[leg[0]][4][0,:2].astype(float);h=(q[r['horn']][4][0,:2]-o)@M;b=np.hypot(*h);c,s=h/b;R=np.array([[c,-s],[s,c]])
    return [((np.c_[p[:,0]+OFF,-p[:,1]+OFF]-o)@M@R)/b for p in outline(f)]
def goats(half=0):
    t=pd.read_parquet('deep/goats/t0.parquet') if half==0 else table(1);t=t.drop(columns=[c for c in ['ly'] if c in t]);t['ly']=[foot(lines()[f]) for f in t.id];return tidy(t[t.reg!='other'])
def mean(q):
    """median of each limb: the four legs of the goats with four, the longest horn, the tail and the muzzle of those that show one"""
    N=int(pd.Series(q.n_legs).value_counts().idxmax());P={'l':[[] for _ in range(N)],'h':[],'t':[],'m':[]};L=lines()
    for f,n in zip(q.id,q.n_legs):
        Y,leg,h,b,r=frame(L[f]);P['h'].append(resample(Y[h],25))
        if n==N and min(np.hypot(*np.diff(Y[j],axis=0).T).sum() for j in leg)>.12:
            for i,j in enumerate(leg): P['l'][i].append(resample(Y[j],6))
        for j in range(len(Y)):
            if j in leg or j==h: continue
            if Y[j][0,0]<.2 and Y[j][-1,0]<.35: P['t'].append(resample(Y[j],6))
            elif Y[j][0,0]>.8 and Y[j][-1,0]>1 and Y[j][-1,1]<.35: P['m'].append(resample(Y[j],6))
    # a horn is averaged by its steps, so that the mean of many bows is a bow of the mean length
    def bow(H):
        H=np.array(H);d=np.diff(H,axis=0) if 0 else np.diff(H,axis=1);l=np.hypot(d[...,0],d[...,1]);a=np.unwrap(np.arctan2(d[...,1],d[...,0]),axis=1);a=np.where(a[:,:1]<-np.pi/2,a+2*np.pi,a);L=np.median(l.sum(1));A=np.median(a,0);from scipy.ndimage import gaussian_filter1d as g;A=g(A,2.,mode='nearest');s=np.c_[np.cos(A),np.sin(A)]*L/len(A);return np.vstack([np.median(H[:,0],0),np.median(H[:,0],0)+np.cumsum(s,0)])
    
    def on(X):
        from scipy.ndimage import gaussian_filter1d as g
        X=resample(np.vstack([[np.clip(X[0,0],0,1),0],X]),40);Y=g(X,5.,axis=0,mode='nearest');Y[0]=X[0];Y[-1]=X[-1];return Y
    return dict(l=[on(bow(x)) for x in P['l']],h=bow(P['h']),t=on(bow(P['t'])),m=on(bow(P['m'])),n4=len(P['l'][0]),N=N)
NAME={'Syunik':'Syunik, Armenia','Geghama':'Geghama, Armenia','Altai':'The Altai','Indus':'The upper Indus'}
ORDER=['Altai','Indus','Geghama','Syunik']

def ends(q):
    """the points that every goat has: hindmost and foremost leg, five along the horn, the tail, the muzzle"""
    L=lines();a=[[],[]];M=mean(q)
    for f in q.id:
        Y,leg,h,b,r=frame(L[f]);a[0].append(Y[leg[0]][-1]);a[1].append(Y[leg[-1]][-1])
    H=resample(M['h'],6)[1:];return np.vstack([[0,0],[.5,0],[1,0],np.median(np.array(a[0])[:,:2],0),np.median(np.array(a[1])[:,:2],0),H,M['t'][-1],M['m'][-1]]),M
