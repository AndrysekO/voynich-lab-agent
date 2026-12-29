import io,contextlib
from rule import *
def mk2(kind,T,p=0,reset=True,seed=1):
    rr=random.Random(seed);w_,pr,su,un,D,*_=B.build(T,1);X=B.txt;pos=0;out=[];t=0;prev='e';dcd=[];src=[]
    cards=lambda:rr.choices(range(T),weights=w_)[0]
    mp={c:cards() for c in 'abcdefghijklmnopqrstuvwxyz'}
    for i,(f,n,ws) in enumerate(LN):
        if reset: t=cards();prev='e'
        L=[]
        for j in range(len(ws)):
            if pos+2>=len(X): pos=0
            if kind=='setrvacnost' and rr.random()>=p: t=cards()
            if kind=='pismeno': t=mp[prev]
            two=rr.random()<.5
            if two: w=pr[X[pos],t]+su[X[pos+1],t];g=X[pos:pos+2]
            else: w=un[X[pos],t];g=X[pos]
            pos+=len(g);prev=g[-1];L.append(w);src.append(g);dcd.append(D(w))
        out.append(L)
    return out,src==dcd
def prof(T,R=30,only=('zacatek','konec')):
    W=[];pg=[];ln=[];ps=[];pid={}
    for i,((f,n,_),ws) in enumerate(zip(LN,T)):
        for j,w in enumerate(ws[1:-1]): W.append(w);pg.append(pid.setdefault(f,len(pid)));ln.append(i);ps.append(j)
    pg=np.array(pg);ln=np.array(ln);ps=np.array(ps);P=[shufin(pg) for _ in range(R)];o={}
    for fn in only:
        c=code([FE[fn](w) for w in W]);v=[];s=[]
        for lag in range(1,7):
            i=np.arange(len(W)-lag);i=i[ln[i]==ln[i+lag]];a=res(mi(c[i],c[i+lag]),[mi(c[q][i],c[q][i+lag]) for q in P]);v.append(1000*a[0]);s.append(1000*a[0]/a[1] if a[1] else 0)
        # across the line break: last interior word -> first interior word of next line (true distance 3); and same-size in-line lag 3
        st={};en={}
        for k,l in enumerate(ln): st.setdefault(l,k);en[l]=k
        pr=[(en[l],st[l+1]) for l in en if l+1 in st and par[l]==par[l+1]];a=np.array([x for x,_ in pr]);b=np.array([y for _,y in pr]);z=res(mi(c[a],c[b]),[mi(c[q][a],c[q][b]) for q in P])
        i=np.arange(len(W)-3);i=i[ln[i]==ln[i+3]];sub=[]
        for _ in range(8): u=rg.choice(i,len(a),replace=False);sub.append(mi(c[u],c[u+3])-np.mean([mi(c[q][u],c[q][u+3]) for q in P[:12]]))
        o[fn]=(v,s,1000*z[0],z[1],1000*np.mean(sub),mi(ps[ps<8],c[ps<8])*1000)
    return o
def show(n,o):
    for fn,(v,s,x,z,sb,po) in o.items(): print(f'{n:34} {fn:8}',' '.join(f'{a:+5.0f}' for a in v),f'| pres konec radku {x:+.0f} (z={z:.1f}), v radku na stejnou vzdalenost {sb:+.0f}',flush=True)
MS=[ws for *_,ws in LN];noq=[[w[1:] if w[0]=='q' and len(w)>1 else w for w in ws] for ws in MS]
