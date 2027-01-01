"""Except here: goats of the upper Indus with horns that bend again and again"""
from svg import *
from horned import goat
def page():
    o='';row=lambda y,h,L:''.join(goat(i,x,y,w,h,flip=f)[0] for i,x,w,f in L)
    o+=row(46,100,[(50979,10,56,0),(50980,72,56,0),(49485,138,60,0)])
    o+=row(153,74,[(38311,10,58,0),(49498,72,38,0),(59696,113,42,0),(47551,158,42,0)])
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">Except here.</h1>'
    t+='<p class="t lead" style="left:13mm;top:237mm;width:92mm;font-size:19pt;line-height:1.16;font-weight:700">A goat’s horns grow until it dies. A goat on a rock never dies.</p>'
    t+='<div class="t" style="left:108mm;top:236.5mm;width:90mm;font-size:9.6pt;line-height:1.4"><p>On the rocks along the upper Indus in Pakistan there are goats whose horns do not stop at one bend. The first one here has ten bends in one horn and eleven in the other.</p><p style="margin-top:2mm">We counted 2,204 goats there. About a hundred have a horn that bends three times or more. Of 1,500 goats from other places, drawn by lot, four have.</p><p style="margin-top:2mm">The markhor, a wild goat with corkscrew horns up to 160 centimetres long, still lives by that river.</p></div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(14,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.3','14'])
