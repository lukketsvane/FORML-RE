"""The re-cut figures of Aspeberget: at every joint where exactly one of the three lines was cut later, is the later line the one that ends there?"""
import sys;sys.path.insert(0,'work')
import numpy as np,json,cv2
from stone import pair,tree,R
def way(p,r0,reach=.06):
    """the way a line leaves the joint at p[0]: from just outside the joint to a little further on"""
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];L=s[-1];a=min(1.3*r0,.45*L);b=min(L,a+max(reach,1.5*r0));at=lambda t:np.array([np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]);d=at(b)-at(a);n=np.hypot(*d);return (d/n if n>1e-9 else np.array([1.,0.])),L
def joints(E):
    """one entry a joint: node, the three edges (index, end), angle between each two; E = [(u,v,polyline,radii)]"""
    A={}
    for j,(u,v,p,r) in enumerate(E): A.setdefault(u,[]).append((j,0));A.setdefault(v,[]).append((j,-1))
    o=[]
    for u,L in A.items():
        if len(L)!=3: continue
        D=[]
        for j,e in L: p,r=E[j][2],E[j][3];p,r=(p,r) if e==0 else (p[::-1],r[::-1]);d,l=way(p,r[0]);D.append((j,e,d,l,r[0]))
        ang=[np.degrees(np.arccos(np.clip(D[a][2]@D[b][2],-1,1))) for a,b in ((0,1),(0,2),(1,2))];o.append((u,[(d[0],d[1],d[3]) for d in D],ang,D[0][4]))
    return o,A
def whole(m):
    """the old cutting with the hollow of a hull filled in"""
    f=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));q=np.pad(f,1);h=np.zeros((q.shape[0]+2,q.shape[1]+2),np.uint8);b=q.copy();cv2.floodFill(b,h,(0,0),1);return (f|(1-b[1:-1,1:-1])).astype(np.uint8)
o=[];T=[]
for i,r in enumerate(R):
    old,new,cm=pair(r);t,f=tree(new);w=max(np.ptp(np.nonzero(f)[0]),np.ptp(np.nonzero(f)[1]));O=cv2.dilate(whole(old),np.ones((5,5),np.uint8))
    E=[(u,v,np.asarray(p,float)[:,:2]/w,np.asarray(p,float)[:,2]/w) for u,v,L,p in t.E.values()];J,A=joints(E)
    # an edge is later when the part of it beyond its joints lies off the old cutting
    def off(j):
        p=np.round(E[j][2]*w).astype(int);n=len(p);q=p[int(.35*n):max(int(.65*n),int(.35*n)+1)];return 1-O[np.clip(q[:,1],0,O.shape[0]-1),np.clip(q[:,0],0,O.shape[1]-1)].mean()
    late=[off(j)>.5 for j in range(len(E))]
    # all that lies beyond an edge, seen from a joint
    for u,L,ang,r0 in J:
        k=int(np.argmax(ang));s=3-sum(((0,1),(0,2),(1,2))[k]);l=[late[x[0]] for x in L];T.append(sum(l))
        if sum(l)==1: o.append((i,l[s],round(max(ang)),round(sorted(ang)[1]),round(min(ang))))
print('joints by number of later lines',np.bincount(T));print(len(o),'joints with one later line; the later one ends there in',sum(x[1] for x in o),'; by lot',round(len(o)/3,1))
for x in o: print(*x)
