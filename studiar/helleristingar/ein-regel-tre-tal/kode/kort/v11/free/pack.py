"""push figures apart until nothing touches: every figure is a set of points on its outline"""
import numpy as np
from scipy.spatial import cKDTree
def sample(P,M):
    """M points along the outlines of a figure"""
    S=[np.vstack([p,p[:1]]) for p in P];L=np.array([np.hypot(*np.diff(s,axis=0).T).sum() for s in S]);o=[]
    n=np.maximum((M*L/L.sum()).astype(int),0);n[np.argmax(L)]+=M-n.sum()
    for s,k in zip(S,n):
        if k<=0: continue
        c=np.r_[0,np.cumsum(np.hypot(*np.diff(s,axis=0).T))];t=np.linspace(0,c[-1],k,endpoint=False);o.append(np.c_[np.interp(t,c,s[:,0]),np.interp(t,c,s[:,1])])
    return np.vstack(o)
def nearest(X,pos,reach):
    """for every pair of neighbours: shortest way between them and its direction"""
    pr=cKDTree(pos).query_pairs(reach,output_type='ndarray');m=np.empty(len(pr));v=np.empty((len(pr),2))
    for a in range(0,len(pr),1500):
        p=pr[a:a+1500];A=X[p[:,0]]+pos[p[:,0]][:,None];B=X[p[:,1]]+pos[p[:,1]][:,None];d=A[:,:,None]-B[:,None];q=(d**2).sum(-1).reshape(len(p),-1);i=q.argmin(1);m[a:a+1500]=np.sqrt(q[np.arange(len(p)),i]);v[a:a+1500]=d.reshape(len(p),-1,2)[np.arange(len(p)),i]
    return pr,m,v
def relax(X,pos,wall,reach,want=.35,steps=120,home=.02,cap=.35,hold=None):
    """wall(points n×M×2) gives a push n×2; want: the way that should lie between two figures"""
    pos=pos.copy();h0=pos.copy()
    for it in range(steps):
        pr,m,v=nearest(X,pos,reach);d=pos[pr[:,0]]-pos[pr[:,1]];d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];u=np.where((m>.08)[:,None],v/np.maximum(m,1e-6)[:,None],d);u=.6*u+.4*d
        f=np.clip(want-m,0,None)*.5+.05*np.exp(-m/want);F=np.zeros_like(pos);np.add.at(F,pr[:,0],u*f[:,None]);np.add.at(F,pr[:,1],-u*f[:,None])
        F+=wall(X+pos[:,None])+(h0-pos)*home
        if hold is not None: F[hold]=0
        s=np.hypot(*F.T);pos+=F*np.minimum(1,cap/np.maximum(s,1e-9))[:,None]
    pr,m,v=nearest(X,pos,reach);return pos,pr,m
def relax_few(X,pos,wall,reach,want=2.5,steps=200,home=.01,cap=.8,hold=None):
    """as relax, for a few figures with many points: one search tree for each figure, built once"""
    pos=pos.copy();h0=pos.copy();T=[cKDTree(x) for x in X]
    def near():
        pr=cKDTree(pos).query_pairs(reach,output_type='ndarray');m=np.empty(len(pr));v=np.empty((len(pr),2))
        for n,(a,b) in enumerate(pr):
            q=X[a]+pos[a]-pos[b];d,i=T[b].query(q);k=int(d.argmin());m[n]=d[k];v[n]=q[k]-X[b][i[k]]
        return pr,m,v
    for it in range(steps):
        pr,m,v=near();d=pos[pr[:,0]]-pos[pr[:,1]];d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];u=np.where((m>.12)[:,None],v/np.maximum(m,1e-6)[:,None],d);u=.65*u+.35*d
        f=np.clip(want-m,0,None)*.45+.05*np.exp(-m/want);F=np.zeros_like(pos);np.add.at(F,pr[:,0],u*f[:,None]);np.add.at(F,pr[:,1],-u*f[:,None])
        F+=np.array(wall(X,pos))+(h0-pos)*home
        if hold is not None: F[hold]=0
        s=np.hypot(*F.T);pos+=F*np.minimum(1,cap/np.maximum(s,1e-9))[:,None]
    pr,m,v=near();return pos,pr,m
