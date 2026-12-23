import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/size')
from sizes import *
from tone import *
also_atlas();A=pd.read_parquet('deep/size/match_far1.parquet');A=A[~A.s.isin(AVOID)&~A.l.isin(AVOID)].reset_index(drop=True);B=pd.read_parquet('deep/size/cand1.parquet')
PR=eval(open("deep/size/pairs.txt").read());LM=limbs()
def one(ax,fid,x,y,S,which=0,light='#b4b4b4'):
    """the figure in grey with one limb black: the one whose breadth lies nearest the middle of them all; which: the next nearest"""
    P=outline(fid);X=np.vstack(P);lo,hi=X.min(0),X.max(0);c,w=(lo+hi)/2,(hi-lo).max();F=Fig(photo(fid));l=LM[LM.id==fid];b=l.b.values;o=np.argsort(np.abs(np.log(b/np.median(b)))+.0*l.p.values);r=l.iloc[o[which%len(o)]];tip=np.array([r.x-256/496,-(r.y-256/496)]);I=[F.edge((tip-c)/w)]
    F.draw(ax,x,y,S,I,own=[(p-c)/w for p in P],light=light);return (hi-lo)/w*S,np.median(b)
if __name__=='__main__':
    print(LM.head(3).to_string());fig=page(270,8*36);ax=canvas(fig)
    for n,(t,i) in enumerate(PR[:48]):
        r=(A if t=='a' else B).loc[i];x,y=2+45*(n%6),8*36-36*(n//6)-18;q=[np.ptp(np.vstack(outline(z)),0) for z in (r.l,r.s)]
        try:
            _,b=one(ax,r.l,x+12,y,22);_,a=one(ax,r.s,x+34,y,22*q[1].max()/q[0].max()/r.R if t=='b' else 22/r.R);ax.text(x,y-15,f'{t}{i} {r.kind} k {r.kl}/{r.ks} R {r.R:.1f} line {a/r.R/b:.2f}',fontsize=5)
        except Exception as e: print(t,i,repr(e)[:90])
    fig.savefig('tmp/look/held_tool.png',dpi=110)
