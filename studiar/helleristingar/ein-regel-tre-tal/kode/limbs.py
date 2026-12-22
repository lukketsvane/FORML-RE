"""One row per limb, in order round the outline: length beyond the body, breadth, bend, joint. Lengths are shares of figure length."""
import sys,pickle;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from joblib import Parallel,delayed
def rows(r,key):
    if 'L' not in r or not r['L'] or 'ord' not in r: return []
    pos={int(t):j for j,t in enumerate(r['ord'])};o=[]
    for l in r['L']:
        X=l['X'];t=int(l['tip'])
        if t not in pos: continue
        c=X[-1,:2]-X[0,:2];h=float(np.hypot(*c));d=np.diff(X[:,:2],axis=0);s=float(np.hypot(d[:,0],d[:,1]).sum())
        q=X[:,:2]-X[0,:2];bend=float(((c[0]*q[:,1]-c[1]*q[:,0])/max(h,1e-6)).mean()/max(s,1e-6))   # signed, share of length
        o.append((key,pos[t],l['p'],l['w'],float(2*np.median(X[:9,2])),bend,int(l['base']),float(np.arctan2(c[1],c[0])),float(X[-1,0]),float(X[-1,1])))
    return o
COL=['i','pos','p','w','b','bend','joint','dir','x','y']
def part(a): return sum((rows(r,r['i']) for r in pickle.load(open(f'work/g/{a}.pkl','rb')) if 'err' not in r),[])
if __name__=='__main__':
    L=pd.DataFrame(sum(Parallel(4)(delayed(part)(a) for a in range(4)),[]),columns=COL).sort_values(['i','pos']);L.to_parquet('work/L.parquet');print(L.shape,L[['p','w','b','bend']].describe().round(4).to_string())
