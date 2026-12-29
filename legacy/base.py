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
