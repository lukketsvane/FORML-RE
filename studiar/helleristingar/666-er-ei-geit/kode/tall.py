"""every number the paper uses, on the figures the program counts the same in all 28 ways"""
import sys;sys.argv=['x']
from elbow import *
X={i:k for i,k in W.items() if share(i)>=1-1e-9};ST=collections.Counter(X.values());HV=set(ST)
if __name__=='__main__':
    N=len(X);print('figures',N,'drawings',len(ST),'countries',len({D.country[i] for i in X}),'once',sum(v==1 for v in ST.values()),'all tracings',int((~AR).sum()))
    c=np.array(sorted(ST.values(),reverse=True));cu=np.cumsum(c)/N;print('first n hold',{n:round(float(cu[n-1]),3) for n in (1,2,5,8,12,20,50,100)})
    for k,v in ST.most_common(16): print('  ',name_of(k),v,len({D.country[i] for i in X if X[i]==k}),collections.Counter(D.family[i] for i in X if X[i]==k).most_common(4))
    r=np.array([code[n] in HV or n==1 for n in range(1,10001)]);a=np.arange(1,10001);print('found of the first',{m:int(r[:m].sum()) for m in (24,50,100,200,500,1000,10000)},'missing of 1-100',[n for n in range(1,101) if not r[n-1]])
    f=a>=1000;print('four digits by last digit',{d:round(100*float(r[f&(a%10==d)].mean()),1) for d in range(10)},'5/0 %.2f others %.2f'%(100*r[f&(a%5==0)].mean(),100*r[f&(a%5!=0)].mean()),'up to 10,000: 5/0 %d of 2000, others %d of 8000'%(r[a%5==0].sum(),r[a%5!=0].sum()))
    t=table(ST.items());print('limbs',t)
    inn=collections.Counter();lim=collections.Counter();lon=collections.Counter()
    for k,v in ST.items():
        if k=='()': continue
        I,F=lm(k)
        if I is None: lon[min(F[0],9)]+=v
        else:
            for b in F: lim[b]+=v
            for b in I: inn[b]+=v
    print('limbs by bends',sorted(lim.items()),'twice+ %.2f%%'%(100*sum(v for b,v in lim.items() if b>1)/sum(lim.values())));print('lone',sorted(lon.items()),'twice+ %.1f%%'%(100*sum(v for b,v in lon.items() if b>1)/sum(lon.values())));print('inner',sorted(inn.items()))
    for g in [g for g,_ in collections.Counter(D.country[i] for i in X).most_common(14)]:
        s=collections.Counter(X[i] for i in X if D.country[i]==g);l=collections.Counter()
        for k,v in s.items():
            if k!='()' and lm(k)[0] is not None:
                for b in lm(k)[1]: l[min(b,2)]+=v
        print('  ',g,sum(s.values()),'limbs',sum(l.values()),'twice+ %.1f%%'%(100*l[2]/max(1,sum(l.values()))),end=';')
    print()
    for fam in ('human','animal','vessel'):
        l=collections.Counter()
        for i in X:
            if D.family[i]==fam and X[i]!='()' and lm(X[i])[0] is not None:
                for b in lm(X[i])[1]: l[min(b,2)]+=1
        print('  ',fam,sum(l.values()),'twice+ %.2f%%'%(100*l[2]/sum(l.values())))
    print('by lines possible/found',{n-1:(len(T[n]),sum(k in HV or k=='()' for k in T[n])) for n in range(1,13)})
    for n in range(8,14):
        a_=[k for k in T[n]];tw=np.array([max(sum(limbs(k),[]) if limbs(k)[0] is not None else [0])>=2 for k in a_]);c=np.array([ST.get(k,0) for k in a_]);print('  ',n-1,'lines: once at most %d drawings %.0f%% found %d figures | bends twice: %d drawings %.0f%% found %d figures'%((~tw).sum(),100*(c[~tw]>0).mean(),c[~tw].sum(),tw.sum(),100*(c[tw]>0).mean(),c[tw].sum()))
