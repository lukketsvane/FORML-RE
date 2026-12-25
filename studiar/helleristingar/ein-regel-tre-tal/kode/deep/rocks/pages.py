"""The pages with nothing but a rock. Black: the figures of the database. Grey: what else the archive's drawing shows (rest.json, from rest.py), where it has been traced. usage: pages.py [numbers]"""
import sys;sys.path.insert(0,'deep/rocks')
from whole import *
B=[('0b35891f','Valla Östergård, Tossene',(),0),('c169211e','Arendal, Ekelid, Tanum',(),0),('094410a3','Lilla Arendal, Tanum',(),0),('06cebcc3','Sandåker, Näsinge',('_016','_018'),0),('c01c4497','Störreberg, Bro',(),0),('4573540e','Boglösaby, Uppland',(),0),('7a891e64','Lyse',(),0),('9d26de8c','Anneslätt, Askum',(),0),('d06605e6','Överby, Tossene',(),1),('00c6dd2c','Rished, Askum',('_013',),1),('ee3f531e','Skindelsröd, Askum',(),1)]
NAMED={'arendal':'c169211e','overby':'d06605e6','rished':'00c6dd2c'};REST={NAMED[k]:v for k,v in json.load(open('deep/rocks/rest.json')).items() if k in NAMED}
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(len(B))):
        z,n,drop,turn=B[i];q=union(z,drop);f=page(141,178);ax=canvas(f);G=[[np.array(p) for p in g] for g in REST.get(z,[])];A=np.vstack([q[['x0','y0']],q[['x1','y1']]]+[p for g in G for p in g]);(X0,Y0),(X1,Y1)=A.min(0),A.max(0);W,H=X1-X0,Y1-Y0
        if turn: W,H=H,W
        c=min(137/W,174/H)
        for P,ink in [(g,'#9a9a9a') for g in G]+[(smooth(placed(r.path,r.a,r.tx,r.ty)),INK) for r in q.itertuples()]:
            P=[(p-[(X0+X1)/2,(Y0+Y1)/2])*c for p in P];P=[np.c_[70.5+p[:,1],89+p[:,0]] if turn else np.c_[70.5+p[:,0],89-p[:,1]] for p in P];ax.add_patch(PathPatch(compound(P),facecolor=ink,edgecolor='none',lw=0))
        f.savefig(f'deep/rocks/figs/rock-{z}.pdf');f.savefig(f'deep/rocks/figs/rock-{z}.png',dpi=150);plt.close(f);print(z,n,len(q),'figures,',len(G),'pieces in grey, box %.0f x %.0f mm'%(W*c,H*c))
