"""a hundred years, each with its drawing"""
from svg import *
def page():
    import two3;H={name_of(k) for i,k in W.items() if share(i)>=1-1e-9}|set(two3.T3);o='';x0,y0,cw,ch=12.5,59,18.6,22.7;n=0
    for y in range(1930,2030):
        c,r=y%10,(y-1930)//10;f=name_of(code[y]) in H;n+=f;X,Y=x0+c*cw,y0+r*ch;s,_=rule(y,X+2.2,Y,cw-4.4,ch-7.2,color='#000' if f else RD,lw=.95 if f else .6,ay=1);o+=s+txt(X+cw/2,Y+ch-3.1,str(y),2.9,'Inter',800 if f else 500,'middle')
    print('found',n)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:125mm;font-size:46pt">You were born in a drawing.</h1>'
    t+='<div class="t lead" style="left:139mm;top:15mm;width:58mm;font-size:10.4pt;line-height:1.36">Find your year. A year is a whole number, so it is a drawing too. The black ones we have found on rocks. Those born in 1977 and in 1987 share one drawing, held in two places.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(21,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.5','21'])
