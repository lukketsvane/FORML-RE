"""Everything on one scale: what a pair weighs in clear figures with six to twelve limbs, pictures on the left and things on the right. Four of each kind drawn by lot. Light grey, the figure; dark grey, its middle line; black, the limbs in pairs. usage: fig_one.py seen|sealed [seed]"""
import sys;sys.path.insert(0,'work')
import city as C
from houses import *
from fig_alive import *
from cut import trace,path as cpath
A=sys.argv[1] if len(sys.argv)>1 else 'seen';SD=int(sys.argv[2]) if len(sys.argv)>2 else 1
E,M,Ch,S_,Z=sets();cl=lambda q:q[q['c1.0']==q.cub_t33];c=E.mclass;Q=pd.read_parquet(f'city/houses_{A}.parquet');Q=Q[Q.clear];BAD=[78177,90974,86502,73605,88082,97295,50106,85956,59926,1011,99147,99188];XY={}
def plan(f):
    if f.city not in XY: XY[f.city]={r['id']:np.asarray(r['xy'],float) for r in pickle.load(open(f'city/read/{f.city}.pkl','rb'))['read']}
    q=XY[f.city][f.id];(_,_),(w,h),a=cv2.minAreaRect(q.astype(np.float32));a=np.radians(a if w>=h else a+90);k,s=np.cos(a),np.sin(a);return C.draw(q@np.array([[k,-s],[s,k]]))
rock=lambda f:photo(f.id);beast=lambda f:organism(f'ext/phylopic/{f.key}.png');seat=lambda f:raster([np.asarray(p,float)*[1,-1] for p in chair(f.id)],SIZE)
L=[('Ships',cl(E[c=='bronze_age_ship']),'by',rock,0),('Goats',cl(E[c=='caprid']),'by',rock,0),('Other four-legged animals',cl(E[c=='quadruped_other']),'by',rock,0),('Painted figures',cl(E[E.technique=='painting']),'by',rock,0),
   ('Terraces',Q[Q.use=='terrace'],'city',plan,1),('Flats',Q[Q.use=='flats'],'city',plan,1),('Schools',Q[Q.use=='school'],'city',plan,1),('Real mammals',cl(M[M.set.str.contains('mammal')]),None,beast,1),('Chairs',cl(Ch),None,seat,1)]
U,lo,hi=15.4,-6.56,3.5;W0=141;H=(hi-lo)*U+7;fig=page(W0,H);ax=canvas(fig);x0=W0/2;Y=lambda v:(np.log2(v)-lo)*U if v>0 else 11.
r=np.random.default_rng(3);ax.add_patch(PathPatch(cpath(trace([(0,0,np.c_[np.zeros(200),np.linspace(0,1,200)*(hi-lo)*U])],.75,r,rough=.6,N=1400,frame=(np.array([0,(hi-lo)*U/2]),(hi-lo)*U))[0]) if False else Path([(x0,Y(1/40)),(x0,(hi-lo)*U)]),facecolor='none',edgecolor=INK,lw=1.3,capstyle='round',zorder=2))
ax.plot([0,W0],[Y(1)]*2,color='#8a8a8a',lw=.5,zorder=1)
for w,s in ((1/32,'1/32'),(1/16,'1/16'),(1/8,'1/8'),(1/4,'1/4'),(1/2,'1/2'),(1,'1'),(2,'2'),(4,'4'),(8,'8'),(0,'0')): v0=ax.plot([x0,x0],[8.,14.],color=INK,lw=1.3,solid_capstyle='round') if w==0 else None;ax.plot([x0-1.1,x0+1.1],[Y(w)]*2,color=INK,lw=.7,zorder=2);ax.text(x0,Y(w)+.6,s,fontsize=8.8,ha='center',va='bottom',zorder=9,bbox=dict(fc='white',ec='none',pad=.6)) if False else ax.text(x0-1.9,Y(w),s,fontsize=8.8,ha='right',va='center',zorder=9)
LIM={'Ships':(.08,.13),'Goats':(.25,.45),'Other four-legged animals':(.45,.66),'Painted figures':(.84,1.07),'Real mammals':(2.0,4.29),'Chairs':(4.28,21)}   # the limits of Table 2
NUDGE={'Goats':-6.5,'Other four-legged animals':2.2,'Painted figures':10.6,'Schools':6.2}
for n,q,by,pic,side in L:
    f=fit(q,by,400);f=dict(f,**dict(zip(('lo','hi'),LIM.get(n,(f['lo'],f['hi'])))));x=x0+(6.2 if side else -9.4);g=1 if side else -1;xl=x+g*{'Goats':2.6,'Real mammals':-2.4,'Flats':-2.4}.get(n,0);y=Y(f['w']);y=max(y,11.);ax.plot([xl]*2,[max(Y(max(f['lo'],2**lo)),17.),max(Y(min(f['hi'],2**hi)),17.)] if f['hi']>.02 else [11.,11.],color=INK,lw=1.2,zorder=4);ax.plot(xl,y,'o',ms=6.4,color=INK,zorder=5);ax.plot([xl-1.1,xl,xl+1.1],[Y(2**hi)-1.5,Y(2**hi),Y(2**hi)-1.5],color=INK,lw=1.2,solid_joinstyle='round',zorder=5) if f['hi']>2**hi else None;yy=y+NUDGE.get(n,0);k=0;t=[]
    ax.plot([xl+g*1.3,x+g*4.6],[y,yy],color='#8a8a8a',lw=.45)
    pool=q[~q.i.isin(BAD)] if 'i' in q else q
    for _,z in pool.sample(frac=1,random_state=SD).iterrows():
        try: t.append(show(ax,pic(z),x+g*(10.6+13.6*k),yy+.9,12.8,z.cub_t33))
        except AssertionError: continue
        k+=1
        if k==4: break
    print(n,say(f),'pairs shown',t);ax.text(x+g*4.6,yy-7.4,n,fontsize=9.8,ha='left' if side else 'right',va='center')
ax.text(0,Y(1)+.7,'the count',fontsize=9.8,style='italic',va='baseline');ax.text(0,H-2,'pictures',fontsize=9.8,style='italic',va='center');ax.text(W0,H-2,'bodies and things',fontsize=9.8,style='italic',va='center',ha='right')
fig.savefig('work/figs/one.pdf');fig.savefig('work/figs/one.png',dpi=120);print(H)
