"""Printed letters and digits that came along as figures: every figure laid on the letters of fourteen fonts, both brought to one box; close matches with like proportions are listed."""
import sys;sys.path.insert(0,'work')
from deep import *
import cv2,glob
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
Z=48
def bits(f):
    try: P=outline(f)
    except Exception: return None
    X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=hi-lo
    if min(s)<=0: return None
    im=np.zeros((Z,Z),np.uint8);cv2.fillPoly(im,[np.round((p-lo)/s*(Z*16-16)).astype(np.int32) for p in P],1,shift=4);return np.packbits(im[::-1]),s[0]/s[1]
def glyphs():
    G=[];C='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    for ff in sorted(glob.glob('/usr/share/fonts/truetype/liberation/Liberation[!M]*.ttf')+glob.glob('/usr/share/fonts/truetype/dejavu/DejaVuS*.ttf')):
        if 'Mono' in ff: continue
        F=ImageFont.truetype(ff,300)
        for c in C:
            im=Image.new('L',(700,700));ImageDraw.Draw(im).text((150,150),c,fill=255,font=F);a=np.array(im)>127;y,x=np.where(a);a=a[y.min():y.max()+1,x.min():x.max()+1];b=np.array(Image.fromarray(a.astype(np.uint8)*255).resize((Z,Z),Image.BOX))>127;G.append((c,ff.split('/')[-1][:-4],b.ravel(),a.shape[1]/a.shape[0]))
    return G
if __name__=='__main__':
    d=everything();ids=d[d.k<=8].id.tolist();also_atlas()
    with Pool(3) as p: B=p.map(bits,ids,chunksize=400)
    k=[i for i,b in enumerate(B) if b is not None];ids=[ids[i] for i in k];A=np.array([np.unpackbits(B[i][0]) for i in k],dtype=np.float32);asp=np.array([B[i][1] for i in k]);G=glyphs();M=np.array([g[2] for g in G],dtype=np.float32);ga=np.array([g[3] for g in G]);sa=A.sum(1);sm=M.sum(1);best=np.zeros(len(ids));who=np.zeros(len(ids),int)
    for a in range(0,len(ids),4000):
        I=A[a:a+4000]@M.T;U=sa[a:a+4000,None]+sm[None]-I;J=I/U;J[np.abs(np.log(asp[a:a+4000,None]/ga[None]))>.16]=0;who[a:a+4000]=J.argmax(1);best[a:a+4000]=J.max(1)
    q=pd.DataFrame({'id':ids,'iou':best,'char':[G[j][0] for j in who],'font':[G[j][1] for j in who]}).merge(d[['id','k','catalogue','mclass','source','ok','clear','half2','country']],on='id');q.to_parquet('deep/print/best.parquet');print(len(q),[(t,int((q.iou>t).sum())) for t in (.7,.75,.8,.85,.9,.93)])
