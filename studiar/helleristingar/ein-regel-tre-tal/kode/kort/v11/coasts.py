"""The same line on four continents: every clear person whose name held, from each. And the line moved by one number: four other kinds, with the count's line (whole) and the line a pair of their own weight gives (dotted)."""
import sys;sys.path[:0]=['work','v11']
from coast import *
from weight import vec,best,W as WG
def panels(name,left,title_side,W=141.,LAB=7.,GAP=1.,BAND=None,SEP=9.,TOP=6.5):
    BAND=BAND or {6:27,7:15,8:12,9:10,10:8.5,11:7.5,12:7};h=sum(BAND.values())+GAP*(len(BAND)-1);H=len(left)*(h+TOP)+(len(left)-1)*SEP+.6;fig=page(W+LAB,H);ax=canvas(fig);X0=LAB if title_side=='l' else 0;y=H
    for t,q,aspect,own,lab in left:
        ax.text(X0,y-.4,t,fontsize=13,va='top');Y=bands(ax,q,X0,y-TOP,W,BAND,GAP,aspect,lw=1.,own=own)
        n=Y.pop('black');ax.text(X0+W,y-.8,f'{lab}, {n} black',fontsize=11,va='top',ha='right');print(t,lab,'black',n)
        for k,yy in Y.items(): ax.text(X0-2 if title_side=='l' else X0+W+2,yy,str(k),fontsize=9.5,ha='right' if title_side=='l' else 'left',va='center')
        y-=h+TOP+SEP
    save(fig,name,110);print(H)
def told(q): n=len(q);return f'{n:,}' if n>999 else str(n)
if __name__=='__main__':
    what=sys.argv[1] if len(sys.argv)>1 else 'all'
    if what in ('all','cont'):
        c=lambda n:P[P.continent==n]
        panels('cont_left',[('Africa',c('Africa'),.6,None,told(c('Africa'))),('Asia',c('Asia'),.6,None,told(c('Asia')))],'l');panels('cont_right',[('Europe',c('Europe'),.6,None,told(c('Europe'))),('Australia',c('Oceania'),.6,None,told(c('Oceania')))],'r')
    if what in ('all','kinds'):
        G=Q[Q.mclass=='caprid'];O=Q[Q.mclass=='quadruped_other'];T=Q[Q.technique=='painting'];w=lambda q:float(WG[best(vec(q))])
        for n,q in (('goats',G),('four-legged',O),('paintings',T),('ships',S),('people',P)): print(n,len(q),round(w(q),2),told(q))
        panels('kind_left',[('Goats',G,1.15,weighed(w(G)),told(G)),('Other four-legged animals',O,1.3,weighed(w(O)),told(O))],'l');panels('kind_right',[('Paintings',T,.9,weighed(w(T)),told(T)),('Ships',S,2.3,weighed(w(S)),told(S))],'r')
