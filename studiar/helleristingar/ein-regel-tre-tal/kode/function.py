"""Function, weighed: what buildings with a known use have in common, seen from above. Reads city/read/*.pkl."""
import sys,json,glob,os,pickle;sys.path.insert(0,'work')
from triangle import *
USE={'school':'school','kindergarten':'kindergarten','university':'university','college':'university','hospital':'hospital','clinic':'hospital','church':'church','cathedral':'church','chapel':'church','mosque':'mosque','temple':'temple','synagogue':'synagogue','hotel':'hotel','office':'office','industrial':'factory','factory':'factory','manufacture':'factory','warehouse':'warehouse','storage_tank':None,'retail':'shop','supermarket':'shop','train_station':'station','apartments':'flats','dormitory':'dormitory','house':'house','detached':'house','bungalow':'house','villa':'house','semidetached_house':'pair of houses','terrace':'terrace','prison':'prison','castle':'castle','palace':'castle','greenhouse':'greenhouse','barn':'barn','farm_auxiliary':'barn','farm':'house','barracks':'barracks','monastery':'monastery','convent':'monastery','museum':'museum','library':'library','townhall':'town hall','government':'town hall'}
AM={'school':'school','kindergarten':'kindergarten','university':'university','college':'university','hospital':'hospital','clinic':'hospital','prison':'prison','townhall':'town hall','library':'library','monastery':'monastery','courthouse':'town hall'}
def use(t):
    b=t.get('building');a=t.get('amenity');h=t.get('historic')
    if t.get('tourism')=='museum': return 'museum'
    if a in AM: return AM[a]
    if a=='place_of_worship': return dict(christian='church',muslim='mosque',jewish='synagogue',buddhist='temple',hindu='temple',shinto='temple',taoist='temple').get(t.get('religion'),'church' if b in ('church','cathedral','chapel') else None)
    if t.get('tourism') in ('hotel','hostel','motel'): return 'hotel'
    if h in ('castle','palace'): return 'castle'
    if t.get('railway')=='station': return 'station'
    if t.get('healthcare')=='hospital': return 'hospital'
    return USE.get(b)
def table(files):
    R=[]
    for f in files:
        d=pickle.load(open(f,'rb'))
        for r in d['read']:
            if 'part' in r['tags'].get('building:part',''): continue
            R.append((d['city'],r['id'],use(r['tags']),r['tags'].get('building'),r['k'],r['cub'],r['c10'],r['c15'],r['area'],r['largest'],r['holes'],r['at'][0],r['at'][1],r['tags'].get('name'),r['tags'].get('start_date')))
    T=pd.DataFrame(R,columns=['city','id','use','building','k_t33','cub_t33','c1.0','c1.5','area','largest','holes','lon','lat','name','start']);T=T.drop_duplicates('id').reset_index(drop=True);T['clear']=T['c1.0']==T.cub_t33;return T
if __name__=='__main__':
    T=table(sorted(glob.glob('city/read/*.pkl')));T.to_parquet('city/open.parquet');q=T[T.k_t33.between(6,12)&(T.largest>.8)];c=q[q.clear];print(len(T),'with four or more;',len(q),'with six to twelve;',len(c),'clear, in',c.city.nunique(),'cities')
    n=c.use.fillna('none').value_counts();print(n.to_string())
