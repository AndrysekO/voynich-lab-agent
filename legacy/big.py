import re,random,math,collections,glob,sys,unicodedata
rnd=random.Random(5)
F='data/ZL3b-n.txt'
lines=[]
for l in open(F,encoding='utf-8',errors='replace'):
    m=re.match(r'<(f\w+)\.(\w+),(.)(P)\w?>\s*(.*)',l)
    if not m: continue
    t=re.sub(r'<->','.',m[5]); newp='<%>' in t; t=re.sub(r'<[^>]*>','',t)
    t=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',t).replace('{','').replace('}','').replace("'",'')
    ws=[w for w in re.split(r'[.,\s]+',t) if re.fullmatch('[a-z]+',w)]
    if ws: lines.append((m[1],newp,ws))
V=[w for _,_,ws in lines for w in ws]
lens=[len(ws) for *_,ws in lines]
def norm(s):
    s=unicodedata.normalize('NFD',s.lower().replace('æ','ae').replace('œ','oe'));s=''.join(c for c in s if not unicodedata.combining(c))
    return re.findall('[a-z]+',s.replace('j','i').replace('v','u').replace('w','u'))
fs=sys.argv[1:]
lat=[w for f in fs for w in norm(open(f,encoding='utf-8',errors='replace').read())]
print('Voynich paragraf. slov',len(V),'latina slov',len(lat))
# --- tables: affixes harvested from the manuscript
gal='(?:c[tkpf]h|[tkpf])'
def split(w):
    m=re.match(rf'((?:q?o|y|d|s|l|r)?{gal}?(?:ch|sh)?)(.*)$',w)
    p,s=m[1],m[2]
    return (p,s) if p and s else None
P,S=collections.Counter(),collections.Counter()
for w in V:
    x=split(w)
    if x: P[x[0]]+=1;S[x[1]]+=1
print('prefixu',len(P),'suffixu',len(S))
A=collections.Counter(''.join(lat)); let=[c for c,_ in A.most_common() if c in 'abcdefghiklmnopqrstuxyz']
W=[20,8,8,8,4,4]  # 52 karet
def pick(cnt,n): 
    r=[a for a,_ in cnt.most_common(n)]
    if len(r)<n: raise SystemExit(('malo',len(r),n))
    return r
def assign(items):
    cells=sorted(((A[c]*W[t],c,t) for c in let for t in range(6)),key=lambda x:(-x[0],x[1],x[2]))
    return {(c,t):items[i] for i,(_,c,t) in enumerate(cells)}
n=len(let)*6
def assignP(items):
    cells=sorted(((A[c]*W[t],c,t) for c in let for t in range(6)),key=lambda x:(-x[0],x[1],x[2]))
    zero=[x for x in cells if x[2]==0];rest=[x for x in cells if x[2]!=0]
    keep=sorted(zero+rest[:len(items)-len(zero)],key=lambda x:(-x[0],x[1],x[2]))
    d={(c,t):items[i] for i,(_,c,t) in enumerate(keep)}
    return {(c,t):d.get((c,t),d[c,0]) for c in let for t in range(6)}
pl=[a for a,_ in P.most_common(n)]
good=[x for x,_ in S.most_common() if all(split(p+x)==(p,x) for p in pl)]
sl=good[:n]; pre=assignP(pl); suf=assign(sl)
comb={p+x for p in pre.values() for x in suf.values()}
ul=[w for w,_ in collections.Counter(V).most_common() if w not in comb][:n]
print('vhodnych suffixu',len(good),'samostatna slova',ul[:12],'...',ul[-3:])
uni=assign(ul)
print('bunek',n)
def enc(text,pu=.5):
    out=[];src=[];i=0;t=lambda:rnd.choices(range(6),W)[0]
    while i<len(text):
        if i+1<len(text) and rnd.random()>=pu: g=text[i:i+2];out.append(pre[g[0],t()]+suf[g[1],t()])
        else: g=text[i];out.append(uni[g,t()])
        src.append(g);i+=len(g)
    return out,src
txt=''.join(c for c in ''.join(lat) if c in let)
ct,src=enc(txt); need=len(V)
print('latina ma pismen',len(txt),'-> slov sifry',len(ct));assert len(ct)>=need
ct,src=ct[:need],src[:need]
print('spotreba',sum(map(len,src)),'pismen')
print('ukazka',' '.join(src[:14]),'=>',' '.join(ct[:14]))
# ambiguity
dec=collections.defaultdict(set)
for (c,t),v in uni.items(): dec[v].add(c)
for (a,t),p in pre.items():
    for (b,u),s in suf.items(): dec[p+s].add(a+b)
print('sifrova slova s vice ctenimi: %.1f%%'%(100*sum(len(dec[w])>1 for w in ct)/len(ct)))
def lev1(a,b):
    if a==b: return False
    if abs(len(a)-len(b))>1: return False
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]: i+=1
    return a[i+1:]==b[i+1:] or a[i+1:]==b[i:] or a[i:]==b[i+1:]
def ent(ws):
    s='.'.join(ws);u=collections.Counter(s);b=collections.Counter(zip(s,s[1:]))
    H=lambda c:-sum(v/sum(c.values())*math.log2(v/sum(c.values())) for v in c.values())
    return H(u),H(b)-H(u)
def order(ws): 
    r=sum(a==b for a,b in zip(ws,ws[1:]));t=sum(a==b==c for a,b,c in zip(ws,ws[1:],ws[2:]));l=sum(lev1(a,b) for a,b in zip(ws,ws[1:]))
    return r,t,l
def linefx(ws):
    i=0;f=collections.Counter();r=collections.Counter();e=collections.Counter();o=collections.Counter()
    for n in lens:
        x=ws[i:i+n];i+=n
        if n<4: continue
        f[x[0][0]]+=1;r.update(w[0] for w in x[1:]);e[x[-1][-1]]+=1;o.update(w[-1] for w in x[:-1])
    def tv(a,b): A_,B=sum(a.values()),sum(b.values());return 50*sum(abs(a[k]/A_-b[k]/B) for k in set(a)|set(b))
    return tv(f,r),tv(e,o)
def topic(ws,k=20):
    # frequent words' burstiness: avg max share in 20 chunks vs shuffled
    C=collections.Counter(ws);N=len(ws)//k;top=[w for w,c in C.items() if 30<=c<=400];cs=[collections.Counter(ws[i*N:(i+1)*N]) for i in range(k)]
    return sum(sum((c[w]-C[w]/k)**2/(C[w]/k) for c in cs)/(k-1) for w in top)/len(top)
def rep(name,ws):
    C=collections.Counter(ws);h=ent(ws);sh=[]
    for _ in range(10): x=ws[:];rnd.shuffle(x);sh.append(order(x))
    o=order(ws);m=[sum(z)/10 for z in zip(*sh)];L=[len(w) for w in ws];mu=sum(L)/len(L);sd=(sum((x-mu)**2 for x in L)/len(L))**.5
    f=linefx(ws)
    print(f"\n{name}: slov {len(ws)} ruznych {len(C)} hapax {sum(v==1 for v in C.values())} top {100*C.most_common(1)[0][1]/len(ws):.2f}% top10 {100*sum(v for _,v in C.most_common(10))/len(ws):.1f}% delka {mu:.2f}±{sd:.2f} h1 {h[0]:.2f} h2 {h[1]:.2f}\n  dvojice {o[0]} (nahodne {m[0]:.0f}) trojice {o[1]} ({m[1]:.1f}) podobni sousede {o[2]} ({m[2]:.0f}) | radek zac {f[0]:.0f}% konec {f[1]:.0f}% | shlukovani {topic(ws):.2f}")
    print('  ',C.most_common(12))
print('=====')
import multiprocessing as mp
def g1(w): return re.match(r'c[tkpf]h|ch|sh|.',w)[0]
def strip0(w,first): return w[1:] if first and w[0] in 'yds' and g1(w)!='sh' and len(w)>1 else w
PG=[];Ls=[]
for f,np_,ws in lines: PG.append((f,np_));Ls.append(len(ws))
VS=[[strip0(w,i==0 and not np_) for i,w in enumerate(ws)] for f,np_,ws in lines]
VR=[ws for *_,ws in lines]
SUB=[('k','t','p','f'),('ch','sh'),('cth','ckh','cph','cfh'),('o','a'),('l','r'),('e','ee'),('ee','eee'),('d','s'),('iin','in'),('in','ir'),('iin','iir'),('iin','iiin'),('y','o'),('m','r')]
WT={'p':.12,'f':.05,'t':.6,'cph':.2,'cfh':.08,'eee':.3,'iiin':.2,'iir':.3,'ir':.4,'m':.3,'a':.8}
TK=re.compile(r'c[tkpf]h|ch|sh|i+[nrlm]|e+|.')
def toks_(w): return TK.findall(w)
def modify(w,r):
    t=toks_(w);x=r.random()
    if x<.55:
        i=r.randrange(len(t));c=[(b,WT.get(b,1)) for g in SUB if t[i] in g for b in g if b!=t[i]]
        if c: t[i]=r.choices([b for b,_ in c],[v for _,v in c])[0]
    elif x<.80:   # add / drop at the front
        if t[0]=='q': t=t[1:]
        elif t[0]=='o' and len(t)>1 and t[1] in 'ktpf' and r.random()<.6: t=['q']+t
        elif t[0] in('o','y','d','s','l','ch','sh') and len(t)>2 and r.random()<.5: t=t[1:]
        else: t=[r.choice(['o','o','y','d','ch','l'])]+t
    else:         # add / drop inside or change the ending
        if len(t)>2 and r.random()<.5: del t[r.randrange(1,len(t))]
        else: 
            e=r.choice([['d','y'],['y'],['a','iin'],['o','l'],['a','r'],['a','l'],['o','r'],['e']])
            t=t[:-1]+e if len(t)>1 else t+e
    s=''.join(t);return re.sub(r'(.)\1\1\1+',r'\1\1\1',s)
def ok(w,r,mu):
    if not w or w=='q' or w.endswith('q') or re.search(r'q[^o]|(ch|sh)(ch|sh)|[ktpf][ktpf]|yy|aa|oo|dd|ll|rr|ss',w): return False
    return r.random()<1/(1+math.exp((len(w)-mu)/.9))
def gen(p,seed):
    r=random.Random(seed);H=[['daiin','chol','chedy','okaiin','qokeedy','shey','or','dar']];out=[];allw=H[0][:]
    for (f,np_),n in zip(PG,Ls):
        cur=[]
        for _ in range(n):
            x=r.random()
            if x<p['far']: s=r.choice(allw)
            else:
                k=min(int(r.expovariate(1/p['win'])),len(H)-1+(1 if cur else 0))
                src=(cur if k==0 else H[-k]) if cur else H[-1-min(k,len(H)-1)]
                s=r.choice(src)
            for _t in range(20):
                w=s
                if r.random()<p['mod']:
                    w=modify(w,r)
                    if r.random()<p['mod2']: 
                        w=modify(w,r) if w else w
                if ok(w,r,p['mu']): break
            else: w=s
            cur.append(w)
        H.append(cur);out.append(cur);allw+=cur
    return out
def feats_(LL):
    r=random.Random(1);ws=[w for l in LL for w in l];C=collections.Counter(ws);N=len(ws);h=ent(ws);ln=[len(w) for w in ws];mu=sum(ln)/N
    o=order(ws)
    sh=[]
    # shuffle inside page
    pg=collections.defaultdict(list);i=0
    for (f,_),l in zip(PG,LL): pg[f]+=l
    for _ in range(3):
        z=[]
        for v in pg.values(): q=v[:];r.shuffle(q);z+=q
        sh.append(order(z))
    m=[sum(x)/3 for x in zip(*sh)]
    top={w for w,c in C.items() if c>=30}
    # word above: share of words with an identical/similar word in the line above, against 5 lines up
    def vert(d):
        a=n=0
        for i in range(d,len(LL)):
            if PG[i][0]!=PG[i-d][0]: continue
            S_=LL[i-d]
            for w in LL[i]:
                n+=1;a+=any(w==x or lev1(w,x) for x in S_)
        return 100*a/n
    first=collections.Counter(g1(l[0]) for l in LL if len(l)>=4);rest=collections.Counter(g1(w) for l in LL if len(l)>=4 for w in l[1:])
    A_,B_=sum(first.values()),sum(rest.values());tv=50*sum(abs(first[k]/A_-rest[k]/B_) for k in set(first)|set(rest))
    return dict(typu=len(C),delka=mu,sd=(sum((x-mu)**2 for x in ln)/N)**.5,h2=h[1],top10=100*sum(v for _,v in C.most_common(10))/N,hapax=sum(v==1 for v in C.values()),dvojice=o[0],trojice=o[1],podob=o[2],dvoj_vs_str=o[0]/max(m[0],1),podob_vs_str=o[2]/m[2],shluk=topic(ws),nad1=vert(1),nad5=vert(5),radek=tv)
T0=feats_(VS);TR=feats_(VR)

VC=collections.Counter(V);DV=set(V)
def build(T,z):
    w=[20,8,8,8,4,4] if T==6 else [1/(t+1)**z for t in range(T)]
    cells=sorted(((A[c]*w[t],c,t) for c in let for t in range(T)),key=lambda x:(-x[0],x[1],x[2]));n=len(cells)
    pl=[a for a,_ in P.most_common()]
    zero=[x for x in cells if x[2]==0];rest=[x for x in cells if x[2]]
    keep=sorted(zero+rest[:len(pl)-len(zero)],key=lambda x:(-x[0],x[1],x[2]))
    d={(c,t):pl[i] for i,(_,c,t) in enumerate(keep)};pr={(c,t):d.get((c,t),d[c,0]) for c in let for t in range(T)}
    good=[x for x,_ in S.most_common() if all(split(p+x)==(p,x) for p in pl)];su={(c,t):good[i] for i,(_,c,t) in enumerate(cells)}
    comb={p+x for p in set(pr.values()) for x in su.values()}
    ul=[x for x,_ in VC.most_common() if x not in comb]
    if len(ul)<n: # not enough leftover words: remaining cells fall back to the letter's first table
        un={};
        for i,(_,c,t) in enumerate(sorted(cells,key=lambda x:(x[2]>0 and False,-x[0]))): 
            if i<len(ul): un[c,t]=ul[i]
        for c in let: 
            if (c,0) not in un: raise SystemExit('malo slov')
        un={(c,t):un.get((c,t),un[c,0]) for c in let for t in range(T)}
    else: un={(c,t):ul[i] for i,(_,c,t) in enumerate(cells)}
    dc={}
    for (c,t),x in un.items(): assert dc.get(x,c)==c;dc[x]=c
    ps={x:c for (c,t),x in pr.items()};ss={x:c for (c,t),x in su.items()}
    def D(x):
        if x in dc: return dc[x]
        a,b=split(x);return ps[a]+ss[b]
    return w,pr,su,un,D,len(set(pr.values())),len(set(su.values())),len(set(un.values()))
SG={}
def sig(w):
    if w not in SG: SG[w]=([w[:i]+'*'+w[i+1:] for i in range(len(w))],[w[:i]+w[i+1:] for i in range(len(w))])
    return SG[w]
def run(p,seed):
    T=p['T'];w_,pr,su,un,D,a_,b_,c_=build(T,p['z']);r=random.Random(seed);nu=p['nu'];q=p['q']
    UN={c:sorted({un[c,t] for t in range(T)}) for c in let};PR={c:sorted({pr[c,t] for t in range(T)}) for c in let};SU={c:sorted({su[c,t] for t in range(T)}) for c in let}
    cum=[];x=0
    for v in w_: x+=v;cum.append(x)
    R=range(T);t=lambda:r.choices(R,cum_weights=cum)[0]
    rec=collections.deque();E=collections.Counter();Wc=collections.Counter();Dc=collections.Counter();i=0;out=[];last=False;N=sum(Ls)
    def add(w,k):
        E[w]+=k;a,b=sig(w)
        for y in a: Wc[y]+=k
        for y in b: Dc[y]+=k
    while len(out)<N:
        if nu and out and r.random()<(nu*12 if last else nu): out.append(out[-1]);last=True;continue
        last=False
        w,n=(pre_(pr,su,txt,i,t),2) if r.random()<.5 else (un[txt[i],t()],1)
        if r.random()<q and rec:
            opt=[(y,1) for y in UN[txt[i]]]+[(a+b,2) for a in PR[txt[i]] for b in SU[txt[i+1]]]
            ex=[o for o in opt if E[o[0]]>0]
            if ex and r.random()<p['ex']: w,n=r.choices(ex,[E[o[0]] for o in ex])[0]
            else:
                sm=[o for o in opt if E[o[0]]<=0 and (Dc[o[0]]>0 or any(Wc[y]>0 for y in sig(o[0])[0]) or any(E[y]>0 for y in sig(o[0])[1]))]
                if sm: w,n=r.choice(sm)
        if nu and out and w==out[-1]: w,n=r.choice([(y,1) for y in UN[txt[i]] if y!=out[-1]])
        out.append(w);rec.append(w);add(w,1);i+=n
        if len(rec)>p['win']: add(rec.popleft(),-1)
    d=[];pv=None
    for w in out:
        if not(nu and w==pv): d.append(D(w))
        pv=w
    it=iter(out);LL=[[next(it) for _ in range(n)] for n in Ls];ty=set(out)
    return LL,''.join(d)==txt[:i],i,(a_,b_,c_),100*len(ty&DV)/len(ty)
def pre_(pr,su,txt,i,t): return pr[txt[i],t()]+su[txt[i+1],t()]
def job(a):
    p,s=a;LL,o,i,c,v=run(p,s);return p,feats_(LL),o,i,c,v,' '.join(LL[2000])
K=['typu','hapax','delka','h2','top10','dvojice','trojice','podob','podob_vs_str','shluk','nad1','nad5'];fm=lambda f:' '.join(f'{k}={f[k]:.2f}' if f[k]<100 else f'{k}={f[k]:.0f}' for k in K)
if __name__=='__main__':
    print('RUKOPIS',fm(T0))
    J=[]
    for T,z in((6,1),(12,1),(24,1),(48,1),(24,.5),(48,.5)):
        for q,win,ex in((0,40,1),(.6,40,1),(.6,40,.4),(.4,150,.7),(.8,40,.4)): J.append((dict(T=T,z=z,q=q,win=win,ex=ex,nu=.004),1))
    with mp.Pool(2) as P_:
        for p,f,o,i,c,v,e in P_.imap(job,J): print({k:x for k,x in p.items() if k!='nu'},'OK' if o else 'CHYBA','pismen',i,'polozek',c,'typy v rukopisu %.0f%%'%v,'\n   ',fm(f),flush=True)
