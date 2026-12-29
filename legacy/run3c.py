import sys,io,contextlib;from em3b import *
N=8000
de=open('de2/words.txt').read().split();cs_=open('hist/d/cs.train').read().split();la=latin()
it=open('hist/d/it.train').read().split()
sys.argv=['x','ll/isidore/17.txt','ll/isidore/4.txt','ll/isidore/3.txt','ll/isidore/11.txt']
with contextlib.redirect_stdout(io.StringIO()):
    import big as B,syl
    o,ok=syl.enc(3,0,1,.1,1)
tab=[w for l in o for w in l][:N]
LM={'nemcina':de,'latina':la,'cestina':cs_}
for nm,W in LM.items():
    for L in ('A','B'): run(f'rukopis {L} jako {nm}',voy(L)[:N],None,W)
    run(f'[kontrola] italstina-kod jako {nm}',ciph(it[:N],3,2),None,W)
    run(f'[kontrola] sifra tabulky jako {nm}',tab,None,W)
