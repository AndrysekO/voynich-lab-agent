import re,random,collections,math,sys,numpy as np
from em3b import latin,voy,ciph,lm,em
V=set('aeiouy')
def sylw(w,lang):
    if lang=='de': w=w.replace('sch','S').replace('ch','C').replace('ph','F').replace('th','T')
    else: w=w.replace('ch','C').replace('ph','F').replace('th','T')
    parts=re.findall(r'[^aeiouy]*[aeiouy]+|[^aeiouy]+$',w)
    if not parts: return [w]
    out=[];onset=''
    nuc=[];cons=[]
    toks=re.findall(r'[aeiouy]+|[^aeiouy]+',w)
    if len([t for t in toks if t[0] in V])==0: return [restore(w)]
    syl=[];cur=''
    for i,t in enumerate(toks):
        if t[0] in V: cur+=t
        else:
            if not cur and not syl: cur=t;continue   # leading
            if i==len(toks)-1: cur+=t;continue       # trailing
            if len(t)==1: syl.append(cur);cur=t
            elif t[-2] in 'bcdgptCFTk' and t[-1] in 'lr': syl.append(cur+t[:-2]);cur=t[-2:]
            else: syl.append(cur+t[:-1]);cur=t[-1]
    syl.append(cur);return [restore(s) for s in syl if s]
def restore(s): return s.replace('S','sch').replace('C','ch').replace('F','ph').replace('T','th')
def syls(words,lang,mark=False):
    o=[]
    for w in words:
        o+=sylw(w,lang)
        if mark: o.append('#')
    return o
