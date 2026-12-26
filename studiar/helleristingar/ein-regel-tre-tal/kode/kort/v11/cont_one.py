"""The same line on four continents, on one page: every clear person whose name held."""
import sys;sys.path[:0]=['work','v11']
import coasts
from coasts import *
if __name__=='__main__':
    c=lambda n:P[P.continent==n];big={6:19.5,7:10.6,8:8.6,9:7.4,10:6.4,11:5.6,12:5.4};small={6:14.5,7:8.4,8:6.6,9:5.8,10:5.,11:4.6,12:4.4};W=141.;LAB=7.;GAP=.7;TOP=6.;SEP=4.2;J=[('Africa','Africa',big),('Asia','Asia',big),('Europe','Europe',small),('Australia','Oceania',small)]
    f=.60;J=[(t,n,{k:v*f for k,v in b.items()}) for t,n,b in J];H=sum(sum(b.values())+GAP*6+TOP for *_,b in J)+3*SEP+.6;fig=page(W+LAB,H);ax=canvas(fig);y=H;print(H)
    for t,n,b in J:
        q=c(n);ax.text(LAB,y-.2,t,fontsize=12.5,va='top');Y=bands(ax,q,LAB,y-TOP,W,b,GAP,.6,lw=1.);m=Y.pop('black');ax.text(LAB+W,y-.6,f'{len(q)}, {m} black',fontsize=11,va='top',ha='right');print(t,len(q),m)
        for k,yy in Y.items(): ax.text(LAB-2,yy,str(k),fontsize=9.2,ha='right',va='center')
        y-=sum(b.values())+GAP*6+TOP+SEP
    save(fig,'cont',120)
