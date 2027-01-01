"""The zero as the reader sees it: drawings that follow the count, read and cut as the rock figures are."""
import sys,glob;sys.path.insert(0,'work')
from price import *
from a6_crowd import frame,F
deep=lambda r:r['size']-r['pairs'];deep.__name__='deep'
R=[]
for f in sorted(glob.glob('work/more_*.pkl')): R+=pickle.load(open(f,'rb'))
R=pd.DataFrame(R,columns=['al','k','true','kr','read','c10','c15','c20','maxr','asked']);print('drawings',len(R));R.to_pickle('work/more.pkl')
print(R.groupby('k').size().to_dict());print('read',R[R.kr.between(4,16)].groupby('kr').agg(n=('k','size'),clear=('k',lambda x:(R.loc[x.index,'c10']==R.loc[x.index,'read']).sum())).T.to_string())
f1=Fit(['size']);f2=Fit(['pairs',deep])
def show(name,X,B=400):
    for f in(f1,f2):
        r=f.run(X,by=None,B=B);print('%-34s'%name,' | '.join('%s %.3f [%.3f-%.3f]'%(c if isinstance(c,str) else c.__name__,m,a,b) for c,m,a,b in zip(f.cols,r['m'],r['lo'],r['hi'])),'| n',r['n'],flush=True)
show('true form, 8-12 drawn',frame(R.k,R.true))
a=frame(R.kr,R.read,cl=R.c10==R.read,cl15=R.c15==R.read)
show('as read, joints in doubt too',a);show('as read, clear',a[a.cl]);show('as read, clear at 1.5',a[a.cl15])
c=R[(R.c10==R.read)&R.kr.between(8,12)];print('among clear with 8-12 read: limbs right %.3f, form right %.3f, n %d'%((c.k==c.kr).mean(),(c.true==c.read).mean(),len(c)))
E=pd.read_pickle('work/E.pkl');C=E[E.clear&E.k_t33.between(8,12)];print('rock, clear by k',C.groupby('k_t33').size().to_dict(),'rows',C.groupby('k_t33').row.mean().round(3).to_dict())
z=a[a.cl&a.k_t33.between(8,12)];rw=np.array([T[k][i]['row'] for k,i in zip(z.k_t33,z.ix)]);print('crowd, clear by k',z.groupby('k_t33').size().to_dict(),'rows',pd.Series(rw).groupby(z.k_t33.values).mean().round(3).to_dict())
z=a[a.k_t33.between(8,12)];rw=np.array([T[k][i]['row'] for k,i in zip(z.k_t33,z.ix)]);print('crowd, all as read rows',pd.Series(rw).groupby(z.k_t33.values).mean().round(3).to_dict());U=E[E.k_t33.between(8,12)];print('rock, all usable rows',U.groupby('k_t33').row.mean().round(3).to_dict())
