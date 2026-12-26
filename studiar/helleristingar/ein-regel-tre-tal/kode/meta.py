import json,gzip,pandas as pd
V='/home/user/petroglyf.iverfinne.no/website/public/vector-data/'
m=json.load(gzip.open(V+'metadata.json.gz')); idx=json.load(open(V+'index.json'))
rec={r[0]:r for r in idx['records']}
rows=[]
for k,it in m['items'].items():
    r=rec[k]
    rows.append((k,m['countries'][it[0]],m['regions'][it[1]],m['sites'][it[2]],m['families'][it[3]],m['classes'][it[4]],m['periods'][it[5]],m['techniques'][it[6]],it[7],it[8],it[9],it[10],it[11],r[1],r[2],r[3]))
df=pd.DataFrame(rows,columns='id country region site family mclass period technique d0 d1 lat lon locator title group chunk'.split())
df.to_parquet('work/meta.parquet')
