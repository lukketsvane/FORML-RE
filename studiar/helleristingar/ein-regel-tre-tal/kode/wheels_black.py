import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/rings');sys.argv=['x']
from fig_both import *
def cross(P,px=700):
    """the ink inside the rim: everything that lies within the hull of the holes"""
    s=px;f=lambda p:np.round((p*[1,-1]+.52)*s*16).astype(np.int32);n=int(1.04*s)+2;acc=np.zeros((n,n),np.int32)
    for p in P: a=np.zeros((n,n),np.uint8);cv2.fillPoly(a,[f(p)],1,shift=4);acc+=a.astype(np.int32)*(1 if area(p)>0 else -1)
    m=(acc!=0).astype(np.uint8);C,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);H=[c for c,z in zip(C,h[0]) if z[3]>=0 and cv2.contourArea(c)>.004*n*n]
    if len(H)<2: return []
    k=np.zeros_like(m);cv2.fillPoly(k,[cv2.convexHull(np.vstack(H))],1);k=cv2.dilate(k,np.ones((3,3),np.uint8));C,_=cv2.findContours(m&k,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [(c[:,0]/s-.52)*[1,-1] for c in C if cv2.contourArea(c)>12]
if __name__=='__main__':
    q=v[v.n==4].sort_values('ink').reset_index(drop=True);print(len(q));fig=page(260,190);ax=canvas(fig);J=np.linspace(0,len(q)-1,84).astype(int)
    for a,i in enumerate(J):
        P=cutw(q.id[i]);x,y=11+18.3*(a%14),182-31*(a//14)-6;ax.add_patch(PathPatch(compound([p*16+[x,y] for p in P]),facecolor='#b4b4b4',edgecolor='none'));K=cross(P)
        if K: ax.add_patch(PathPatch(compound([p*16+[x,y] for p in K]),facecolor=INK,edgecolor='none',zorder=4))
        ax.text(x,y-10.5,f'{i} {q.country[i][:8]}',fontsize=5,ha='center')
    fig.savefig('tmp/look/held_wheels.png',dpi=120);q.to_pickle('deep/rings/wheels4.pkl')
