"""the light outlines of all clear figures, once, so that crowds are drawn quickly. A thin line can break when its points get few, so an outline keeps as many as it needs for nine tenths of its dots to stay where they were"""
import sys,pickle;sys.path[:0]=['work']
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,cv2
from joblib import Parallel,delayed
from fig_people import light,outline
OUT={'manp2-t033-15','us-ca-werlhof65-f26-m09','sa-musgrave-p398-m003','sa-musgrave-p399-m002','sa-musgrave-p400-m002','hr_868c62752cc8_000','hr_48dcc97f560f_004','chuk09-p010-01','sc3-p094-01','alp-a14_segno-p019-m02','alp-sc13_1-p020-m01','alp-sc13_3-p024-m01','alp-a15_grevo-p012-m10','alp-a15_grevo-p026-m24','hr_87d38dcad236_003','pasiega-breuil1913-i244-m04'}      # counted among the clear figures and not drawn: a hooked cross, a panel read as one block, and fourteen scraps of print
MORE={'alp-a15_grevo-p026-m02','alp-a15_grevo-p026-m03','alp-a15_grevo-p026-m06','alp-a15_grevo-p026-m17','alp-a15_grevo-p026-m22','hr_4776c5985747_001','hr_50f73a282aa1_008','hr_8e1eca624a14_001','hr_78d83bbacbc6_005','hr_8f1744b7c55c_004','minateda-breuil1920-p059-m04'}      # eleven more scraps of print, found when the pages were read for the press: five pieces of a printed map, two words by hand, an arrow, a box, ruled lines, a strip. Not drawn where all the clear figures are
def ink(P,lo,w,s=500):
    im=np.zeros((s+8,s+8),np.uint8)
    for p in P: cv2.fillPoly(im,[np.round((p-lo)/w*s*16+64).astype(np.int32)],1,shift=4)
    return im
def faithful(P,Q,most=.1):
    """do as many as nine tenths of the dots of P stay where they were in Q?"""
    Z=np.vstack(P);lo=Z.min(0);w=(Z.max(0)-lo).max();a=ink(P,lo,w);return (a!=ink(Q,lo,w)).sum()<=most*max(a.sum(),1)
def one(f):
    cv2.setNumThreads(1);P=outline(f)
    for tol,least in ((.006,.0004),(.003,.0001),(.0015,.00002),(.0008,0.)):
        q=light(f,tol,least)
        if faithful(P,q): return f,q,tol
    return f,P,0.
if __name__=='__main__':
    Q=pd.read_pickle('v11/Q.pkl');R=Parallel(4,batch_size=50)(delayed(one)(f) for f in Q.id);pickle.dump({f:q for f,q,_ in R},open('v11/light.pkl','wb'));print(len(R),pd.Series([t for *_,t in R]).value_counts().to_dict(),'points',sum(len(p) for _,q,_ in R for p in q))
