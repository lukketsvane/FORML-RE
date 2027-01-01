"""Does the program read the three shares right? The 24,000 simulated drawings are weighted so that the forms drawn are any mixture of the three rules, and so that thickness and number of limbs are those of each kind of figure. Then they are read, the clear ones are kept, and the shares are fitted again."""
import sys,json,pickle;sys.path.insert(0,'work')
from triangle import *
from matched3 import R as SIM,wt,CUT
Z=SIM[SIM.k_t33.between(6,12)&(SIM['c1.0']==SIM.cub_t33)&SIM.k.between(5,13)].reset_index(drop=True)
FULL={k:np.asarray(law(k,cubic=True),float) for k in range(5,14)}
END13=grow(1e-9,13);IDX={}
TT=tally(SIM.true[SIM.k.between(6,12)],SIM.k[SIM.k.between(6,12)],6,12,True)
def code_index():
    """position of every form code in the vectors, by tallying each code on its own"""
    d={}
    for k in KK:
        for c in set(Z.true[Z.k==k])|set(Z.cub_t33[Z.k_t33==k]): v=tally(pd.Series([c]),pd.Series([k]),6,12,True)[k];d[(k,c)]=int(np.argmax(v)) if v.sum() else -1
    return d
IX=code_index();ti=np.array([IX.get((k,c),-1) for k,c in zip(Z.k,Z.true)]);ok=ti>=0;Z=Z[ok].reset_index(drop=True);ti=ti[ok]
def drawn_weights(s,base):
    """weights that make the true forms, within each true number of limbs, follow the mixture s"""
    w=np.zeros(len(Z))
    for k in KK:
        m=(Z.k==k).to_numpy();have=np.bincount(ti[m],weights=base[m],minlength=B3[k].shape[1]);want=(s@B3[k])*base[m].sum();w[m]=base[m]*np.where(have[ti[m]]>0,want[ti[m]]/np.maximum(have[ti[m]],1e-12),0)
    return w
def read_back(s,base): w=drawn_weights(s,base);return best(tally(Z.cub_t33,Z.k_t33,6,12,True,w))[0]
if __name__=='__main__':
    T=json.load(open('work/triangle.json'));o={}
    for n,q,by in jobs():
        if n not in T or 'maxr' not in q.columns: print(n,'no thickness');continue
        q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].copy();q['b']=pd.cut(q.maxr,CUT,labels=False);base=wt(q,Z);f=np.array(T[n]['share']);d=f.copy()
        for _ in range(40): r=read_back(d,base);d=np.maximum(d+.6*(f-r),0);d/=d.sum()
        r=read_back(d,base);at=read_back(f,base);o[n]=dict(found=f.tolist(),read_if_true=at.tolist(),drawn=d.tolist(),read=r.tolist());p=lambda v:'/'.join('%3.0f'%(100*x) for x in v);print(f'{n:14s} found {p(f)}  read back if that was drawn {p(at)}  drawn to give what is found {p(d)} (reads {p(r)})')
    json.dump(o,open('work/triangle_check.json','w'),indent=1)
