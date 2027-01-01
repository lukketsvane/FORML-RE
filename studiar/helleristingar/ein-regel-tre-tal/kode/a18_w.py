"""Where does w=.48 come from, and does the law w describe the forms? Fit w (places that make a new pair) on several sets; resample places."""
import sys;sys.path.insert(0,'work')
from price import *
KS=range(4,17);IX={k:{r['code']:i for i,r in enumerate(T[k])} for k in KS}
Mn={};Mo={};NN={}
for k in range(4,16):
    n=len(T[k]);Mn[k]=np.zeros((n,len(T[k+1])));Mo[k]=np.zeros_like(Mn[k])
    for i,r in enumerate(T[k]):
        A=read(r['code'])
        for u,v in stretches(A):
            B=add(A,u,v);(Mn if pairs(B)>r['pairs'] else Mo)[k][i,IX[k+1][canon(B)]]+=1
def law(w,hi=12):
    P={4:np.ones(1)}
    for k in range(4,hi): 
        M=w*Mn[k]+Mo[k];P[k+1]=P[k]@(M/M.sum(1)[:,None])
    return P
GRID=np.exp(np.linspace(np.log(.15),np.log(2.5),57));LG=[law(w) for w in GRID]
def table_of(X,lo,hi,rows):
    """log likelihood of every place at every w"""
    X=X[X.k_t33.between(lo,hi)]
    if not rows: X=X[~X.row]
    g=pd.factorize(X.place)[0];L=np.zeros((g.max()+1,len(GRID)))
    for j,P in enumerate(LG):
        q={k:(np.log(P[k]) if rows else np.log(P[k]/max(P[k][[not r['row'] for r in T[k]]].sum(),1e-300))) for k in range(lo,hi+1)}
        np.add.at(L[:,j],g,np.array([q[k][i] for k,i in zip(X.k_t33,X.ix)]))
    return L,len(X)
def best(l):
    j=int(np.argmax(l));
    if 0<j<len(l)-1:
        a,b,c=l[j-1:j+2];d=.5*(a-c)/(a-2*b+c)
    else: d=0
    return float(np.exp(np.log(GRID[0])+(j+d)*(np.log(GRID[1])-np.log(GRID[0]))))
def show(name,X,lo,hi,rows,B=1000):
    L,n=table_of(X,lo,hi,rows);rng=np.random.default_rng(6);G=len(L);b=[best(L[rng.integers(G,size=G)].sum(0)) for _ in range(B)];print('%-34s limbs %d-%d rows %-5s w %.2f [%.2f-%.2f] n %d places %d'%(name,lo,hi,rows,best(L.sum(0)),*np.percentile(b,[2.5,97.5]),n,G),flush=True)
if __name__=="__main__":
    E=pd.read_pickle('work/E.pkl');E['place']=E.place.astype(str);C=E[E.clear]
    for nm,X in dict(clear=C,clear_painted=C[C.technique=='painting'],clear_people=C[C.mclass=='anthropomorph'],clear_no_brandberg=C[C.country!='NA'],clear15=C[C.clear15],all_usable=E).items():
        for lo,hi,rows in((8,12,False),(6,12,True)): show(nm,X,lo,hi,rows,300)
    R=pd.read_pickle('work/more.pkl')
    from a6_crowd import frame
    a=frame(R.kr,R.read,cl=R.c10==R.read);a['place']=np.arange(len(a)).astype(str);a['row']=[T[k][i]['row'] for k,i in zip(a.k_t33,a.ix)]
    show('count drawings read, clear',a[a.cl],8,12,False,300);show('count drawings read, all',a,8,12,False,300);show('count drawings read, clear',a[a.cl],6,12,True,300)
