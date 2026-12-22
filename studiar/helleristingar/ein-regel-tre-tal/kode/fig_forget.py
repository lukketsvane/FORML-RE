"""a: how a line of copies forgets its first form (calculated). b: how much oftener than the count two figures share a form, by distance (found, every joint clear). All the goats but two are from Asia, so they get no dot for another continent."""
import sys,json;sys.path.insert(0,'work')
from draw import *;from fig_hand import axes
if __name__=='__main__':
    R=json.load(open('work/roads.json'));N=json.load(open('work/near2.json'));W,H=141,70;fig=page(W,H);ax=canvas(fig)
    ax.text(0,H-.5,'a',fontsize=11,weight='semibold',va='top');ax.text(5,H-.9,'What a line of copies remembers',fontsize=10,va='top');ax.text(74,H-.5,'b',fontsize=11,weight='semibold',va='top');ax.text(79,H-.9,'What the rocks remember',fontsize=10,va='top')
    A=axes(fig,11,12,50,46);out={}
    for k in (6,8,10,12):
        s=100*np.array(R[str(k)]['same'][:11]);x=2*np.arange(11);c=100*R[str(k)]['chance'];A.plot(x,s,'-',color=INK,lw=.9,zorder=3);A.plot([0,20],[c,c],ls=(0,(4,2.6)),color=INK,lw=.5,zorder=2);A.text(20.6,c,f'{k} limbs' if k==6 else str(k),fontsize=9.2,va='center');out[k]=(s.round(1).tolist(),round(c,1))
    A.set_xlim(0,20);A.set_ylim(0,102);A.set_xticks([0,4,8,12,16,20]);A.set_yticks([0,25,50,75,100]);A.set_xlabel('limbs lost or gained since',fontsize=9.5,labelpad=2);A.set_ylabel('same form as the first, of 100',fontsize=9.5,labelpad=3)
    B=axes(fig,86,12,55,46);B.axhline(0,color=INK,lw=.7,zorder=1);T=['same\nsite','same\ncountry','same\ncontinent','other\ncontinent']
    for n,(nm,l,dx,ly) in enumerate((('ships clear','ships',-.11,46),('goats clear','goats',0,17.5),('people clear','people',.11,-7.5))):
        d=N[nm];c=d['count'];X=[i for i in range(4) if np.isfinite(d['rate'][i]) and not (l=='goats' and i==3)];Y=[100*(d['rate'][i]-c) for i in X]
        for i in X: B.plot([i+dx]*2,[100*(d['lo'][i]-c),100*(d['hi'][i]-c)],color=INK,lw=.7,zorder=2)
        B.plot([i+dx for i in X],Y,'o',ms=5,mfc={'ships':INK,'goats':'#9a9a9a','people':'white'}[l],mec=INK,mew=.8,zorder=3);out[l]=[round(v,1) for v in Y]
        B.text({'ships':.2,'goats':.16,'people':.3}[l],{'ships':46,'goats':7.5,'people':-9.5}[l],l,fontsize=9.5,va='center')
    B.text(2.56,3.4,'the count',fontsize=9.5,ha='center',va='center');B.spines['bottom'].set_visible(False);B.set_xlim(-.45,3.45);B.set_ylim(-18,55);B.set_yticks([0,20,40]);B.set_xticks(range(4),T,fontsize=8.6);B.tick_params(axis='x',length=0);B.set_ylabel('same form, above the count, of 100',fontsize=9.5,labelpad=3)
    print(out);fig.savefig('work/figs/forget.pdf');fig.savefig('work/figs/forget.png',dpi=150)
