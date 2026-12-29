import re,random,collections,math,io,contextlib,sys
import numpy as np
F='data/ZL3b-n.txt';meta={};VA=[];VB=[]
for l in open(F,encoding='utf-8',errors='replace'):
    m=re.match(r'<(f\w+)>\s+<!(.*)>',l)
    if m: meta[m[1]]=dict(re.findall(r'\$(\w)=(\w)',m[2]));continue
    m=re.match(r'<(f\w+)\.(\w+),(.)(P)\w?>\s*(.*)',l)
    if not m: continue
    t=re.sub(r'<->','.',m[5]);t=re.sub(r'<[^>]*>','',t);t=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',t);t=re.sub(r"[{}'\s]",'',t)
    w=[x for x in re.split('[.,]',t) if re.fullmatch('[a-z]+',x)]
    L=meta[m[1]].get('L')
    if L in('A','B') and w: (VA if L=='A' else VB).append(w)
def lines(words,n=10): return [words[i:i+n] for i in range(0,len(words),n)]
sys.argv=['x','ll/isidore/17.txt','ll/isidore/4.txt','ll/isidore/3.txt','ll/isidore/11.txt']
with contextlib.redirect_stdout(io.StringIO()): import big as B
de=open('de2/words.txt').read().split()
la=B.lat
cs=open('hist/d/cs.train').read().split();it=open('hist/d/it.train').read().split();en=[]
T={'Rukopis A':VA,'Rukopis B':VB,'Nemcina (Durandus)':lines(de[20000:]),'Latina (Isidor)':lines(la),'Cestina (bible)':lines(cs),'Italstina':lines(it)}
# controls: letter-level Naibbe-like cipher of Latin, copy-text gibberish
with contextlib.redirect_stdout(io.StringIO()):
    import syl
    o,ok=syl.enc(3,0,1,.1,1);g=B.gen(dict(mod=.5,mod2=.06,far=.25,win=12,mu=7.64),3)
T['Sifra s tabulkami (latina)']=o;T['Opisovani (nesmysl)']=[x for x in g if x]
N=11000;r=random.Random(1)
def take(L):
    out=[];c=0
    for l in L:
        out.append(l);c+=len(l)
        if c>=N: break
    return out
def mi(pairs,K):
    a=[x for x,_ in pairs];b=[y for _,y in pairs];top=set(w for w,_ in collections.Counter(a+b).most_common(K))
    a=[x if x in top else '#' for x in a];b=[y if y in top else '#' for y in b]
    J=collections.Counter(zip(a,b));A=collections.Counter(a);Bc=collections.Counter(b);n=len(a)
    return sum(v/n*math.log2(v*n/(A[x]*Bc[y])) for (x,y),v in J.items())
print(f"{'text':28} {'slov':>6} {'ruznych':>7} | navic proti nahode (milibity), K = 50 / 100 / 200 | z (K=100)")
for k,L in T.items():
    L=take(L);flat=[w for l in L for w in l]
    pairs=[(l[i],l[i+1]) for l in L for i in range(len(l)-1)]
    res=[]
    for K in(50,100,200):
        o=mi(pairs,K);nul=[]
        for _ in range(30 if K==100 else 10):
            # shuffle words within blocks of ~200 words (keeps topic, destroys order)
            sh=[];blk=[]
            for l in L:
                blk.append(l)
                if sum(map(len,blk))>=200:
                    ws=[w for x in blk for w in x];r.shuffle(ws);it2=iter(ws);sh+=[[next(it2) for _ in x] for x in blk];blk=[]
            if blk:
                ws=[w for x in blk for w in x];r.shuffle(ws);it2=iter(ws);sh+=[[next(it2) for _ in x] for x in blk]
            nul.append(mi([(l[i],l[i+1]) for l in sh for i in range(len(l)-1)],K))
        res.append((1000*(o-np.mean(nul)),(o-np.mean(nul))/(np.std(nul)+1e-12)))
    print(f"{k:28} {len(flat):6} {len(set(flat)):7} | {res[0][0]:6.0f} {res[1][0]:6.0f} {res[2][0]:6.0f} | {res[1][1]:5.1f}")
