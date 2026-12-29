from sylc import *
from em3b import run
import em3b
de=open('de2/words.txt').read().split();cs_=open('hist/d/cs.train').read().split();la=latin()
N=8000;VA,VB=voy('A'),voy('B')
for nm,W,L in (('latina',la,'la'),('nemcina',de,'de'),('cestina',cs_,'cs')):
    s=syls(W[:6000],L);c3=ciph(s,3,1);c6=ciph(s,6,1)
    for k,u in (('kod az 3 var.',c3),('kod az 6 var.',c6)):
        u=u[:10000];c=collections.Counter(u);print(f'  pocty {nm} {k}: ruznych {len(c)}, nejcast. {100*c.most_common(1)[0][1]/len(u):.2f} %, jen 1x {100*sum(1 for v in c.values() if v==1)/len(c):.0f} %',flush=True)
for mark in (False,True):
    print('\n=== hranice slov','OZNACENE' if mark else 'ZTRACENE','===',flush=True)
    for nm,W,L in (('latina',la,'la'),('nemcina',de,'de'),('cestina',cs_,'cs')):
        pt=syls(W[:6000],L,mark)[:N];lmw=syls(W[6000:],L,mark)
        for h in (1,3,6): run(f'{nm} kod az {h} var.',ciph(pt,h,1),pt,lmw)
        run(f'rukopis A jako {nm}',VA[:N],None,lmw);run(f'rukopis B jako {nm}',VB[:N],None,lmw)
