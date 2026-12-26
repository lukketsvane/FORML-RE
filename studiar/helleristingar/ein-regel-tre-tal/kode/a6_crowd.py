import sys;sys.path.insert(0,'work')
from price import *
from collections import Counter
R=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=['al','k','true','kr','read','c10','c15','c20','maxr','asked'])
F={k:{r['code']:i for i,r in enumerate(T[k])} for k in T}
def frame(k,code,**kw):
    d=pd.DataFrame(dict(k_t33=np.asarray(k),code=np.asarray(code,object)));
    for a,b in kw.items(): d[a]=np.asarray(b)
    d=d[d.k_t33.between(4,16)].copy();mm={c:canon(read(c)) for c in d.code.unique()};d['ix']=[F[k].get(mm[c],-1) for k,c in zip(d.k_t33,d.code)];return d[d.ix>=0]
f=Fit(['size'])
def show(name,X,fit=f,B=400):
    r=fit.run(X,by=None,B=B);print('%-34s'%name,' '.join('%s %.3f [%.3f-%.3f]'%(c,m,a,b) for c,m,a,b in zip(fit.cols,r['m'],r['lo'],r['hi'])),'n',r['n'])
if __name__=='__main__':
    print(R.groupby(['al','k']).size().unstack().to_string())
    for al in (.35,.5,.65,.8):
        Q=R[R.al==al];print('al',al,'n',len(Q),'limbs read right %.3f'%(Q.k==Q.kr).mean(),'form read right %.3f'%(Q.true==Q.read).mean(),'clear %.3f'%(Q.c10==Q.read)[Q.kr.between(8,12)].mean(),'right among clear, 8-12 read %.3f'%(Q.true==Q.read)[(Q.c10==Q.read)&Q.kr.between(8,12)].mean())
        show('  true form, 8-12 drawn',frame(Q.k,Q.true))
        a=frame(Q.kr,Q.read,cl=Q.c10==Q.read,cl15=Q.c15==Q.read)
        show('  as read, all',a);show('  as read, clear 1.0',a[a.cl]);show('  as read, clear 1.5',a[a.cl15])
        c=Q[(Q.c10==Q.read)&Q.kr.between(8,12)];show('  true form of the clear ones',frame(c.k,c.true))
