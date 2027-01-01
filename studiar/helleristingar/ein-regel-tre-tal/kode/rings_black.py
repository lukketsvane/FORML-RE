import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/rings');sys.argv=['x']
from fig_both import *
def comps(P,px=900):
    """the pieces of ink of a figure, outermost first: (depth, area, polygons)"""
    s=px;f=lambda p:np.round((p*[1,-1]+.52)*s*16).astype(np.int32);n=int(1.04*s)+2;acc=np.zeros((n,n),np.int32)
    for p in P: a=np.zeros((n,n),np.uint8);cv2.fillPoly(a,[f(p)],1,shift=4);acc+=a.astype(np.int32)*(1 if area(p)>0 else -1)
    m=(acc!=0).astype(np.uint8);C,h=cv2.findContours(m,cv2.RETR_TREE,cv2.CHAIN_APPROX_NONE);h=h[0];o=[]
    for i,c in enumerate(C):
        d=0;j=h[i][3]
        while j>=0: d+=1;j=h[j][3]
        if d%2==0: o.append((d//2,cv2.contourArea(c),[(c[:,0]/s-.52)*[1,-1]]+[(C[k][:,0]/s-.52)*[1,-1] for k in range(len(C)) if h[k][3]==i]))
    return sorted(o,key=lambda t:(t[0],-t[1]))
if __name__=='__main__':
    z=q.sort_values(['n','code'],kind='stable');L=z[z.kind=='line'].reset_index(drop=True);S=z[z.kind=='side'].reset_index(drop=True);L.to_pickle('deep/rings/nl.pkl');S.to_pickle('deep/rings/ns.pkl');fig=page(280,330);ax=canvas(fig);y=326
    for nm,Q in (('L',L),('S',S)):
        for i,t in enumerate(Q.itertuples()):
            x,yy=10+17.4*(i%16),y-18*(i//16)-9;P=cut(t);ax.add_patch(PathPatch(compound([p*14+np.array([x,yy]) for p in P]),facecolor=INK,edgecolor='none'));ax.text(x,yy-9.4,f'{nm}{i} {t.n}',fontsize=5,ha='center')
        y-=18*(-(-len(Q)//16))+6
    fig.savefig('tmp/look/held_rings.png',dpi=105)
