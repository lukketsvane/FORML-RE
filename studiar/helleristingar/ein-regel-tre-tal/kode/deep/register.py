import subprocess,shutil,os,sys,datetime,filecmp
S='.';R='/home/user/FORML-RE/studiar/helleristingar/ein-regel-tre-tal'
sys.path.insert(0,S+'/deep');from closure import out
F=sorted({f for v in out.values() for f in v});new=changed=0
for f in F:
    g=f'{R}/kode/'+(f[5:] if f.startswith('work/') else f);os.makedirs(os.path.dirname(g),exist_ok=True)
    if not os.path.exists(g): new+=1;shutil.copy(f'{S}/{f}',g)
    elif not filecmp.cmp(f'{S}/{f}',g,False): changed+=1;print('differs',f);shutil.copy(f'{S}/{f}',g)
print(len(F),'files',new,'new',changed,'changed')
t=open(S+'/deep/reg7.md').read()
rings="""| **Rings and wheels** (`deep/rings`) | | |
| rings 1 | A new ring may be set in any field there is, each with the same chance. By this count 85 of 100 round nests with four closed figures or more would go inward and also lie side by side. At most 20 of 100 do | 7 |
| rings 2 | With three closed figures the count gives as many nests with one in another as with two side by side. Of those on rock 33 to 67 of 100 lie one in another | 50 |
| rings 3 | Of clean wheels with three spokes or more at least 60 of 100 have four, and at most 10 of 100 have three | 83, 2 |"""
t=t.replace('@@RINGS@@',rings).replace('@@TIME@@',datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'));assert '@@' not in t
open(R+'/forehandsregistrering-7.md','w').write(t);print(t.count('\n| ships')+t.count('\n| goats')+t.count('\n| people')+t.count('\n| size')+t.count('\n| strangers')+t.count('\n| rocks')+t.count('\n| rings'),'predictions')
