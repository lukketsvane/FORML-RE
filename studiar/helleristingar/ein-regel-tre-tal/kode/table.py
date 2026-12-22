import pickle,pandas as pd,numpy as np,json
R=sum([pickle.load(open(f'work/f/{a}.pkl','rb')) for a in range(4)],[]);R.sort(key=lambda r:r['i'])
ids=json.load(open('work/ids.json'));m=pd.read_parquet('work/meta.parquet').set_index('id').loc[ids].reset_index()
T=(4.,6.,8.,12.,16.);d=dict(i=[r['i'] for r in R],k=[r['k'] for r in R],depth=[r['depth'] for r in R],code=[r['code'] for r in R],share=[r['share'] for r in R],parts=[r['parts'] for r in R],holes=[r['holes'] for r in R],area=[r['area'] for r in R],farea=[r['farea'] for r in R],hull=[r['hull'] for r in R],per=[r['per'] for r in R],flat=[r['flat'] for r in R],mar0=[r['mar'][0] for r in R],mar1=[r['mar'][1] for r in R],axis=[r.get('axis',0) for r in R],maxr=[r.get('maxr',0) for r in R])
for t in T:
    t0=int(t);d[f'k{t0}']=[r['multi'][t][0] for r in R];d[f'c{t0}']=[r['multi'][t][1] for r in R];d[f'd{t0}']=[r['multi'][t][2] for r in R]
f=pd.DataFrame(d);D=pd.concat([m.reset_index(drop=True),f],axis=1)
a=pd.read_parquet('work/arch.parquet');D=D.merge(a,on='id',how='left');assert len(D)==len(ids) and (D.id==pd.Series(ids)).all()
D.to_parquet('work/T.parquet');print(D.shape);print(D.k.describe().round(1).to_dict())
