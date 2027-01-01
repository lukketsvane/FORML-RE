"""Rub out every limb on rock figures with 11 or more limbs. Only rests that no way of untangling a doubtful joint could change."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import pandas as pd,numpy as np
from base import usable
from mlib import *
from a8_rub import rub
D=pd.read_parquet('work/D.parquet',columns=['id','share','media_type','mclass','dup','k_t33','cub_t33','c1.0','technique','country','source','site']);U=D[usable(D)&~D.dup&(D.k_t33>=11)].copy();U['place']=U.source.astype(str)+'|'+U.site.astype(str)
def rest(c):
    """rest of the tree with close joints merged; None if a tangled joint could change it"""
    A=read(c)
    for u in A:
        if len(A[u])>1:
            a=sum(len(A[v])==1 for v in A[u]);b=len(A[u])-a
            if not((a<=1 and b<=3) or (b==1 and a<=3)): return None
    B={u:[v for v in A[u] if len(A[v])>1] for u in A if len(A[u])>1}
    if len(B)<2: return None
    for u in [u for u in B if len(B[u])==2]:
        x,y=B.pop(u);B[x][B[x].index(u)]=y;B[y][B[y].index(u)]=x
    return sum(len(v)==1 for v in B.values()),canon(B)
r=[rest(c) for c in U['c1.0']];U['left']=[x[0] if x else 0 for x in r];U['rest']=[x[1] if x else '' for x in r];G=U[U.left>0];print('figures with 11 or more limbs',len(U),'rest beyond doubt',len(G),'limbs left',G.left.value_counts().sort_index().to_dict())
print('share of limbs left, all as read: %.3f; the count for the same figures: %.3f'%(sum(pairs(read(c)) for c in U.cub_t33)/U.k_t33.sum(),sum(k*(k-1)/(2*(2*k-5)) for k in U.k_t33)/U.k_t33.sum()))
rng=np.random.default_rng(0)
def show(nm,G):
    for k in(6,7,8,9):
        q=G[G.left==k]
        if len(q)<20: continue
        t=table(k);row=[x for x in t if x['row']][0];y=(q.rest==row['code']).values.astype(float);g=pd.factorize(q.place)[0];n=g.max()+1;S=np.bincount(g,weights=y,minlength=n);N=np.bincount(g,minlength=n);i=rng.integers(n,size=(4000,n));b=100*S[i].sum(1)/N[i].sum(1)
        p=np.array([x['p'] for x in t]);o=np.array([(q.rest==x['code']).sum() for x in t]);tv=abs(o/o.sum()-p).sum()/2;lu=np.array([abs(rng.multinomial(len(q),p)/len(q)-p).sum()/2 for _ in range(2000)])
        print('%-14s %d left: rows %.0f of 100 [%.0f-%.0f], count %.0f | would change form %.0f, luck %.0f [up to %.0f] | n %d places %d'%(nm,k,100*y.mean(),*np.percentile(b,[2.5,97.5]),100*row['p'],100*tv,100*lu.mean(),100*np.percentile(lu,97.5),len(q),n))
show('all',G);show('not ships',G[G.mclass!='bronze_age_ship']);show('no Brandberg',G[G.country!='NA'])
