"""What a likeness of form is made of: of a hundred pairs on one sheet, two of a kind with as many limbs, from six to eight, so many have one form. Light: what the count gives. Grey: what strangers more than 1,000 km apart have beyond it. Black: what two on one sheet have beyond strangers. The numbers are those of outboth.json (both.py).
To the left three of the strangers of the title page with a neighbour from their own rock, and two animals from one page. python deep/reach/fig_made.py"""
import sys;sys.path[:0]=['work','deep/reach']
from deep import *
from draw import *
import json
from matplotlib.patches import Rectangle
PAIR={'people':('brandberg-ap20-naib125-p204-05','brandberg-ap20-naib125-p207-06'),'goats':('syunik70-p313-06','syunik70-p313-07'),'other four-legged':('ind93-w2-p163-12','ind93-w2-p163-11'),'ships':('unimus-khm-14311224-c146','unimus-khm-14311224-c145')}
NAME={'people':'People','goats':'Goats','other four-legged':'Other four-legged animals','ships':'Ships'}
LIGHT,GREY='#d2d2d2','#777777'
if __name__=='__main__':
    also_atlas();O=json.load(open('deep/reach/outboth.json'));d=pd.read_pickle('deep/reach/d.pkl').set_index('id');e=everything().set_index('id')
    for k,(a,b) in PAIR.items(): assert e.k[a]==e.k[b] and e.form[a]==e.form[b] and e.site[a]==e.site[b],k
    W,H=141,45.5;f=page(W,H);ax=canvas(f);x0,s=26.,1.147;y=H-3.2
    for x,c,t in ((x0,LIGHT,'by itself'),(x0+26,GREY,'with the thing'),(x0+59,INK,'from a neighbour')):
        ax.add_patch(Rectangle((x,y-1.3),3.4,2.6,facecolor=c,edgecolor='none'));ax.text(x+4.6,y,t,fontsize=9.6,va='center')
    ax.text(W,y,'of 100 pairs',fontsize=9.6,va='center',ha='right')
    for i,k in enumerate(PAIR):
        v=100*np.array(O[f'{k} 6-8']);c,far,own=v[6],v[5],v[0];yb=H-13.9-i*10.4;h=7.8;print(k,'by itself',round(c,1),'with the thing',round(far-c,1),'from a neighbour',round(own-far,1),'together',round(own,1))
        for j,a in enumerate(PAIR[k]): soft(ax,a,5.4+j*11.8,yb+h/2,10.4 if k=='ships' else 9.6 if k!='people' else 9.2,INK)
        ax.add_patch(Rectangle((x0,yb),c*s,h,facecolor=LIGHT,edgecolor='none'))
        if k=='ships':
            ax.add_patch(Rectangle((x0+c*s,yb),(own-c)*s,h,facecolor=GREY,edgecolor=INK,hatch='/////',lw=0));mid=own-c
        else:
            ax.add_patch(Rectangle((x0+c*s,yb),max(far-c,0)*s,h,facecolor=GREY,edgecolor='none'));ax.add_patch(Rectangle((x0+far*s,yb),(own-far)*s,h,facecolor=INK,edgecolor='none'));mid=far-c
        ax.add_patch(Rectangle((x0,yb),100*s,h,facecolor='none',edgecolor=INK,lw=.5))
        ax.text(x0+2,yb+h/2,NAME[k],fontsize=11,va='center');ax.text(x0+c*s-1.6,yb+h/2,f'{c:.0f}',fontsize=11,va='center',ha='right')
        if mid>3: ax.text(x0+(c+mid/2)*s,yb+h/2,f'{mid:.0f}',fontsize=11,va='center',ha='center',color='white',bbox=dict(boxstyle='round,pad=.12',fc=INK,ec='none') if k=='ships' else None)
        ax.text(x0+100*s-2,yb+h/2,f'{own:.0f}',fontsize=11,va='center',ha='right')
    f.savefig('deep/reach/figs/made.pdf');f.savefig('deep/reach/figs/made.png',dpi=170)
