"""The same ten forms on six continents. Black: no joint in doubt. Grey: the cell where only a figure with a joint in doubt was found."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *
CO=['Europe','Asia','Africa','Oceania','N America','S America'];NM=['Europe','Asia','Africa','Oceania','North America','South America']
P=[[4726,77488,70743,72394,56222,250],[299,77680,74372,25664,4710,80895],[63760,75660,59228,28870,84596,44207],[3771,58512,48105,72160,73097,62595],[40736,86302,67495,91833,85147,80992],[44028,58606,67904,71999,84268,46361],[63783,98026,56797,68525,94279,32016],[5036,77793,79145,29331,73055,32317],[49212,73730,61938,29113,99303,80933],[3558,54071,32954,96076,72879,46509]]
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');W,H=141,184;fig=page(W,H);ax=canvas(fig);cw=(W-17)/6;rh=17.5;s=15.2;g=0
    for c,n in enumerate(NM): ax.text(17+(c+.5)*cw,H-7.4,n.replace(' ','\n'),ha='center',va='baseline',fontsize=9.5,linespacing=.95)
    for r,I in enumerate(P):
        y=H-9-(r+.5)*rh;f=D.cub_t33[I[0]];icon(ax,f,6.5,y,12.5,.8)
        for c,i in enumerate(I):
            d=D.loc[i];assert d.cub_t33==f and d.continent==CO[c],(r,c,i,d.continent);ok=d['c1.0']==f;g+=not ok;figure(ax,d.id,17+(c+.5)*cw,y,s,color=INK if ok else '#9a9a9a')
    print('with a joint in doubt:',g);fig.savefig('work/figs/six.pdf');fig.savefig('work/figs/six.png',dpi=150)
