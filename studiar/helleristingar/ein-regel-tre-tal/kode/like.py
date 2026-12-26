"""Likeness of limbs as a function of how far apart they sit round the outline. 0: as unlike as limbs of different figures; 1: identical."""
import numpy as np
def pairs(L,field,maxd=6):
    """L sorted by figure and position. Returns for every separation d (round the outline, the short way) arrays of value pairs, figure ids and tip counts."""
    v=L[field].to_numpy(float);i=L.i.to_numpy();s=np.flatnonzero(np.r_[True,i[1:]!=i[:-1]]);n=np.diff(np.r_[s,len(i)]);O={}
    for d in range(1,maxd+1):
        a=[];b=[];f=[];k=[]
        for m in np.unique(n):
            if m<2*d and not(m==2*d): continue
            S=s[n==m];cnt=m if m!=2*d else d
            j=np.arange(cnt);A=(S[:,None]+j).ravel();B=(S[:,None]+(j+d)%m).ravel();a.append(A);b.append(B);f.append(np.repeat(i[S],cnt));k.append(np.full(len(A),m))
        if a: a,b,f,k=map(np.concatenate,(a,b,f,k));O[d]=(v[a],v[b],f,k)
    return O
def icc(x,y,mu=0.,var=None):
    """symmetric correlation about the population mean"""
    c=((x-mu)*(y-mu)).mean();v=(((x-mu)**2).mean()+((y-mu)**2).mean())/2 if var is None else var;return c/v
