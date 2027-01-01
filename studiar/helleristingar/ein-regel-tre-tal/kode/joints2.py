"""The second part of joints.py, by how many close joints a figure has. Close joints lie together where a body is thick, so with two or more of them the reading itself strings joints; with none or one it cannot."""
import sys;sys.path.insert(0,'work')
from joints import *
MRG=np.array([ (REV[i][0]-2)-sum(len(v)>1 for v in read(REV[i][1]).values()) for i in range(LL.shape[1])])   # inner joints lost by merging
def sub(j,lo,hi): return j[(MRG[j]>=lo)&(MRG[j]<=hi)]
def show(n,j):
    r=split(j,120);b=r['strung'];nn=0
    print(f"{n:34s} n {r['n']:6d} | strung G {b['G']:7.1f} luck {b['luck']:7.1f} sd {b['sd']:5.1f} p {b['p']:.3f} | {b['bits']*1000:6.1f} thousandths, off {b['off']:.1f} (luck {b['loff']:.1f}) | joints {r['joints']['bits']*1000:6.1f}",flush=True);return r
if __name__=='__main__':
    E,M,C,S,Z=sets();c=E.catalogue;p=E.technique=='painting';T=pd.concat(Z.values())
    from joblib import Parallel,delayed
    J=[(f'{n}, {lab}',sub(q.j.to_numpy(),a,b)) for n,q in dict(rock=E,thrown=T,goats=E[c=='caprid'],four=E[c=='quadruped_other'],ships=E[c=='bronze_age_ship'],people=E[c=='anthropomorph'],painted=E[p],living=M,sketches=S).items() for lab,a,b in (('none close',0,0),('at most one',0,1),('one',1,1),('two or more',2,9))]
    Parallel(3)(delayed(show)(*x) for x in J if len(x[1])>40)
