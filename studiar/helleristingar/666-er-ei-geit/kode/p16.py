"""twelve drawings make half of everything"""
from svg import *
TW=[(3,40402,'a horseshoe'),(28,2992,'a dog'),(7,86738,'a fork'),(12,46146,'a chair'),(56,86463,'a person'),(42,88432,'a cat'),(98,73645,'a horse'),(182,87285,'an ibex'),(2,97616,'a line'),(16,61060,'a cross'),(18,94343,'a trident'),(266,77140,'a deer')]
def page():
    st=collections.Counter(W.values());N=sum(st.values());c=collections.defaultdict(set)
    for i,k in W.items(): c[k].add(D.country[i])
    assert [name_of(k) for k,_ in st.most_common(12)]==[n for n,_,_ in TW],[name_of(k) for k,_ in st.most_common(12)]
    o='';x0,y0,cw,ch=14,54,46.5,62
    for k,(n,i,s) in enumerate(TW):
        x=x0+(k%4)*cw;y=y0+(k//4)*ch;F=Fig(i,x,y,40,37,0,1);o+=F.body();q=st[code[n]]
        o+=txt(x-.4,y+47.4,str(n),10.4,track=-.05)+txt(x,y+52,f'{s}',3,'Inter',700)+txt(x,y+55.8,f'{q:,} figures, {len(c[code[n]])} countries',2.55,'Inter',500)
    # the whole lot as one bar: every drawing as wide as its share
    x=14.;y=246;L=182;s=0
    for k,(q,v) in enumerate(st.most_common()):
        w=L*v/N
        if k<12: o+=f'<rect x="{x+.15:.3f}" y="{y}" width="{w-.3:.3f}" height="13" fill="#000"/>'+(txt(x+w/2,y+7.7,str(name_of(q)),2.7,'Inter Display',800,'middle','#fff') if w>1.9*len(str(name_of(q)))+.3 else txt(0,0,str(name_of(q)),2.7,'Inter Display',800,'middle','#fff',f'transform="translate({x+w/2+.95:.2f} {y+6.5}) rotate(-90)"'))
        else: s+=w
        x+=w
    o+=f'<rect x="{196-s+.15:.3f}" y="{y}" width="{s-.15:.3f}" height="13" fill="#b4b4b4"/>'
    h=sum(v for _,v in st.most_common(12));print(N,h,h/N,len(st),'once',sum(v==1 for v in st.values()),'grey field',s/L)
    o+=f'<path d="M14 {y+16}h{L*h/N:.2f}" stroke="{RD}" stroke-width=".9"/>'+txt(14,y+21.4,'These twelve',3.6,'Inter Display',800,color=RD)+txt(196,y+21.4,f'and the other {len(st)-12:,}',3.6,'Inter Display',800,'end')
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:46pt">Twelve drawings make half of everything.</h1>'
    t+=f'<div class="t" style="left:14mm;top:272.5mm;width:182mm;font-size:9pt;line-height:1.42">All 26,293 figures that could be counted, from 37 countries. They are {len(st):,} different drawings, and {sum(v==1 for v in st.values()):,} of those were made only once. The names are those of the figures shown. The next one with the same number may be something else. Seven of the twelve are capital letters as well: I, L, T, F, X, E and H.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(16,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','16'])
