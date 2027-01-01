"""Of the first chairs with six to twelve limbs: is it the year, or the side from which they were photographed? Square on = the shape covers its own mirror image."""
import sys,os;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,cv2
from chairs import silhouette,SRC
def mirror(b):
    b=b.astype(bool);best=0;x=np.nonzero(b.any(0))[0];c=x[0]+x[-1]
    for d in range(-40,41,4):
        m=np.zeros_like(b);xs=np.arange(b.shape[1]);t=c+d-xs;ok=(t>=0)&(t<b.shape[1]);m[:,t[ok]]=b[:,xs[ok]];best=max(best,(m&b).sum()/(m|b).sum())
    return float(best)
if __name__=='__main__':
    c=pd.read_pickle('g12/chairs_year.pkl');c['sym']=[mirror(silhouette(f'{SRC}/objekt_{i}_nn.png')[0]>0) for i in c.id];c.to_pickle('g12/chairs_year.pkl');c=c[c.year.notna()];c['new']=c.year>=1925;c['front']=c.sym>=.85;print(c.groupby('new').sym.describe().round(2).to_string())
    rowp={6:.857,7:.667,8:.485,9:.336,10:.224,11:.145,12:.092}
    for (n,f),q in c.groupby(['new','front']): print('since 1925' if n else 'before','square on' if f else 'from the side',len(q),'rows',(q.pairs==2).sum(),'for',round(sum(rowp[k] for k in q.k),1),'| six',((q.k==6)&(q.pairs==2)).sum(),'of',(q.k==6).sum())
