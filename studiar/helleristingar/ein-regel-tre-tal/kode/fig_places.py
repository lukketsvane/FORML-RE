"""What a new pair weighs. Above: one figure with seven limbs and its eleven places, each dot as large as the place counts. Under it: real figures of the kind that has that weight, drawn by lot; black, the limbs that sit in pairs. usage: fig_places.py [seed]"""
import sys,json;sys.path.insert(0,'work')
from throw import *
from fig_alive import *
from matplotlib.patches import Circle
from weight import long
if __name__=='__main__':
    R=json.load(open('work/weight.json'));SD=4;sd=int(sys.argv[1]) if len(sys.argv)>1 else 1;J=[('Ships','1/9',1/9),('Goats','1/3',1/3),('Painted figures','1',1.),('Real mammals','3',3.),('Chairs','8',8.)]
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.set.str.contains('mammal')];C=pd.read_parquet('work/o_chairs_open.parquet');D=pd.read_parquet('work/D.parquet');G=D[usable(D)&~D.dup&(D.share>=.97)&(D.holes<=1)&~D.i.isin([78177,90974,86502,73605,88082,97295,50106,85956,59926,1011])];cl=lambda q,a,b:q[(q['c1.0']==q.cub_t33)&q.k_t33.between(a,b)]
    im=lambda P:raster([np.asarray(p,float)*[1,-1] for p in P],SIZE);SETS=[(cl(G[G.mclass=='bronze_age_ship'],8,12),lambda f:photo(f.id)),(cl(G[G.mclass=='caprid'],8,12),lambda f:photo(f.id)),(cl(G[G.technique=='painting'],8,12),lambda f:photo(f.id)),(cl(M,7,12),lambda f:organism(f'ext/phylopic/{f.key}.png')),(cl(C,6,12),lambda f:im(chair(f.id)))]
    g=next(x for x in (throw(7,s,B=.05) for s in range(SD,400)) if lone(x).sum()==3);f0=g.box();W,H,CW=141,151,28.2;fig=page(W,H);ax=canvas(fig);S=25.;print('lone limbs',int(lone(g).sum()),'of',len(g.E),'places',[len(q) for q,_ in SETS])
    for j,((n,t,w),(q,pic)) in enumerate(zip(J,SETS)):
        x,y=CW*(j+.5),H-22.5;g.show(ax,x,y,S,SD,frame=f0,color='#c4c4c4',rough=1.2);p=np.where(lone(g),w,1.);p=p/p.sum();c,z=f0
        for (E,u,v),a in zip(g.E,p): m=even(E,41)[20];ax.add_patch(Circle(((m-c)/z*S)*[1,-1]+[x,y],1.23*np.sqrt(a*11),facecolor=INK,edgecolor='white',lw=.5,zorder=6))
        ax.text(x,H-.5,t,fontsize=13 if w==1 else 11,ha='center',va='top',fontweight='bold' if w==1 else 'normal');ax.text(x,H-6.6,n,fontsize=9,ha='center',va='top');r=0
        for _,f in q.sort_values('id' if 'id' in q else 'key').sample(frac=1,random_state=sd+j).iterrows():
            try: show(ax,pic(f),x,H-50.5-25.6*r,23.4,f.cub_t33)
            except AssertionError: continue
            r+=1
            if r==4: break
        ax.text(x,2.2,f'{long(w):.0f}',fontsize=11,ha='center',va='center',fontweight='bold' if w==1 else 'normal')
    fig.savefig('work/figs/places.pdf');fig.savefig('work/figs/places.png',dpi=150)
