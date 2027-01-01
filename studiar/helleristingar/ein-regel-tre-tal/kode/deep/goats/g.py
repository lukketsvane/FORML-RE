"""shared: the goats and other four-legged figures of the half that may be seen, with region and pairs mended"""
import sys;sys.path.insert(0,'work')
from deep import *
from weight import PAIR as PW,IX
def reg(s):
    s=s.astype(str);return np.select([s=='armenia-syunik',s.str.contains('geghama'),s.str.contains('altai|kalbak|kyzyl'),s.str.contains('manp|hodar|thalpan|indus')],['Syunik','Geghama','Altai','Indus'],'other')
R4=['Syunik','Geghama','Altai','Indus']
def herd(half,classes=('caprid','quadruped_other')):
    d=everything();d=d[d.ok&(d.half2==half)&d.mclass.isin(classes)&~d.id.isin(AVOID)].copy();d['reg']=reg(d.source)
    d['pairs']=[int(PW[k][IX[k][f]]) if 4<k<13 and f in IX[k] else (2 if k==4 else 0) for k,f in zip(d.k,d.form)];d['row']=d.pairs==2;return d
