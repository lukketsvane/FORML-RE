"""The walk: 35 carvings from a ship by way of a goat to a person; the country and the number of limbs under each"""
import sys;sys.path.insert(0,'deep/twins')
from path import *
O=[177,8133,8222,1183,8333,7286,8395,149,8314,5025,8205,307,2810,6908,6458,7187,1744,3764,2206,389,1057,1461,4976,5017,3625,929,6060,6003,4961,3806,4883,3808,1766,2681,6747]
NAME=dict(SE='Sweden',NO='Norway',DK='Denmark',RU='Russia',AM='Armenia',PK='Pakistan',NA='Namibia',US='United States',PE='Peru',AU='Australia',IN='India',ZA='South Africa',KZ='Kazakhstan',ES='Spain',IT='Italy',FR='France',AR='Argentina',FI='Finland',EG='Egypt',KG='Kyrgyzstan',TJ='Tajikistan',LS='Lesotho',GB='Britain',JO='Jordan',VU='Vanuatu')
if __name__=='__main__':
    also_atlas();f,s=flips(O);k=[int(e.k[i]) for i in O]
    #U=np.radians(e.loc[O,['lat','lon']].values.astype(float));q=np.c_[np.cos(U[:,0])*np.cos(U[:,1]),np.cos(U[:,0])*np.sin(U[:,1]),np.sin(U[:,0])];g=6371*np.arccos(np.clip((q[1:]*q[:-1]).sum(1),-1,1));k=[int(e.k[i]) for i in O]
    print('steps',len(s),'least alike',min(s),'middle',np.median(s),'countries',e.country[O].nunique(),e.land[O].unique().tolist(),'limbs',k,'add',sum(np.diff(k)>0),'take',sum(np.diff(k)<0),'same',sum(np.diff(k)==0))
    for i,a,b in zip(O,[0]+s,f): print(e.id[i],e.country[i],e.mclass[i],e.site[i][:40],round(a,2),b)
    print('forms along the way',[e.form[i] for i in O[6:12]],'clear',[bool(e.clear[i]) for i in O],'same form in a step',sum(e.form[a]==e.form[b] for a,b in zip(O,O[1:])))
    RH=[16.5,20,26,28,30,29,28.5];W=141/5;fig=page(141,178);ax=canvas(fig);y=178.
    for r,h in enumerate(RH):
        for n in range(5):
            i=O[r*5+n];q=np.vstack(outline(e.id[i]));w_,h_=np.ptp(q,0);s=min(25/w_,(h-7.3)/h_,23.5);x=(n+.5)*W;figure(ax,e.id[i],x,y-(h-6)/2,s,flip=bool(f[r*5+n]));ax.text(x,y-h+3.2,f'{NAME[e.country[i]]} {k[r*5+n]}',fontsize=9,ha='center',va='center')
        y-=h
    fig.savefig('deep/twins/figs/walk.pdf');fig.savefig('deep/twins/figs/walk.png',dpi=150)
