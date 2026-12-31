import sys;S=__file__.rsplit('/',2)[0]+'/'
from lib2 import *
def limbs(k):
    """bends on every line that ends free, and on every line between two joints; None for a drawing without joints"""
    A=A_(k);J=[u for u in A if len(A[u])>2]
    if not J: return None,[sum(len(a)==2 for a in A.values())]
    fr=[];inn=[]
    for u in J:
        for v in A[u]:
            b=0;p,q=u,v
            while len(A[q])==2: b+=1;p,q=q,[w for w in A[q] if w!=p][0]
            if len(A[q])==1: fr.append(b)
            elif u<q: inn.append(b)
    return inn,fr
LM={}
def lm(k):
    if k not in LM: LM[k]=limbs(k)
    return LM[k]
def table(items):
    f=collections.Counter();g=collections.Counter();l=collections.Counter()
    for k,c in items:
        if k=='()': continue
        inn,fr=lm(k)
        if inn is None: l[min(fr[0],4)]+=c
        else:
            for b in fr: f[min(b,4)]+=c
            for b in inn: g[min(b,4)]+=c
    P=lambda c:{b:f'{100*c[b]/sum(c.values()):.1f}%' for b in range(5)}
    return sum(f.values()),P(f),sum(g.values()),P(g),sum(l.values()),P(l)
if __name__=='__main__':
    st=collections.Counter(W.values());print('steady figures: limbs, inner lines, lone lines');print(table(st.items()))
    plain=collections.Counter(m for i,(c,w,m) in FULL.items() if m and m!='big' and not AR[i]);print('all figures, plain reading');print(table(plain.items()))
    for g in ('RU','AM','PK','SE','NA','US','AU','NO','IN','IT','FI','PE','EG'):
        c=collections.Counter(W[i] for i in W if D.country[i]==g);t=table(c.items());print(g,t[0],t[1])
    for fam in ('human','animal','vessel'):
        c=collections.Counter(W[i] for i in W if D.family[i]==fam);t=table(c.items());print(fam,t[0],t[1])
    # last digits, four-digit numbers, steady and plain
    for nme,H in (('steady',set(st)),('plain',set(plain))):
        r=np.array([code[n] in H for n in range(1000,10000)]);d=np.arange(1000,10000)%10;print(nme,'four digits, found by last digit',{int(k):round(100*float(r[d==k].mean()),1) for k in range(10)},'ends 5/0 %.1f%%, others %.1f%%'%(100*r[d%5==0].mean(),100*r[d%5!=0].mean()))
    # the same number of lines: drawings with and without a line that bends twice
    for nme,H in (('steady',st),('plain',plain)):
        for n in range(8,14):
            a=[k for k in T[n]];tw=np.array([max(sum(limbs(k),[]) if limbs(k)[0] is not None else [0])>=2 for k in a]);c=np.array([H.get(k,0) for k in a]);print(nme,n-1,'lines: once at most: %d drawings, %.0f%% found, %d figures | a line that bends twice: %d drawings, %.0f%% found, %d figures'%((~tw).sum(),100*(c[~tw]>0).mean(),c[~tw].sum(),tw.sum(),100*(c[tw]>0).mean(),c[tw].sum()))
