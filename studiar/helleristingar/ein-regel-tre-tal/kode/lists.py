"""The published lists, written to lists/: every figure as read (former.csv.gz), the names read by eye (lesingar.csv), print filed as carvings (prent.csv), pairs of tracings that seem to be one carving
(doble.csv), drawings that stand twice (doble-teikningar.csv), every plan (hus.csv.gz), and what the tests on the rocks and the houses printed (sjuande.txt, attande.txt, begge-halvdelar.txt, hus-prova.txt)."""
import sys,os,re,shutil;sys.path.insert(0,'work')
import pandas as pd
from base import usable
from deep import everything
R='lists/';os.makedirs(R,exist_ok=True);gz=dict(index=False,compression=dict(method='gzip',mtime=0));csv=dict(index=False,lineterminator='\n')
D=pd.read_parquet('work/D.parquet');pd.DataFrame(dict(id=D.id,kept=(usable(D)&~D.dup).astype(int),half=D.half,limbs=D.k_t33,form=D.cub_t33.fillna(''),clear_1_0=(D['c1.0']==D.cub_t33).astype(int),clear_1_5=(D['c1.5']==D.cub_t33).astype(int))).to_csv(R+'former.csv.gz',**gz)
shutil.copy('work/names/final.csv',R+'lesingar.csv')
# to mend the database with
p=pd.read_csv('deep/print/print.csv',keep_default_na=False).rename(columns=dict(char='reads_as',iou='likeness'));p['likeness']=p.likeness.round(3);p[['id','reads_as','likeness','catalogue','source']].sort_values(['source','id']).to_csv(R+'prent.csv',**csv)
E_=everything();u=pd.read_parquet('deep/twins/dup0.parquet');b=pd.read_parquet('deep/twins/D0.parquet').reset_index(drop=True);src=E_.drop_duplicates('id').set_index('id').source
q=pd.DataFrame(dict(id_a=b.id.values[u.a],id_b=b.id.values[u.b],likeness=u.s.round(3),km=u.km.round(1)));q['source_a']=q.id_a.map(src);q['source_b']=q.id_b.map(src);q.sort_values(['id_a','id_b']).to_csv(R+'doble.csv',**csv)
h=E_.id.str.extract(r'^(?:hr|fg)_([0-9a-f]{12})_')[0];n=E_.id.str.contains('_new');a=h[n].value_counts();o=h[~n].value_counts().reindex(a.index).fillna(0).astype(int);d=pd.DataFrame(dict(drawing=a.index,figures_old=o.values,figures_new=a.values));d=d[d.figures_old>0].sort_values('drawing')
k=E_[n].assign(h=h[n]).groupby('h').twice.first();d['kept_here']=['old' if k[x] else 'new' for x in d.drawing];d.join(E_.assign(h=h).dropna(subset=['h']).groupby('h')[['site','country']].first(),on='drawing').to_csv(R+'doble-teikningar.csv',**csv)
# what the tests printed
read=lambda f,drop:[l.rstrip() for l in open(f) if not re.match(drop,l.strip())]
s=[]
for k in 'ships rocks goats people size twins places rings'.split(): s+=[f'== deep/{k}/test.py 1']+read(f'deep/log/{k}-1.txt',r'$|c1|count \d|NOTE')+['']
open(R+'sjuande.txt','w').write('\n'.join(s));s=[]
for h in '01': s+=[f'== deep/reach/test.py {h}']+read(f'deep/log/reach-test{h}.txt',r'$|c1|count \d')+['']
open(R+'attande.txt','w').write('\n'.join(s));s=[]
for k,t in (('ships-both','SHIPS'),('goats-both','GOATS'),('people-both','PEOPLE'),('size-both','THE LINE'),('size-equal_both0','THE LINE, limbs with lines equally broad, half 0'),('size-equal_both1','THE LINE, limbs with lines equally broad, half 1'),('twins-both','TWO LOOKS'),('places-both','PLACES'),('places-platesboth','48 PLACES, the plates'),('rings-both','RINGS AND WHEELS'),('reach-both','HOW FAR A LIKENESS REACHES'),('reach-bothhand','by hand'),('reach-botheye','by eye'),('reach-bothbeside','by eye, near and far on one sheet'),('reach-bothheart','by heart and by itself'),('reach-layers','WHERE A LIKENESS OF FORM COMES FROM'),('reach-doubts','WHAT A DOUBTER ASKED, once both halves were open')): s+=[f'== {t} ({k})']+read(f'deep/log/{k}.txt',r'\(?[\d.]+ s\)?$')+['']
open(R+'begge-halvdelar.txt','w').write('\n'.join(s))
if os.path.exists('city/twins_sealed.parquet'):
    q=pd.concat([pd.read_parquet('city/twins_seen.parquet').assign(seen_before_registration=True),pd.read_parquet('city/twins_sealed.parquet').assign(seen_before_registration=False)],ignore_index=True).rename(columns={'id':'osm','k_t33':'limbs','cub_t33':'form','c1.0':'form_close_joints_open','maxr':'halfbreadth','twin':'drawn_before_in_city'});q['halfbreadth']=q.halfbreadth.round(4)
    q[['city','osm','use','limbs','form','form_close_joints_open','clear','halfbreadth','drawn_before_in_city','seen_before_registration']].sort_values(['seen_before_registration','city','osm']).to_csv(R+'hus.csv.gz',**gz)
    open(R+'hus-prova.txt','w').write('\n'.join(read('work/g/houses_city_unseen.txt.log',r'c1|count \d'))+'\n')
print(*sorted(os.listdir(R)))
