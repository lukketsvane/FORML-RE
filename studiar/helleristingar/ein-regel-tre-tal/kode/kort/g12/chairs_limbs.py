"""After the ninth round: does the number of limbs change with the years? The first set (Nasjonalmuseet, V&A) beside the new one (six museums). Seen afterwards."""
import re,sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
t=open('FORML-RE/traktat/ressurssider/stolen-i-profil.html',encoding='utf8').read();rec={}
for m in re.finditer(r'\[(-?\d{3,4}|null),"(M[^"]*)","(https?://[^"]*)","((?:[^"\\]|\\.)*)",([^\]]*)\]',t):
    y,p,u,n,_=m.groups();i=re.search(r'(NMK\.[\d.]+\w*|O\d+|OK-[\w.-]+)',u);rec[i.group(1) if i else u]=(None if y=='null' else int(y),n)
C=pd.read_parquet('work/o_chairs_open.parquet');C['year']=[rec.get(str(i),(None,))[0] for i in C.id];C['k']=C.k_t33;print(C.columns.tolist()[:40]);C['museum']=np.where(C.id.astype(str).str.startswith('O'),'vam','nmk');C=C[C.year.notna()]
N=pd.read_pickle('work/chairs9.pkl');N['year']=N.y0
def tell(n,q): v=[(q.k==i).mean()*100 for i in (2,3,4,5)]+[(q.k>=6).mean()*100];print(f'{n:28s} {len(q):5d}  two to five and six or more, of 100: '+' '.join(f'{x:4.0f}' for x in v)+f'   mean {q.k.mean():.2f}')
for n,q in (('first set',C),('new set',N)):
    for a,b in ((1400,1925),(1925,2030)): tell(f'{n} {a}-{b}',q[(q.year>=a)&(q.year<b)])
    for m in sorted(q.museum.unique()):
        for a,b in ((1400,1925),(1925,2030)): z=q[(q.museum==m)&(q.year>=a)&(q.year<b)];len(z)>14 and tell(f'   {m} {a}-{b}',z)
    for a,b in ((1400,1700),(1700,1750),(1750,1800),(1800,1850),(1850,1900),(1900,1925),(1925,1950),(1950,1975),(1975,2030)): z=q[(q.year>=a)&(q.year<b)];len(z)>9 and tell(f'      {a}-{b}',z)
