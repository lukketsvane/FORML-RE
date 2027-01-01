"""Which of the museums' things are single chairs with a year and a picture. Goes by words and years only."""
import json,re,glob;S='ext/museum/'
YES=re.compile(r'chair|stoel|fauteuil|armstoel',re.I)
NO=re.compile(r'\bchairs\b|stoelen|fauteuils|\bpair\b|\bset\b|\bstel\b|miniatur|doll|poppen|\btoy|speelgoed|\bmodel\b|maquette|drawing|design for|sketch|ontwerp|tekening|\bprint|fragment|panel|paneel|cover|bekleding|cushion|kussen|chair back|chair seat|rugleuning|zitting|\bleg\b|\bpoot\b|sedan|draagstoel|\bstool\b|kruk|voetenbank|footstool|table|tafel|desk|bank\b|settee|sofa|catalog|poster|photograph|foto|textile|\bcase\b|hanger|component|\bpart\b|prototype for|wheelchair|rolstoel|chairman|child.s chair and|and ottoman|onderstel|frame\b|kakstoel|kinderstoel|high chair|highchair|car\b|kerkstoel|koorbank|chaise|longue',re.I)
ONE=re.compile(r'\((?:one|part|two) of[^)]*\)|\(model[^)]*\)|\(no\.[^)]*\)|, model \S+|one of an? (?:pair|set)(?: of \w+)?|part of a set|een van een (?:paar|stel)[^/]*',re.I)   # one chair out of a set is one chair
def choose():
    o=[];n={}
    for m in ('aic','mia','cma','moma','met','rijks'):
        r=[json.loads(l) for l in open(S+m+'.jsonl') if l.strip()]
        if m=='rijks':
            for x in r: x['whole'],x['title']=x['title'],re.split(r',| / | met | van | vervaardigd|\.',x['title'])[0]      # Dutch titles go on to describe the seat and the cushion
        a=[x for x in r if YES.search(x['kind'] if m=='met' else f"{x['title']} {x['kind']}")];b=[x for x in a if not NO.search(ONE.sub(' ',f"{x['title']} {x['kind'] if m in ('met','mia') else ''}"))];c=[x for x in b if x['img'] and x['y0'] and x['y1']];d=[x for x in c if x['y1']<1925 or x['y0']>=1925];n[m]=(len(r),len(a),len(b),len(c),len(d),sum(x['y1']<1925 for x in d));o+=d
    return o,n
if __name__=='__main__':
    o,n=choose();print('museum: things, called chair, single, with picture and year, on one side of 1925, before it');[print(k,v) for k,v in n.items()];print(len(o))
    import random;random.seed(1);[print(x['museum'],x['y0'],x['y1'],x['title'][:70],'|',x['kind'][:40]) for x in random.sample(o,26)]
    r=[json.loads(l) for m in ('aic','mia','cma','moma','met','rijks') for l in open(S+m+'.jsonl') if l.strip()];z=[x for x in r if YES.search(f"{x['title']} {x['kind']}") and NO.search(ONE.sub(' ',x['title'] or ''))];print('left out:');[print('  ',x['museum'],x['title'][:80]) for x in random.sample(z,24)]
