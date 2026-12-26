import pymupdf as fitz,numpy as np,json
p=fitz.open('/home/user/FORML-RE/studiar/helleristingar/a-snakke-om-form/kjelde/figurar/f15.pdf')[0];g=p.get_drawings()
def polys(d):
    P=[];cur=[]
    for it in d['items']:
        if it[0]=='re':
            r=it[1];P.append(np.array([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]));continue
        if it[0]=='qu':
            q=it[1];P.append(np.array([(q.ul.x,q.ul.y),(q.ur.x,q.ur.y),(q.lr.x,q.lr.y),(q.ll.x,q.ll.y),(q.ul.x,q.ul.y)]));continue
        a,b=it[1],it[2]
        if not cur or abs(cur[-1][0]-a.x)+abs(cur[-1][1]-a.y)>1e-3:
            if cur: P.append(np.array(cur))
            cur=[(a.x,a.y)]
        cur.append((b.x,b.y))
    P.append(np.array(cur)) if cur else None;return P
old=[d for d in g if d['type']=='f' and d['fill'][0]<.9];new=[d for d in g if d['type']=='s' and abs(d['width']-.4945)<.01];bar=[d for d in g if d['type']=='s' and abs(d['width']-.6923)<.01]
cap=[l for b in p.get_text('blocks') for l in b[4].strip().split('\n')]
out=[]
for o,n,b,c in zip(old,new,bar,cap):
    out.append(dict(label=c,cm=20/(b['rect'].x1-b['rect'].x0),old=[q.tolist() for q in polys(o)],new=[q.tolist() for q in polys(n)]))
json.dump(out,open('work/rework.json','w'));print(len(out),[(r['label'],round(r['cm'],2),len(r['old']),len(r['new'])) for r in out])
