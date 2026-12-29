from sylc import *
r=random.Random(1)
de=open('de2/words.txt').read().split();cs_=open('hist/d/cs.train').read().split();la=latin()
VA,VB=voy('A'),voy('B');print('rukopis A slov',len(VA),'B',len(VB))
N=10000
def stats(u):
    u=u[:N];c=collections.Counter(u);n=len(u)
    H=-sum(v/n*math.log2(v/n) for v in c.values())
    return len(c),100*c.most_common(1)[0][1]/n,c.most_common(1)[0][0],100*sum(1 for v in c.values() if v==1)/len(c),H,sum(v for _,v in c.most_common(30))/n*100
print('\nA) POCTY na',N,'jednotek')
print(f"{'text':30} {'ruznych':>8} {'nejcast.%':>9} {'(co)':8} {'jen 1x %':>9} {'entropie':>8} {'top30 %':>8}")
T={'Rukopis A (slova)':VA,'Rukopis B (slova)':VB}
for nm,W,L in (('latina',la,'la'),('nemcina',de[20000:],'de'),('cestina',cs_,'cs')):
    T[f'{nm} slabiky']=syls(W,L);T[f'{nm} slova']=W
for k,u in T.items():
    a,b,cw,d,H,t30=stats(u);print(f"{k:30} {a:8} {b:9.2f} {cw:8} {d:9.1f} {H:8.2f} {t30:8.1f}")
# how many variants needed: distinct voynich words / distinct syllables
def mi(pairs,K):
    a=[x for x,_ in pairs];b=[y for _,y in pairs];top=set(w for w,_ in collections.Counter(a+b).most_common(K))
    a=[x if x in top else '~' for x in a];b=[y if y in top else '~' for y in b]
    J=collections.Counter(zip(a,b));A=collections.Counter(a);Bc=collections.Counter(b);n=len(a)
    return sum(v/n*math.log2(v*n/(A[x]*Bc[y])) for (x,y),v in J.items())
def gain(seq,K=100,rep=20):
    seq=seq[:11000];o=mi(list(zip(seq,seq[1:])),K);nul=[]
    for _ in range(rep):
        s=[]
        for i in range(0,len(seq),200):
            b=seq[i:i+200];b=b[:];r.shuffle(b);s+=b
        nul.append(mi(list(zip(s,s[1:])),K))
    return 1000*(o-np.mean(nul)),(o-np.mean(nul))/np.std(nul)
print('\nB) VAZBA MEZI SOUSEDY (milibity navic proti zamichani, 100 nejcastejsich jednotek)')
B={'Rukopis A':VA,'Rukopis B':VB}
for nm,W,L in (('latina',la,'la'),('nemcina',de[20000:],'de'),('cestina',cs_,'cs')):
    s=syls(W[:12000],L);m=syls(W[:8000],L,True)
    B[f'{nm} slabiky bez hranic slov']=s
    B[f'{nm} slabiky + znak hranice']=m
    B[f'{nm} slab. kod 3 varianty']=ciph(s,3,1)
    B[f'{nm} slab. kod 6 variant']=ciph(s,6,1)
for k,u in B.items():
    g,z=gain(u);print(f"{k:36} {g:6.0f}   (z={z:5.1f})",flush=True)
