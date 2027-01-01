from svg import *
STEP=[(1,37632),(2,7113),(3,31474),(6,62050),(12,75902),(37,53962),(74,73300),(148,86183),(222,74112),(444,91051),(666,5090)]
def tree_of(n): return free(graph(tree(n)))
def try_(cands,out):
    """which real figures can carry a step, with the new line in red"""
    o='';k=0;W_=5
    for (n,prev,ids) in cands:
        for i in ids:
            x=8+(k%W_)*39;y=10+(k//W_)*40;F=Fig(i,x,y+4,33,30);L=newline(F,tree_of(prev)) if prev else [];o+=F.body()
            if L:
                e=max(L,key=lambda e:seglen(F,e));g=region(F,[[e],[(a,b) for a,b,_ in F.E if {a,b}!=set(e)]])[0];o+=f'<path d="{d_of(g)}" fill="{RD}"/>'
            o+=txt(x,y+2,f'{n}: {i} {D.country[i]} {len(L)} {"" if F.A and free(F.A)==tree_of(n) else "NO"}',2.6,'Inter',500);k+=1
    html([(1,o,'')],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/'+out,'1.6','1'])
if __name__=='__main__':
    try_([(2,1,[7113,97616]),(3,2,[31474,24565,84785]),(6,3,[62050,57026,33265]),(12,6,[75902,77876,54332,40891]),(37,12,[53962,4296,89047,32885]),(74,37,[73300,97772,95923]),(148,74,[86183,45106,55803]),(222,148,[74112,61007,65989]),(444,222,[91051,93298,54463,90239]),(666,444,[5090,88944,44718])],'c')
