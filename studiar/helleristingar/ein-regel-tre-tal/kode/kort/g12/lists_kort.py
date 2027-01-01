"""Two lists of the short paper, written to lists/: every single chair of both sets as the program read it (stolar.csv), and what three readers saw in the 73 figures that the first check of names had left out (lesingar-73.csv)."""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['g12','work','v11']
import warnings;warnings.filterwarnings('ignore')
import os,re,pandas as pd
SIDE='FORML-RE/traktat/ressurssider/stolen-i-profil.html';rec={}
for m in re.finditer(r'\[(-?\d{3,4}|null),"(M[^"]*)","(https?://[^"]*)","((?:[^"\\]|\\.)*)",([^\]]*)\]',open(SIDE,encoding='utf8').read()):
    y,p,u,n,_=m.groups();i=re.search(r'(NMK\.[\d.]+\w*|O\d+|OK-[\w.-]+)',u);rec[i.group(1) if i else u]=(None if y=='null' else int(y),n)
C=pd.read_parquet('work/o_chairs_open.parquet');C['set']='first';C['museum']=['vam' if str(i).startswith('O') and not str(i).startswith('OK') else 'nasjonalmuseet' for i in C.id];C['year']=[rec.get(str(i),(None,''))[0] for i in C.id];C['title']=[rec.get(str(i),(None,''))[1] for i in C.id];C['limbs']=C.k_t33;C['form']=C.cub_t33;C['clear']=C['c1.0']==C.cub_t33
N=pd.read_pickle('work/chairs9.pkl');N['set']='second';N['year']=N.y0;N['limbs']=N.k.astype(int);N['form']=N['cub'];N['clear']=N.c1==N['cub']
c=['set','museum','id','title','year','limbs','form','clear'];L=pd.concat([C[c],N[c]]);L['title']=L.title.str.replace('\\"','"',regex=False);L['year']=L.year.astype('Int64');os.makedirs('lists',exist_ok=True);L.to_csv('lists/stolar.csv',index=False)
q=pd.read_csv('g12/names73/read.csv');q=q[q.new].drop(columns=['new','Unnamed: 0']).sort_values('id');q['stands']=q.seen=='P';q.to_csv('lists/lesingar-73.csv',index=False)
print(L.groupby(['set','museum']).size().to_dict(),'with a year',L[L.year.notna()&(L.limbs>=2)].groupby('set').size().to_dict(),'| names',len(q),int(q.stands.sum()),'stand')
