"""In which books does the name follow the outline? A cut in height over breadth is tried between people and four-legged animals, book by book, and the twenty figures nearest to the best cut are looked at. Where names were given by eye they fall on both sides of it. Where the cut was the name hardly any do."""
import sys,json;sys.path.insert(0,'work')
from base import *
FOUR=['caprid','quadruped_other','bovid','deer','horse','canid','feline_predator','zoomorph']
def table():
    D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup].copy();U['r']=np.log(U.h/U.w);U['src']=U.source.astype(str);U['who']=np.where(U.catalogue=='anthropomorph','p',np.where(U.catalogue.isin(FOUR)|U.family.eq('animal'),'a',''));R=[]
    for s,q in U[U.who!=''].groupby('src'):
        n=q.who.value_counts()
        if n.get('p',0)<25 or n.get('a',0)<25: continue
        q=q.sort_values('r');r=q.r.to_numpy();p=(q.who=='p').to_numpy();miss=np.r_[0,np.cumsum(p)]+((~p).sum()-np.r_[0,np.cumsum(~p)]);i=int(np.argmin(miss));t=(r[max(i-1,0)]+r[min(i,len(r)-1)])/2;w=(r>t)!=p;m=np.argsort(np.abs(r-t))[:20]
        R.append((s,n['p'],n['a'],float(np.exp(t)),100*w.mean(),int(w[m].sum())))
    return U,pd.DataFrame(R,columns=['book','people','animals','cut','wrong','of_twenty'])
if __name__=='__main__':
    U,R=table();R=R.sort_values(['of_twenty','wrong']);print(R.round(1).to_string(index=False));CUT=sorted(R[(R.of_twenty<=3)&(R.wrong<5)].book);json.dump(CUT,open('work/named.json','w'),indent=1);print(len(CUT),'of',len(R),CUT)
    q=U[U.k_t33.between(6,12)&(U.catalogue=='anthropomorph')];c=q[q['c1.0']==q.cub_t33];print('people, 6 to 12 limbs',len(q),'in those books',q.src.isin(CUT).sum(),'| clear',len(c),c.src.isin(CUT).sum(),'| of the clear the name stands',(c.mclass=='anthropomorph').sum(),(c[c.src.isin(CUT)].mclass=='anthropomorph').sum())
    for b in CUT:
        s=c[c.src==b]
        if len(s)>19: print(f'   {b:32s} clear people {len(s):4d} name stands {(s.mclass=="anthropomorph").sum()}')
    o=c[~c.src.isin(CUT)];print('   the others',len(o),'stands',(o.mclass=='anthropomorph').sum())
