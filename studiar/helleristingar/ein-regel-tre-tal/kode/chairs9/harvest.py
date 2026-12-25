"""Chairs from six other museums: what is said about each (title, years, address of its picture), one JSON line per chair. Nothing is measured here. usage: harvest.py aic|mia|cma|moma|met|rijks"""
import sys,os,json,re,csv,io,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
OUT='ext/museum/';UA={'User-Agent':'Mozilla/5.0 (research script)'}
def get(u,raw=False,tries=3,accept=None):
    for t in range(tries):
        try:
            h=dict(UA);h.update({'Accept':accept} if accept else {});b=urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=60).read();return b if raw else json.loads(b)
        except Exception as e: err=e;time.sleep(1.5*(t+1))
    return None
def aic():
    o=[];page=1
    while True:
        d=get('https://api.artic.edu/api/v1/artworks/search?limit=100&page=%d&query%%5Bterm%%5D%%5Bartwork_type_id%%5D=6&fields=id,title,date_start,date_end,image_id,artwork_type_title,classification_title,classification_titles'%page)
        for x in d['data']: o.append(dict(museum='aic',id=str(x['id']),title=x['title'],kind=' | '.join([x.get('classification_title') or '',*(x.get('classification_titles') or [])]),y0=x['date_start'],y1=x['date_end'],img=x['image_id'] and f"https://www.artic.edu/iiif/2/{x['image_id']}/full/843,/0/default.jpg"))
        if page>=d['pagination']['total_pages']: return o
        page+=1
def years(s):
    s=str(s or '');y=[int(v) for v in re.findall(r'(?<!\d)(1[4-9]\d\d|20[0-2]\d)(?!\d)',s)]
    if y: return min(y),max(y)
    c=re.findall(r'(\d\d)(?:st|nd|rd|th) century',s)
    return (100*(int(c[0])-1),100*int(c[-1])-1) if c else (None,None)
def mia():
    o=[]
    for f in range(0,600,100):
        d=get('https://search.artsmia.org/'+urllib.parse.quote('chair classification:Furniture')+f'?size=100&from={f}')
        for h in d['hits']['hits']: x=h['_source'];a,b=years(x.get('dated'));o.append(dict(museum='mia',id=str(x['id']),title=x.get('title'),kind=x.get('object_name') or '',y0=a,y1=b,img=f"https://1.api.artsmia.org/800/{x['id']}.jpg" if x.get('image')=='valid' else None))
        if len(d['hits']['hits'])<100: return o
    return o
def cma():
    d=get('https://openaccess-api.clevelandart.org/api/artworks/?q=chair&type=Furniture%20and%20woodwork&limit=1000');return [dict(museum='cma',id=str(x['id']),title=x['title'],kind=x.get('technique') or '',y0=x['creation_date_earliest'],y1=x['creation_date_latest'],img=((x.get('images') or {}).get('web') or {}).get('url')) for x in d['data']]
def moma():
    b=get('https://media.githubusercontent.com/media/MuseumofModernArt/collection/main/Artworks.csv',raw=True);o=[]
    for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))):
        if x.get('Classification')=='Design' and re.search('chair|stool',x['Title'],re.I): a,c=years(x['Date']);o.append(dict(museum='moma',id=x['ObjectID'],title=x['Title'],kind=x['Medium'],who=x['Artist'],y0=a,y1=c,img=x.get('ImageURL') or x.get('ThumbnailURL') or None))
    return o
def met():
    ids=[]
    for dep in (1,12,21):
        off=0
        while True:
            d=get(f'https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&q=chair&departmentId={dep}&offset={off}&limit=100')
            if not d or not d.get('objectIDs'): break
            ids+=d['objectIDs'];off+=100
            if off>=d.get('total',0) or off>3000: break
    ids=sorted(set(ids));print('met ids',len(ids),flush=True)
    def one(i):
        x=get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}')
        return x and dict(museum='met',id=str(i),title=x.get('title'),kind=x.get('objectName') or '',y0=x.get('objectBeginDate'),y1=x.get('objectEndDate'),img=x.get('primaryImageSmall') or None)
    with ThreadPoolExecutor(8) as p: return [r for r in p.map(one,ids) if r]
def rijks():
    ids=[];u='https://data.rijksmuseum.nl/search/collection?type=chair'
    while u: d=get(u);ids+=[x['id'] for x in d['orderedItems']];u=(d.get('next') or {}).get('id')
    print('rijks ids',len(ids),flush=True);A='application/ld+json'
    def walk(x,key,o):
        if isinstance(x,dict):
            for k,v in x.items():
                if k==key: o.append(v)
                walk(v,key,o)
        elif isinstance(x,list): [walk(v,key,o) for v in x]
        return o
    def one(i):
        x=get(i,accept=A)
        if not x: return None
        t=(x.get('produced_by') or {});b=walk(t,'begin_of_the_begin',[]);e=walk(t,'end_of_the_end',[]);y=lambda v:int(str(v)[:4]) if v and str(v)[:4].isdigit() else None
        n=[v.get('content') for v in x.get('identified_by',[]) if v.get('type')=='Name'];img=None
        for s in (x.get('shows') or [])[:1]:
            v=get(s['id'],accept=A);w=v and (v.get('digitally_shown_by') or [])
            if w: z=get(w[0]['id'],accept=A);a=z and walk(z,'access_point',[]);img=a and a[0][0]['id'].replace('/full/max/','/full/900,/')
        return dict(museum='rijks',id=i.split('/')[-1],title=' / '.join([str(v) for v in n if v])[:160],kind='',y0=y(b[0]) if b else None,y1=y(e[0]) if e else None,img=img)
    with ThreadPoolExecutor(8) as p: return [r for r in p.map(one,ids) if r]
if __name__=='__main__':
    m=sys.argv[1];r=globals()[m]();open(OUT+f'{m}.jsonl','w').write('\n'.join(json.dumps(x,ensure_ascii=False) for x in r));print(m,len(r),'with picture',sum(bool(x['img']) for x in r),'with year',sum(x['y0'] is not None for x in r),r[:1])
