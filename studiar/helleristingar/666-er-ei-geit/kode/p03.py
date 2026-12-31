"""the first twenty-four numbers, each on a figure"""
from svg import *
PUT={1:37632,2:97616,3:31474,4:31474,5:62050,6:62050,7:86738,8:86738,9:1662,10:94846,11:39166,12:46146,13:75902,14:77876,15:25253,16:85641,17:43846,18:94343,19:61060,20:85322,21:40312,22:23537,23:78253,24:37976}
SAY={1:'a dot',2:'the 1st prime',3:'the 2nd prime',4:'2 × 2',5:'the 3rd prime',6:'2 × 3',7:'the 4th prime',8:'2 × 2 × 2',9:'3 × 3',10:'2 × 5',11:'the 5th prime',12:'2 × 2 × 3',13:'the 6th prime',14:'2 × 7',15:'3 × 5',16:'2 × 2 × 2 × 2',17:'the 7th prime',18:'2 × 3 × 3',19:'the 8th prime',20:'2 × 2 × 5',21:'3 × 7',22:'2 × 11',23:'the 9th prime',24:'2 × 2 × 2 × 3'}
def page():
    o='';x0,y0,cw,ch=14,64,46.5,37.2
    for n in range(1,25):
        x=x0+((n-1)%4)*cw;y=y0+((n-1)//4)*ch;i=PUT[n];F=Fig(i,x+13.5,y,28.5,31.5,.5,1) if n>1 else Fig(i,x+17,y+15,16,16,.5,1)
        if n>1 and name(F.A)[0]!=name_of(code[n]): print('WRONG',n,i,name(F.A)[0])
        o+=F.body()+F.lines(RD,.75)+(F.ring(n,r=1.35,w=.75) if n>1 else F.ring(u=next(iter(F.A)) if F.A else None,n=1,r=1.35,w=.75))
        o+=txt(x-.5,y+8.6,str(n),11.5,track=-.05)+txt(x,y+12.6,SAY[n],2.45,'Inter',500)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:120mm;font-size:46pt">Learn to count again.</h1>'
    t+='<div class="t" style="left:122mm;top:15mm;width:75mm;font-size:9.4pt;line-height:1.42">The first twenty-four numbers, as people have left them on rocks. The red line is what we count. When a line bends, that is one line hung on another. The ring is the point you hold the drawing by. Hold the same carving by another point, and it has another number: 3 is also 4, 5 is also 6, and 7 is also 8.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(3,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.4','3'])
