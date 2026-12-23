"""writes the outcome of the seventh registration from the logs of the one run on the second half"""
import re
S='deep/log/';R='/home/user/FORML-RE/studiar/helleristingar/ein-regel-tre-tal/resultat/'
o=[]
for k in 'ships rocks goats people size twins places rings'.split():
    t=[l for l in open(S+k+'-1.txt').read().split('\n') if l.strip() and not re.match(r'^(c1|count \d|NOTE)',l)];o+=[f'== deep/{k}/test.py 1',*t,'']
open(R+'sjuande.txt','w').write('\n'.join(o));print('\n'.join(o)[:600]);print(len(o))
