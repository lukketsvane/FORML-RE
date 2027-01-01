"""thin.py in.pdf out.pdf: the same picture with fewer points. A point goes if it lies nearer than .02 pt (.007 mm) to the line between those that stay."""
import sys,re,zlib
import numpy as np
from pypdf import PdfReader,PdfWriter
from pypdf.generic import StreamObject,NameObject,DecodedStreamObject
TOL=.02
def dp(P):
    n=len(P)
    if n<4: return np.arange(n)
    keep=np.zeros(n,bool);keep[[0,n-1]]=True;st=[(0,n-1)]
    # a closed line has its first and last point in one place: cut it at the point furthest off
    if np.hypot(*(P[0]-P[-1]))<1e-6: m=int(np.argmax(np.hypot(*(P-P[0]).T)));keep[m]=True;st=[(0,m),(m,n-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        d=P[b]-P[a];L=np.hypot(*d);q=P[a+1:b]-P[a];e=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/L if L>1e-9 else np.hypot(*q.T)
        if L>1e-9:
            t=(q@d)/L;e=np.where(t<0,np.hypot(*q.T),np.where(t>L,np.hypot(*(P[a+1:b]-P[b]).T),e))
        i=int(np.argmax(e))
        if e[i]>TOL: i+=a+1;keep[i]=True;st+=[(a,i),(i,b)]
    return np.flatnonzero(keep)
def thin(s):
    out=[];run=[]
    def flush():
        if run:
            P=np.array(run);k=dp(P);out.append('%.2f %.2f m'%tuple(P[k[0]]));out.extend('%.2f %.2f l'%tuple(P[i]) for i in k[1:]);run.clear()
    N=r'(-?\d*\.?\d+)';M=re.compile(rf'^{N} {N} ([ml])$')
    for l in s.split('\n'):
        m=M.match(l.strip())
        if m:
            if m[3]=='m': flush()
            if m[3]=='l' and not run: out.append(l);continue
            run.append((float(m[1]),float(m[2])));continue
        flush();out.append(l)
    flush();return '\n'.join(out)
r=PdfReader(sys.argv[1]);w=PdfWriter(clone_from=r);n0=n1=0
for i,o in enumerate(w._objects):
    if isinstance(o,StreamObject) and o.get('/Subtype') in (None,'/Form') and '/Type' not in o or isinstance(o,StreamObject) and o.get('/Type')=='/XObject' and o.get('/Subtype')=='/Form':
        try: d=o.get_data().decode('latin-1')
        except Exception: continue
        if ' m\n' not in d: continue
        t=thin(d);n0+=len(d);n1+=len(t);o._data=zlib.compress(t.encode('latin-1'),9);o[NameObject('/Filter')]=NameObject('/FlateDecode');o.pop('/DecodeParms',None);o.decoded_self=None if hasattr(o,'decoded_self') else None
w.write(sys.argv[2]);print(sys.argv[1].split('/')[-1],n0//1000,'->',n1//1000,'kB of drawing')
