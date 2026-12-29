import sys,io,contextlib;from em3b import *
which=sys.argv[1];N=int(sys.argv[2])
de=open('de2/words.txt').read().split();cs_=open('hist/d/cs.train').read().split()
if which=='ctl':
    la=latin()
    for nm,W in (('nemcina',de),('latina',la),('cestina',cs_)):
        pt=W[:N];lmw=W[N:]
        for h in (1,3):
            c=ciph(pt,h,1);run(f'{nm} kod {h} var.',c,pt,lmw)
else:
    la=latin()
    for L in ('A','B'):
        V=voy(L)[:N]
        for nm,W in (('nemcina',de),('latina',la),('cestina',cs_)):
            run(f'rukopis {L} jako {nm}',V,None,W)
