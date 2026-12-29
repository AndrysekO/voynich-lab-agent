import sys,difflib
# compare blind decoding with truth
t=''.join(open(sys.argv[1]).read().split());d=open(sys.argv[2]).read().strip();n=min(len(t),len(d),4000)
m=difflib.SequenceMatcher(None,t[:n],d[:n],autojunk=False);print(f'{sys.argv[2]} shoda {100*sum(b.size for b in m.get_matching_blocks() if b.size>=4)/n:.1f}% | {d[:90]}')
