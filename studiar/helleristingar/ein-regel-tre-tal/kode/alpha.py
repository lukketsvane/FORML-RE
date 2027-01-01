"""One rule, add a limb, with one number for where: weight alpha on inner stretches and 1-alpha on limbs (after Ford's alpha model). alpha=1/2 is the counting law."""
import sys;sys.path.insert(0,'work')
import numpy as np
from functools import lru_cache
from trees import parse,moves
from core import forms,index,law,feats,tally,loglik,explained,misplaced,sampling,fit1
@lru_cache(None)
def step(k):
    """matrices from forms with k tips to forms with k+1: number of inner stretches and of limbs whose split gives the new form"""
    F=forms(k,True);G=index(k+1,True);I=np.zeros((len(F),len(G)));L=np.zeros_like(I)
    for i,c in enumerate(F):
        for a,t,n in moves(c):
            if a=='edge': (I if t==0 else L)[i,G[n]]+=1
    return I,L
def grow(al,hi):
    P={4:np.ones(1)}
    for k in range(4,hi):
        I,L=step(k);P[k+1]=P[k]@(al*I+(1-al)*L)/(k-3*al)
    return P
def fit_alpha(O,lo=6):
    hi=max(O);f=lambda a:loglik({k:o for k,o in O.items() if k>=lo},grow(a,hi));return fit1(f,0.,1.,30)
def fit_aut(O):
    f=lambda a:loglik(O,{k:law(k,cubic=True,a=a) for k in O});return fit1(f,-1.,4.,40)
def forks_expected(al,hi):
    E={4:2.}
    for k in range(4,hi): E[k+1]=E[k]+(1-al)*(k-2*E[k])/(k-3*al)
    return E
if __name__=='__main__':
    P=grow(.5,13);print('alpha=1/2 is the counting law:',max(np.abs(P[k]-law(k,cubic=True)).max() for k in range(4,14)))
    E=forks_expected(.5,40);print('forks, recursion against k(k-1)/(2(2k-5)):',max(abs(E[k]-k*(k-1)/(2*(2*k-5))) for k in E))
    E3=forks_expected(.3,13);Q=grow(.3,13);cnt=lambda c:(lambda A:sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3))(parse(c));print('forks, recursion against full enumeration at alpha=.3:',max(abs(E3[k]-sum(p*cnt(c) for p,c in zip(Q[k],forms(k,True)))) for k in range(4,14)))
    r=np.random.default_rng(0)
    for al in (0.,.2,.5,.65,.9,1.):
        P=grow(al,12);e=[];x=[]
        for _ in range(20):
            O={k:r.multinomial(n,P[k]).astype(float) for k,n in zip(range(6,13),(2000,1500,1000,700,500,350,250))};e.append(fit_alpha(O));x.append(explained(O,{k:law(k,cubic=True) for k in O}))
        print('alpha',al,'recovered %.3f sd %.3f | share explained by the counting law %.3f'%(np.mean(e),np.std(e),np.mean(x)))
