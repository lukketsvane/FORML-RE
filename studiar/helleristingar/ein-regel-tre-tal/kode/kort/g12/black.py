"""Full black. The plates are drawn in #111111, and a press prints that as a screen of dots, which roughens thin lines and small letters. This puts 0 for it in finished plates and touches nothing else. usage: black.py plate.pdf ..."""
import sys,re,os,fitz
V=rb'0?\.06(?:6+7?|67)\d*';PAT=re.compile(rb'(?<![\d.])'+V+rb' ('+V+rb' '+V+rb' )?(g|G|rg|RG)\b')
def black(f):
    d=fitz.open(f);n=0
    for x in range(1,d.xref_length()):
        if not d.xref_is_stream(x): continue
        o=d.xref_object(x)
        if '/FontFile' in o or '/Length1' in o or '/Subtype /Image' in o or '/Subtype/Image' in o: continue
        s=d.xref_stream(x)
        if not s or b'.066' not in s: continue
        t,k=PAT.subn(lambda m:(b'0 0 0 ' if m.group(1) else b'0 ')+m.group(2),s)
        if k: d.update_stream(x,t);n+=k
    if n: d.save(f+'.new',garbage=0,deflate=True);d.close();os.replace(f+'.new',f)
    return n
if __name__=='__main__': N=[(black(f),os.path.basename(f)) for f in sys.argv[1:]];print('plates',len(N),'| changed',sum(n>0 for n,_ in N),'| settings',sum(n for n,_ in N))
