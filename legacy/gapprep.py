import syl
from syl import *
lang={}
for l in open(B.F,encoding='utf-8',errors='replace'):
    h=re.match(r'<(f\w+)>\s+<!(.*)>',l)
    if h: lang[h[1]]=dict(re.findall(r'\$(\w)=(\w)',h[2])).get('L')
def dump(name,out,src=None,mc=3):
    c=collections.Counter(out);ty={}
    for w in out:
        if c[w]>=mc: ty.setdefault(w,len(ty))
    with open(f'gp/{name}.tok','w') as f:
        f.write(f'{len(ty)} {len(out)}\n')
        for w in ty: x=B.split(w);f.write(f"{w} {x[0] if x else '-'} {x[1] if x else '-'}\n")
        f.write(' '.join(str(ty.get(w,-1)) for w in out)+'\n')
    if src: open(f'gp/{name}.truth','w').write(''.join(s if c[w]>=mc else '.' for w,s in zip(out,src)))
    print(name,'slov',len(out),'ruznych',len(c),'pouzito typu',len(ty),'mezer %.0f%%'%(100*sum(c[w]<mc for w in out)/len(out)))
def ctl(name,g,text,T,join,n=5000,mc=3):
    syl.X=text;syl.A=collections.Counter(text);syl.LET[:]=[x for x,_ in syl.A.most_common()];syl.CON[:]=[x for x in syl.LET if x not in VOW];syl.VO[:]=[x for x in syl.LET if x in VOW]
    rr=random.Random(9);w_,pr,su,un,D=syl.build(T,1);i=0;out=[];src=[];cards=lambda:rr.choices(range(T),weights=w_)[0];fv=cards()
    while len(out)<n and i+2<len(text):
        if rr.random()>.85: fv=cards()
        t=lambda:fv if rr.random()<.55 else cards()
        two=text[i] in syl.CON and text[i+1] in syl.VO
        if two: w=pr[text[i],t()]+su[text[i+1],t()];g_=text[i:i+2]
        else: w=un[text[i],t()];g_=text[i]
        i+=len(g_)
        if out and rr.random()<join: out[-1]+=w;src[-1]+=g_
        else: out.append(w);src.append(g_)
    dump(name,out,src,mc)
t=open('hs/it.lm').read();c=collections.Counter(t);t=''.join(x for x in t if c[x]>=max(20,len(t)*.0007));n=9600;b=len(t)//2-n//2;h=t[b:b+n];open('gp/it.lm','w').write(t[:b]+t[b+n:])
for T,j in((3,.1),(6,0),(6,.1)): ctl(f'it{T}_{int(j*100)}','it',h,T,j)
la=B.txt[:16000];la=''.join(x for x in la if x not in 'kwz')
for T,j in((3,.1),(6,.1)): ctl(f'la{T}_{int(j*100)}','la',la,T,j,8000)
for s in 'AB': dump('voy'+s,[w for (f,_,_),ws in zip(CL,MS) if lang.get(f)==s for w in ws][:8000])
dump('gib',[w for a,(f,n,_) in zip(B.gen(dict(mod=.5,mod2=.06,far=.25,win=12,mu=7.64),3),B.lines) if not n for w in a][:8000])
