"""goats with long wavy horns: the horns as pieces of the tracing's own outline (nearest middle line), kept in a cache"""
from svg import *
from hornbend import limbs,bends
def horned(i,pick=(0,1),H=2200,sig=1.3):
    """(outline, [horn outlines], [bends of each]) in the frame of rec(i,2400,sig); pick: which of the free lines, longest first, are horns"""
    f=S+f'heft/cache/horned3_{i}_{"".join(map(str,pick))}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    g,P,D,k,oo,L,G=limbs(i,H,sig);hs=[L[p][1] for p in pick];inh={v for w in hs for v in w[:-1]};shp=D.shape;L0=np.full(shp,255,np.uint8);L1=[np.full(shp,255,np.uint8) for _ in hs]
    for a,b in G.edges():
        if a in inh or b in inh: continue
        cv2.line(L0,tuple(map(int,P[a])),tuple(map(int,P[b])),0,1)
    for m,w in zip(L1,hs):
        cut=max(1,int(1.0*D[int(P[w[-1]][1]),int(P[w[-1]][0])]))                   # the horn ends where the body's edge is, about the body's half width before the joint
        for a,b in zip(w[:-cut],w[1:-cut]): cv2.line(m,tuple(map(int,P[a])),tuple(map(int,P[b])),0,1)
        for a,b in zip(w[-cut:],w[-cut+1:]): cv2.line(L0,tuple(map(int,P[a])),tuple(map(int,P[b])),0,1)
    lab=np.argmin([cv2.distanceTransform(m,cv2.DIST_L2,5) for m in (L0,*L1)],0);out=[]
    for n in range(1,len(hs)+1):
        m=((lab==n)&(D>0)).astype(np.uint8);C,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(C,key=cv2.contourArea)[:,0].astype(float);w_=np.exp(-.5*(np.arange(-12,13)/4.)**2);w_/=w_.sum();c=np.c_[[np.convolve(np.r_[c[-12:,j],c[:,j],c[:12,j]],w_,'valid') for j in (0,1)]].T
        out.append(Polygon(c/k+oo).buffer(0))
    B=[]
    for w in hs:
        q=P[w];hw=np.median([D[int(y),int(x)] for x,y in q]);B.append(len(bends(q,hw)[1]))
    r=(g,out,B);pickle.dump(r,open(f,'wb'));return r
def goat(i,x,y,w,h,pick=(0,1),flip=False,color='#000',horn=RD,at=None):
    """the goat placed inside the box (mm), horns red; returns svg and bends"""
    g,H,B=horned(i,pick);b=g.bounds;s=min(w/(b[2]-b[0]),h/(b[3]-b[1]));cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;X=x+w/2 if at is None else at[0];Y=y+h-(b[3]-cy)*s if at is None else at[1]
    T=lambda p:af.affine_transform(p,[-s if flip else s,0,0,s,X-(-s if flip else s)*cx,Y-s*cy])
    return f'<path d="{d_of(T(g))}" fill="{color}"/>'+''.join(f'<path d="{d_of(T(q))}" fill="{horn}"/>' for q in H),B
if __name__=='__main__':
    Q=[50979,50980,59627,60021,59685,47551,47550,46972,38324,34745,59690,38342,38340,46967,49996,45134,36686,50886];o=''
    for n,i in enumerate(Q):
        x,y=6+n%6*34,8+n//6*94;s,B=goat(i,x,y,31,84);o+=s+txt(x+15,y+89,f'{i}: {B[0]} + {B[1]}',3,'Inter',600,'middle')
    html([(0,o,'')],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/hd','1.3','0'])
