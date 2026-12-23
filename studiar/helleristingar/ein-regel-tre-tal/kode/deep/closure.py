"""closure.py : every script a look's test.py leans on, found by following the imports. Prints deep/<key>/x.py or work/x.py"""
import ast,os,sys
S='.';out={}
def names(f):
    t=ast.parse(open(f).read())
    for n in ast.walk(t):
        if isinstance(n,ast.Import): yield from (a.name.split('.')[0] for a in n.names)
        elif isinstance(n,ast.ImportFrom) and n.module: yield n.module.split('.')[0]
def walk(f,key,seen):
    if f in seen: return
    seen.add(f)
    for n in names(f):
        for c in (f'{S}/deep/{key}/{n}.py',f'{S}/work/{n}.py'):
            if os.path.exists(c): walk(c,key,seen);break
for key in ('ships','rocks','goats','people','size','twins','places','rings'):
    seen=set();walk(f'{S}/deep/{key}/test.py',key,seen);out[key]=sorted(os.path.relpath(f,S) for f in seen)
if __name__=='__main__':
    for k,v in out.items(): print(k,' '.join(v))
