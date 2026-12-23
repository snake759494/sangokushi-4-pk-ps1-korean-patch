import sys,re;sys.path.insert(0,'tools')
import msg,komsg
from collections import Counter
F=msg.load();K=komsg.load_ko();T,m=komsg.table(F,K)
nm={'{1d}':6}
def cells(t):
    t=re.sub(r'\{~[^}]*\}','',t);t=re.sub(r'\{C(\d+)\}',lambda x:'나'*(3 if int(x[1])<20 else 4),t); t=re.sub(r'\{\d+d\}|%s','조조조',t); return sum(1 if ord(c)<128 else 2 for c in t.replace('▼',''))
H=Counter();NL=Counter();bad=[]
for id,l in T.items():
    for k,(p,b,t,ne) in enumerate(l):
        if 20<=id<94: continue
        o=b.split('\n'); n=t.split('/')
        mo=max(cells(x) for x in o); mn=max(cells(x) for x in n); H[mo]+=1; NL[len(o)]+=1
        if (mn>24 and mn>mo) or (len(n)>len(o) and len(n)>3): bad.append((id,k,mn,mo,len(n),len(o),t))
print(sorted(H.items()));print(NL);print(len(bad))
for x in bad: print(*x)
