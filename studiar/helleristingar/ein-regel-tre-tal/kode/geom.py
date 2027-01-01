import re,numpy as np,cv2
TOK=re.compile(r'([MLHVCZvhmlcz])|(-?\d*\.?\d+(?:[eE][-+]?\d+)?)')
def polys(d):
    """Flatten an SVG path (M L H V C Z, few relative h v) into closed polygons."""
    out=[];cur=[];x=y=0.0;cmd=None;buf=[]
    def flush():
        nonlocal cur
        if len(cur)>2: out.append(np.array(cur,dtype=np.float64))
        cur=[]
    for m in TOK.finditer(d):
        c=m.group(1)
        if c:
            if c in 'Zz':
                if cur: x,y=cur[0]
                flush()
            elif c in 'Mm': flush()
            cmd=c;buf=[];continue
        buf.append(float(m.group(2)))
        if cmd in 'ML' and len(buf)==2: x,y=buf;cur.append((x,y));buf=[]
        elif cmd in 'ml' and len(buf)==2: x+=buf[0];y+=buf[1];cur.append((x,y));buf=[]
        elif cmd=='H': x=buf[0];cur.append((x,y));buf=[]
        elif cmd=='V': y=buf[0];cur.append((x,y));buf=[]
        elif cmd=='h': x+=buf[0];cur.append((x,y));buf=[]
        elif cmd=='v': y+=buf[0];cur.append((x,y));buf=[]
        elif cmd=='C' and len(buf)==6:
            p0=np.array((x,y));p=np.array(buf).reshape(3,2);t=np.linspace(0,1,9)[1:,None]
            b=(1-t)**3*p0+3*(1-t)**2*t*p[0]+3*(1-t)*t*t*p[1]+t**3*p[2]
            cur+= [tuple(q) for q in b];x,y=p[2];buf=[]
    flush();return out
def raster(P,size=256,pad=8,mode='max'):
    """Even-odd raster; longest side scaled to size-2*pad."""
    lo=np.min([p.min(0) for p in P],0);hi=np.max([p.max(0) for p in P],0);w=hi-lo
    if w.max()<=0: return None
    s=(size-2*pad)/w.max();o=(size-w*s)/2
    q=[np.round(((p-lo)*s+o)*16).astype(np.int32) for p in P]
    im=np.zeros((size,size),np.uint8);cv2.fillPoly(im,q,1,shift=4);return im
