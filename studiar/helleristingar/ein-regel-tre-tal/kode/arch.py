import json,pandas as pd
f=json.load(open('/home/user/petroglyf.iverfinne.no/website/atlas/figures.json'));d=pd.DataFrame(f['rows'],columns=f['fields'])
for a,b in [('archive','archives'),('media_type','media_types'),('motif_source','motif_sources'),('rights_holder','rights_holders')]: d[a]=[f[b][k] if isinstance(k,int) and 0<=k<len(f[b]) else k for k in d[a]]
d=d[['id','archive','media_type','rights_holder','url_id','geo_precision_m','motif_source','motif_confidence']];d.to_parquet('work/arch.parquet')
m=pd.read_parquet('work/meta.parquet');j=m.merge(d,on='id',how='left');print(len(m),j.media_type.notna().sum())
print(j[j.group=='figures'].media_type.value_counts(dropna=False).to_dict());print(j[j.group!='figures'].media_type.value_counts(dropna=False).to_dict())
p=pd.read_csv('/home/user/FORML-RE/studiar/helleristingar/utforskingar/hender/dobbeltregistreringar.csv');S=set(m.id)
p['ok']=p.figur_a.isin(S)&p.figur_b.isin(S);print(p.groupby('slag').ok.agg(['size','sum']))
print(m[m.group!='figures'].id.head(3).tolist(), m.group.nunique())
