"""Rows of table 2 from triangle.json, so that no number is typed by hand."""
import json,sys
T=json.load(open('work/triangle.json'))
K=[[('People','people'),('Painted figures','painted'),('Other four-legged','four-legged'),('Geometric signs','geometric'),('Goats and sheep','goats'),('Ships','ships'),('All on rock','all')],[('Sketches of today','sketches'),('Hieroglyphs, icons','signs'),('Blots','blots'),('Real mammals','mammals'),('Other real animals','other animals'),('Chairs','chairs')]]
n=lambda x:f'{x:,}'.replace(',','\\,')
def whole(p):
    """shares as whole numbers that add up to 100: the largest remainders get what is left"""
    v=[100*x for x in p];f=[int(x) for x in v]
    for i in sorted(range(len(v)),key=lambda i:f[i]-v[i])[:100-sum(f)]: f[i]+=1
    return f
def row(name,k): d=T[k];s=whole(d['share']);assert sum(s)==100,(k,s);return ' & '.join([name,n(d['n'])]+[str(x) for x in s]+[f'{d["off_count"]:.0f} ({d["off_count_chance"]:.0f})',f'{d["off"]:.0f} ({d["off_chance"]:.0f})'])+r' \\'
if __name__=='__main__': L=[row(*x) for x in K[0]]+[r'\hline']+[row(*x) for x in K[1]];open((sys.argv+['paper/table2.tex'])[1],'w').write('\n'.join(L)+'\n');print('\n'.join(L))
