"""the Inter faces as TrueType, so that the PDF holds real fonts and prints everywhere"""
import sys
from fontTools.ttLib import TTFont,newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(a,b,err=.6):
    f=TTFont(a);gs=f.getGlyphSet();o=f.getGlyphOrder();G={}
    for n in o:
        p=TTGlyphPen(gs)
        try: gs[n].draw(Cu2QuPen(p,err,reverse_direction=True));G[n]=p.glyph()
        except NotImplementedError: G[n]=TTGlyphPen(gs).glyph()
    g=f['glyf']=newTable('glyf');g.glyphOrder=o;g.glyphs=G;f['loca']=newTable('loca')
    h=f['hmtx']
    for n in o:
        G[n].recalcBounds(g);w,_=h[n];h[n]=(w,getattr(G[n],'xMin',0))
    m=f['maxp'];m.tableVersion=0x00010000
    for k,v in dict(maxZones=1,maxTwilightPoints=0,maxStorage=0,maxFunctionDefs=0,maxInstructionDefs=0,maxStackElements=0,maxSizeOfInstructions=0,maxComponentElements=max((len(x.components) if hasattr(x,'components') else 0) for x in G.values()),maxPoints=0,maxContours=0,maxCompositePoints=0,maxCompositeContours=0,maxComponentDepth=0).items(): setattr(m,k,v)
    f['post'].formatType=2.0;f['post'].extraNames=[];f['post'].mapping={};f['post'].glyphOrder=o
    for t in ('CFF ','CFF2','VORG'):
        if t in f: del f[t]
    f.sfntVersion='\x00\x01\x00\x00';f.save(b)
if __name__=='__main__': conv(sys.argv[1],sys.argv[2])
