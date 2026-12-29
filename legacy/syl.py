import io,contextlib
import rule2base as Q
from rule2base import *
CL=[];cp=[]
for (f,n,ws),p in zip(Q.LN,Q.par):
    if n: continue
    w=list(ws)
    if w[0][0] in 'ydst' and g1(w[0])!='sh' and len(w[0])>1: w[0]=w[0][1:]
    if w[-1][-1]=='m' and len(w[-1])>1: w[-1]=w[-1][:-1]
    CL.append((f,0,w));cp.append(p)
Q.LN=CL;Q.par=cp;MS=[w for *_,w in CL];flat=[w for l in MS for w in l]
VOW='aeiouy';X=B.txt;A=B.A if hasattr(B,'A') else collections.Counter(X);LET=[c for c in B.let];CON=[c for c in LET if c not in VOW];VO=[c for c in LET if c in VOW]
Pc=collections.Counter();Sc=collections.Counter();VC=collections.Counter(flat)
for w in flat:
    x=B.split(w)
    if x: Pc[x[0]]+=1;Sc[x[1]]+=1
def build(T,syl):
    w=[1/(t+1) for t in range(T)] if T!=6 else [5,2,2,2,1,1]
    cell=lambda L:sorted(((A[c]*w[t],c,t) for c in L for t in range(T)),reverse=True)
    pc,sc,uc=cell(CON if syl else LET),cell(VO if syl else LET),cell(LET)
    pl=[p for p,_ in Pc.most_common()]
    pl=pl[:len(pc)]
    sl=[s for s,_ in Sc.most_common() if all(B.split(p+s)==(p,s) for p in pl)][:len(sc)]
    if len(pl)<len(pc): 
        pr={};base=sorted([x for x in pc if x[2]==0]+[x for x in pc if x[2]][:len(pl)-len(CON if syl else LET)],reverse=True)
        d={(c,t):pl[i] for i,(_,c,t) in enumerate(base)};pr={(c,t):d.get((c,t),d[c,0]) for _,c,t in pc}
    else: pr={(c,t):pl[i] for i,(_,c,t) in enumerate(pc)}
    su={(c,t):sl[i] for i,(_,c,t) in enumerate(sc)};comb={p+s for p in pl for s in sl}
    ul=[x for x,_ in VC.most_common() if x not in comb][:len(uc)];un={(c,t):ul[i] for i,(_,c,t) in enumerate(uc)}
    du={v:c for (c,t),v in un.items()};dp={v:c for (c,t),v in pr.items()};ds={v:c for (c,t),v in su.items()}
    D=lambda x:du[x] if x in du else dp[B.split(x)[0]]+ds[B.split(x)[1]]
    return w,pr,su,un,D
def enc(T,syl,fav,join=0,seed=1):
    rr=random.Random(seed);w_,pr,su,un,D=build(T,syl);i=0;out=[];ok=True;cards=lambda:rr.choices(range(T),weights=w_)[0]
    for f,_,ws in CL:
        L=[];fv=cards();
        while len(L)<len(ws):
            if fav and rr.random()>.85: fv=cards()
            t=lambda:fv if fav and rr.random()<.55 else cards()
            if i+3>=len(X): i=0
            two=(X[i] in CON and X[i+1] in VO) if syl else rr.random()<.5
            if two: w=pr[X[i],t()]+su[X[i+1],t()];g=X[i:i+2]
            else: w=un[X[i],t()];g=X[i]
            i+=len(g);ok&=D(w)==g
            if L and join and rr.random()<join: L[-1]+=w
            else: L.append(w)
        out.append(L)
    return out,ok
def coup(T_):
    W=[(f,w) for (f,_,_),l in zip(CL,T_) for w in [l]];a=[];b=[];pg=[];d={}
    for f,l in W:
        for u,v in zip(l[1:-1],l[2:-1]): a.append(last(u));b.append(g1(v));pg.append(d.setdefault(f,len(d)))
    a=code(a);b=code(b);pg=np.array(pg);return 1000*res(mi(a,b),[mi(a,b[shufin(pg)]) for _ in range(25)])[0]
def row(n,T_,ok=''):
    fl=[w for l in T_ for w in l];c=collections.Counter(fl);h=B.ent(fl)[1];o=B.order(fl);p=prof(T_,12)
    print(f"{n:34} ruznych {len(c)} 1x {sum(v==1 for v in c.values())} delka {sum(map(len,fl))/len(fl):.2f} h2 {h:.2f} 2x {o[0]} 3x {o[1]} podob {o[2]} shluk {B.topic(fl):.2f} vazba {coup(T_):.0f} | zac {[round(x) for x in p['zacatek'][0][:4]]} kon {[round(x) for x in p['konec'][0][:4]]} {ok}",flush=True)
if __name__=='__main__':
    print('radku',len(CL),'slov',len(flat),'souhlasek',len(CON),'samohlasek',len(VO));row('RUKOPIS cisteny',MS)
    row('OPISOVANI',(lambda g:[a for a,(f,n,_) in zip(g,B.lines) if not n])(B.gen(dict(mod=.5,mod2=.06,far=.25,win=12,mu=7.64),3)))
    for n,a in(('nahodne deleni, 3 t, karty',(3,0,0)),('nahodne deleni, 6 t, karty',(6,0,0)),('slabiky, 3 t, karty',(3,1,0)),('slabiky, 3 t, oblibena',(3,1,1)),('slabiky, 3 t, obl., spojeno 10%',(3,1,1,.1)),('slabiky, 6 t, oblibena',(6,1,1)),('slabiky, 6 t, obl., spojeno 10%',(6,1,1,.1)),('nahodne deleni, 6 t, oblibena',(6,0,1))): T_,ok=enc(*a);row(n,T_,ok)
    for T in(1,2,3,6):
        cap=len(CON)*T*len(VO)*T+len(LET)*T;print('strop slov',T,cap,'nejcastejsich tolik slov kryje rukopis z %.0f%%'%(100*sum(v for _,v in VC.most_common(cap))/len(flat)), 'pripon',len(VO)*T,'kryje %.0f%%'%(100*sum(v for _,v in Sc.most_common(len(VO)*T))/sum(Sc.values())),'predpon',len(CON)*T,'kryje %.0f%%'%(100*sum(v for _,v in Pc.most_common(len(CON)*T))/sum(Pc.values())))
    print('slov aspon 2x',sum(v>=2 for v in VC.values()),'aspon 3x',sum(v>=3 for v in VC.values()))
