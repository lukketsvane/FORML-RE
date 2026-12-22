"""Do rows go with the thing drawn or with the place? Share of rows in motif x continent cells."""
import sys,json;sys.path.insert(0,'work')
from motifs import *
E2=E[E.mclass.isin(['anthropomorph','caprid','quadruped_other','bronze_age_ship','geometric','sun_wheel','hunter_warrior','rider','weapon','unclassified_motif','scene_composite','deer','elk_moose','stupa'])]
R=[]
for (m,c),e in E2.groupby(['mclass','continent']):
    if len(e)>=100: w=fw(tab(e));lo,hi=ci(e,60);R.append((m,c,len(e),w,lo,hi))
T=pd.DataFrame(R,columns=['motif','continent','n','w','lo','hi']);print(T.pivot(index='motif',columns='continent',values='w').round(2).to_string());print(T.round(2).to_string(index=False));T.to_json('work/cells.json',orient='records',indent=1)
# likelihood: one w per motif, one per continent, one per cell
def ll(keys): return sum(loglik(tab(e),mix(fw(tab(e)))) for _,e in E.groupby(keys))
O=tab(E);base=loglik(O,LAW);print('gain over the count, natural units: one w',round(loglik(O,mix(fw(O)))-base,1),'by continent',round(ll('continent')-base,1),'by motif',round(ll('mclass')-base,1),'by family',round(ll('family')-base,1),'by country',round(ll('country')-base,1),'number of countries',E.country.nunique(),'motifs',E.mclass.nunique())
