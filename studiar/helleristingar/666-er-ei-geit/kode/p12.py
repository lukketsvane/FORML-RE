"""the numbers from 1 to 10,000 sorted by their last digit: which are on rocks"""
from svg import *
def page():
    # found: counted alike in all 28 ways, or by two of the three counts
    import two3;H={name_of(k) for i,k in W.items() if share(i)>=1-1e-9}|set(two3.T3)|{1};r=np.array([name_of(code[n]) in H for n in range(1,10001)]);x0,y0,s,gap=14,100,1.72,1.11;o='';P=collections.defaultdict(str)
    for n in range(1,10001):
        if not r[n-1]: continue
        d=(n-1)%10;t=((n-1)//10)%10;h=(n-1)//100;P[n%5==0]+=f'M{x0+d*(10*s+gap)+t*s:.2f} {y0+h*s:.2f}h{s}v{s}h-{s}z'
    o=f'<path d="{P[False]}" fill="#000"/><path d="{P[True]}" fill="{RD}"/>'
    a=np.arange(1,10001);f=a>=1000;m=a%5==0;print('found',r.sum(),'four digits: 5/0 %.3f others %.3f'%(r[f&m].mean(),r[f&~m].mean()),'all: %.3f %.3f'%(r[m].mean(),r[~m].mean()))
    for d in range(10): o+=txt(x0+d*(10*s+gap)+5*s,y0-3,str((d+1)%10),15,'Inter Display',900,'middle',RD if d in(4,9) else '#000')
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:120mm;font-size:60pt">Look at the last digit.</h1>'
    t+='<div class="t lead" style="left:122mm;top:15.5mm;width:75mm;font-size:11pt;line-height:1.36">These are the numbers from 1 to 10,000, sorted by the digit they end in, the small ones on top. Every square is a number whose drawing we have found on a rock. Among the numbers with four digits we have found one in eight of those that end in 1 to 4 or 6 to 9, and one in seventy of those that end in <b class="r">5</b> or <b class="r">0</b>.</div>'
    t+='<div class="t lead" style="left:14mm;top:277mm;width:182mm;font-size:11pt;line-height:1.36">A number that ends in 5 or 0 is 5 times something, so there is a 5 in its drawing: a line that bends twice.<br><span class="r">Now look at your arm.</span></div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(12,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1','12'])
