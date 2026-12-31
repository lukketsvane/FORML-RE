"""a goat in ten lines: every step is a finished figure on a rock somewhere, the newest line in red"""
from svg import *
from p07 import tree_of
STEP=[(1,37632,'Start with a dot.'),(2,97616,'Draw a line.'),(3,31474,'Bend it.'),(6,62050,'Add a line.'),(12,75902,'Add a head.'),(37,53962,'Hang it on a back.'),(74,73300,'Add a hind leg.'),(148,86183,'Add a tail.'),(222,74112,'Curl the tail.'),(444,93298,'Add one more leg.'),(666,5090,'Curl a horn.')]
def page():
    o='';x0,y0,cw,ch=14,50,46.5,59
    for k,(n,i,s) in enumerate(STEP):
        x=x0+(k%4)*cw;y=y0+(k//4)*ch;w,h=(39,37) if n!=666 else (92,84)
        F=Fig(i,x+(14 if n==1 else 0),y+(14.5 if n>1 else 34),w if n>1 else 13,h if n>1 else 13,0 if n!=666 else .5,1);o+=F.body()
        if n==1: o+=F.body(RD)
        else:
            L=newline(F,tree_of(STEP[k-1][0]))
            e=(min if n==148 else max)(L,key=lambda e:seglen(F,e));g=region(F,[[e],[(a,b) for a,b,_ in F.E if {a,b}!=set(e)]])[0] if len(F.E)>1 else F.g;o+=f'<path d="{d_of(g)}" fill="{RD}" fill-rule="evenodd"/>'
        if n>1:                                                  # the ring: the point with this number that is nearest to the new line
            def far(u):
                d={u:0};q=[u]
                while q:
                    a=q.pop(0)
                    for b in F.A[a]:
                        if b not in d: d[b]=d[a]+1;q.append(b)
                return min(d[e[0]],d[e[1]])
            o+=F.ring(u=min(heldat(F.r,n),key=lambda u:(far(u) if n not in (3,) else -far(u),F.pos[u][1])),r=1.35 if n<666 else 1.7,w=.75 if n<666 else .95)
        o+=txt(x-.4,y+8.2,str(n),11,track=-.05)+txt(x,y+12.6,s,3,'Inter',600)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">A goat in ten lines.</h1>'
    t+='<div class="t" style="left:14mm;top:237mm;width:80mm;font-size:9.6pt;line-height:1.42"><p>Every step is a finished figure that somebody left on a rock: a swan, a horse, an ibex. The newest line is red.</p><p>They are the same two moves. <b>Join</b> a line at the ring, and the number doubles. <b>Hang</b> the whole drawing on a line, and 12 becomes 37, the 12th prime. To <b>bend</b> a line is to hang it on another, so its 2 becomes a 3.</p></div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(5,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','5'])
