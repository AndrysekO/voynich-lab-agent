import sys,re,random,collections,io,contextlib,math
sys.argv=['x','ll/isidore/17.txt','ll/isidore/4.txt','ll/isidore/3.txt','ll/isidore/11.txt']
with contextlib.redirect_stdout(io.StringIO()): import big as B
import numpy as np
rg=np.random.default_rng(3);r=random.Random(5)
g1=lambda w:re.match(r'c[tkpf]h|ch|sh|.',w)[0]
last=lambda w:re.findall(r'c[tkpf]h|ch|sh|i+[nrlm]|e+|.',w)[-1]
LN=[(f,np_,ws) for f,np_,ws in B.lines]
par=[];k=-1;pf=None
for f,n,ws in LN:
    if n or f!=pf: k+=1
    pf=f;par.append(k)
pre_=lambda w:(B.split(w) or (w,''))[0]
suf_=lambda w:(B.split(w) or ('',w))[1]
FE={'zacatek':pre_,'konec':suf_,'slovo':lambda w:w}
def code(xs,K=40):
    c=[x for x,_ in collections.Counter(xs).most_common(K)];d={x:i for i,x in enumerate(c)};return np.array([d.get(x,K) for x in xs])
def mi(a,b):
    A=a.max()+1;Bm=b.max()+1;j=np.bincount(a*Bm+b,minlength=A*Bm).reshape(A,Bm).astype(float);n=j.sum();p=j/n;x=p.sum(1,keepdims=True);y=p.sum(0,keepdims=True);m=p>0;return float((p[m]*np.log2(p[m]/(x@y)[m])).sum())
def shufin(gr):
    key=rg.random(len(gr));o=np.lexsort((key,gr));base=np.argsort(gr,kind='stable');q=np.empty(len(gr),int);q[base]=o;return q
def res(o,N): m=np.mean(N);return o-m,(o-m)/(np.std(N)+1e-12)
def analyse(name,T,R=60):
    # interior words only: drop first and last word of each line
    W=[];pg=[];ln=[];ps=[];pid={}
    for i,((f,n,_),ws) in enumerate(zip(LN,T)):
        for j,w in enumerate(ws[1:-1]): W.append(w);pg.append(pid.setdefault(f,len(pid)));ln.append(i);ps.append(j)
    pg=np.array(pg);ln=np.array(ln);ps=np.array(ps);out={}
    P=[shufin(pg) for _ in range(R)]
    for fn,ff in FE.items():
        c=code([ff(w) for w in W]);row=[]
        for lag in range(1,9):
            i=np.arange(len(W)-lag);i=i[ln[i]==ln[i+lag]];row.append(res(mi(c[i],c[i+lag]),[mi(c[q][i],c[q][i+lag]) for q in P]))
        # same column distance, but the pair lies in neighbouring lines
        ix={(a,b):t for t,(a,b) in enumerate(zip(ln,ps))};pr=[(t,ix[a+1,b+d]) for t,(a,b) in enumerate(zip(ln,ps)) for d in(-2,2) if (a+1,b+d) in ix and par[a]==par[a+1]]
        a=np.array([x for x,_ in pr]);b=np.array([y for _,y in pr]);nb=res(mi(c[a],c[b]),[mi(c[q][a],c[q][b]) for q in P])
        s=ps<8;po=res(mi(ps[s],c[s]),[mi(ps[s],c[q][s]) for q in P])
        out[fn]=(row,nb,po)
        print(f'{name:26} {fn:8} krok 1-8: '+' '.join(f'{x*1000:+.0f}({z:.0f})' for x,z in row)+f' | sousedni radek {nb[0]*1000:+.0f}({nb[1]:.0f}) | poradi v radku {po[0]*1000:+.0f}({po[1]:.0f})',flush=True)
def keys(name,T,R=200):
    # explicit keys, shuffled within page: line-level and paragraph-level
    def run(lab,units):  # units: (page,key,words)
        for fn in('zacatek','konec'):
            K=code([u[1] for u in units],12);pgk={};pp=np.array([pgk.setdefault(u[0],len(pgk)) for u in units]);n=np.array([len(u[2]) for u in units]);c=code([FE[fn](w) for u in units for w in u[2]])
            o=mi(np.repeat(K,n),c);N=[mi(np.repeat(K[shufin(pp)],n),c) for _ in range(R)];x=res(o,N);print(f'{name:18} {lab:34} {fn:8} {x[0]*1000:+.1f} milibitu z={x[1]:.1f} p={(1+sum(v>=o for v in N))/(R+1):.3f} (n={len(units)})',flush=True)
    U=[(LN[i][0],i,T[i]) for i in range(len(T)) if len(T[i])>=5]
    run('konec tehoz radku',[(f,last(w[-1]),w[1:-1]) for f,i,w in U])
    run('konec predchoziho radku',[(f,last(T[i-1][-1]),w[1:-1]) for f,i,w in U if i and par[i]==par[i-1]])
    run('zacatek radku',[(f,g1(w[0]),w[2:-1]) for f,i,w in U if not LN[i][1]])
    q=collections.defaultdict(list)
    for i,p in enumerate(par): q[p].append(i)
    run('zacatek odstavce (p,t,k,f)',[(LN[v[0]][0],g1(T[v[0]][0]),[w for j in v[1:] for w in T[j][1:-1]]) for v in q.values() if LN[v[0]][1] and len(v)>1])
def make(rule,T=6,c=1.0):
    w_,pr,su,un,D,*_=B.build(T,1);X=B.txt;pos=0;out=[];cards=lambda:r.choices(range(T),weights=w_)[0];start=0
    for i,(f,n,ws) in enumerate(LN):
        if rule in('radek','cyklus z klice'): start=r.randrange(T)
        if rule=='odstavec' and (i==0 or par[i]!=par[i-1]): start=r.randrange(T)
        L=[]
        for j in range(len(ws)):
            t0={'radek':start,'odstavec':start,'cyklus z klice':(start+j)%T,'cyklus od zacatku':j%T}.get(rule)
            pick=lambda:t0 if t0 is not None and r.random()<c else cards()
            if pos+2>=len(X): pos=0
            if r.random()<.5: L.append(pr[X[pos],pick()]+su[X[pos+1],pick()]);pos+=2
            else: L.append(un[X[pos],pick()]);pos+=1
        out.append(L)
    return out
if __name__=='__main__':
    MS=[ws for *_,ws in LN]
    analyse('RUKOPIS',MS)
    noq=[[w[1:] if w[0]=='q' and len(w)>1 else w for w in ws] for ws in MS];analyse('RUKOPIS bez q',noq)
    for T in(6,3):
        for rule in('karty','radek','cyklus z klice','cyklus od zacatku','odstavec'):
            for c in((1.0,.3) if rule!='karty' else (1.0,)): analyse(f'{T}t {rule} {int(c*100)}%',make(rule,T,c),25)
    g=B.gen(dict(mod=.5,mod2=.06,far=.25,win=12,mu=7.64),3);analyse('OPISOVANI',g,25)
    print();keys('RUKOPIS',MS)
