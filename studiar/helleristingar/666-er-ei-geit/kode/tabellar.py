"""the tables that tal.py checks the booklet against, made anew from the counts.   python tabellar.py OUT
   lesingar.csv holds the answers of the two readers and is not made here. The pairs in to-gonger.csv were found by eye; only their drawings are made anew.
   In geiter.csv the bends are counted anew; whether a line that bends three times or more is a horn was decided by eye"""
import sys,os;OUT=sys.argv[1];sys.argv=['x'];S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from two3 import *
from shown2 import P
os.makedirs(OUT,exist_ok=True);full=pd.read_parquet(S+'work/D.parquet',columns=['id','country','site','technique']);ID=full.id;zipped=dict(index=False,compression=dict(method='gzip',mtime=0))
nm={k:name_of(k) for k in set(W.values())};pd.DataFrame([(ID[i],full.country[i],nm[k] if nm[k] is not None else '',k,round(share(i)*28)) for i,k in sorted(W.items())],columns=['id','land','nummer','teikning','av28']).to_csv(OUT+'/figurar.csv.gz',**zipped)
pd.DataFrame([(n,' '.join(map(str,sorted(v))),ID[i],full.site[i],full.country[i],full.technique[i],T3[n][i]) for (n,i),v in sorted(P.items())],columns=['nummer','sider','id','stad','land','teknikk','teljingar']).to_csv(OUT+'/trykte.csv',index=False)
d=pd.concat([pd.read_pickle(S+f'tal/length_{p}.pkl') for p in range(4)]).sort_values('row',kind='stable');pd.DataFrame(dict(id=ID[d.row].values,slag=d.kind.map({'limb':'lem','lone':'strek'}),lengd=(d.len/d.w).round(2),knekkar=d.b)).to_csv(OUT+'/lengder.csv.gz',**zipped)
t=pd.read_csv(S+'resultat/to-gonger.csv',keep_default_na=False);row={k:i for i,k in enumerate(ID)}
def drawing(k): A=read(mask(row[k]),X=60.).get('A');return free(A) if A and len(A)<61 else ''
h=dict(pd.read_csv(S+'resultat/geiter.csv',keep_default_na=False)[['id','horn']].values);g={};c=collections.Counter()
for p in range(4): g.update(pickle.load(open(S+f'tal/goats_{p}.pkl','rb')));r=pickle.load(open(S+f'tal/ringar_{p}.pkl','rb'));c+=r[0]
pd.DataFrame([(ID[i],full.site[i],full.country[i],*(v+[0,0])[:2],h.get(ID[i],'?')) for i,v in sorted(g.items())],columns=['id','stad','land','knekkar','nest','horn']).to_csv(OUT+'/geiter.csv',index=False)
pd.DataFrame([('talde',sum(c.values())),('har eit tal',c['ok']),('lukkar ein ring',c['ring']),('fleire stykke',c['pieces']),('tekne ut for hand',r[1])],columns=['kva','sporingar']).to_csv(OUT+'/samla.csv',index=False)
pd.DataFrame([(a,b,drawing(a),drawing(b)) for a,b in zip(t.id_a,t.id_b)],columns=['id_a','id_b','teikning_a','teikning_b']).to_csv(OUT+'/to-gonger.csv',index=False)
