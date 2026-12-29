import re,random,collections,sys,glob,numpy as np
def clean(t): return re.findall(r'[a-z]+',t.lower().replace('j','i').replace('v','u'))
def latin():
    fs=sorted(glob.glob('ll/**/*.txt',recursive=True));random.Random(0).shuffle(fs);W=[]
    for f in fs:
        W+=clean(open(f,errors='ignore').read())
        if len(W)>200000: break
    return W
def voy(lang):
    F='data/ZL3b-n.txt';meta={};V=[]
    for l in open(F,encoding='utf-8',errors='replace'):
        m=re.match(r'<(f\w+)>\s+<!(.*)>',l)
        if m: meta[m[1]]=dict(re.findall(r'\$(\w)=(\w)',m[2]));continue
        m=re.match(r'<(f\w+)\.(\w+),(.)(P)\w?>\s*(.*)',l)
        if not m or meta[m[1]].get('L')!=lang: continue
        t=re.sub(r'<->','.',m[5]);t=re.sub(r'<[^>]*>','',t);t=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',t);t=re.sub(r"[{}'\s]",'',t)
        V+=[x for x in re.split('[.,]',t) if re.fullmatch('[a-z]+',x)]
    return V
M=int(sys.argv[3]) if len(sys.argv)>3 else 150;K=300
def lm(words):
    c=collections.Counter(words);top=[w for w,_ in c.most_common(M)];idx={w:i for i,w in enumerate(top)};U=M
    s=[idx.get(w,U) for w in words];T=np.full((M+1,M+1),0.1)
    for a,b in zip(s,s[1:]): T[a,b]+=1
    T/=T.sum(1,keepdims=True);u=np.bincount(s,minlength=M+1)+1.;u/=u.sum()
    return top,T,u
def em(cs,T,u,iters,seed,Kc):
    r=np.random.default_rng(seed);S=T.shape[0];E=r.random((S,Kc+1))+.1;E/=E.sum(1,keepdims=True)
    n=len(cs);cs=np.array(cs)
    for it in range(iters):
        Ec=E[:,cs].T # n x S
        al=np.zeros((n,S));sc=np.zeros(n);a=u*Ec[0];sc[0]=a.sum();al[0]=a/sc[0]
        for t in range(1,n):
            a=(al[t-1]@T)*Ec[t];sc[t]=a.sum();al[t]=a/sc[t]
        be=np.ones(S);post=np.zeros((n,S));post[-1]=al[-1]
        for t in range(n-2,-1,-1):
            be=T@(Ec[t+1]*be)/sc[t+1];p=al[t]*be;post[t]=p/p.sum()
        ll=np.log(sc).sum()/n
        En=np.full((S,Kc+1),1e-6)
        np.add.at(En.T,cs,post)
        E=En/En.sum(1,keepdims=True)
    return ll,post.argmax(1)
def ciph(words,homo,seed):
    r=random.Random(seed);c=collections.Counter(words);code={};nxt=0;out=[]
    for w,_ in c.most_common():
        h=r.randint(1,homo);code[w]=list(range(nxt,nxt+h));nxt+=h
    return [r.choice(code[w]) for w in words]
def run(name,cwords,plain_cipher,lmwords,iters=40,seeds=3):
    top,T,u=lm(lmwords)
    cc=collections.Counter(cwords);ctop={w:i for i,(w,_) in enumerate(cc.most_common(K))}
    cs=[ctop.get(w,K) for w in cwords]
    res=[]
    for sh in (0,1):
        seq=cs[:]
        if sh: random.Random(5).shuffle(seq)
        best=max((em(seq,T,u,iters,s,K) for s in range(seeds)),key=lambda x:x[0])
        res.append(best)
    acc=''
    if plain_cipher:
        idx={w:i for i,w in enumerate(top)};tr=np.array([idx.get(w,M) for w in plain_cipher])
        dec=res[0][1];m=tr<M
        acc=f' | spravne dekodovano (castych slov): {100*(dec[m]==tr[m]).mean():5.1f} %  (jen hadani nejcastejsiho: {100*(tr[m]==0).mean():.1f} %)'
    print(f'{name:34} skore {res[0][0]:7.3f}  zamichane {res[1][0]:7.3f}  rozdil {res[0][0]-res[1][0]:6.3f}{acc}',flush=True)
