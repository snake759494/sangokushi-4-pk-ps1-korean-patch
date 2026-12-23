import sys,re;sys.path.insert(0,'tools')
import msg,komsg
F=msg.load();K=komsg.load_ko();T,m=komsg.table(F,K)
W=lambda s:sum(1 if ord(c)<128 else 2 for c in s)
def exp(t,ko,d=0):
    """가장 긴 조각으로 펼침"""
    def f(x):
        n=int(x[1]); v=[(a[2] if ko else a[1]) for a in T.get(n,[])]
        v=[exp(re.sub(r'\{~[^}]*\}|<[^>]*>','',q),ko,d+1) for q in v] if d<4 else []
        return max(v,key=W,default='') if v else '나나나'
    return re.sub(r'\{C(\d+)\}',f,t)
def cells(t,ko):
    t=re.sub(r'\{~[^}]*\}','',exp(t,ko)); t=re.sub(r'\{\d+d\}|%s','조조조',t)
    return W(t.replace('▼',''))
B=[]
for id,l in T.items():
    for k,(p,b,t,ne) in enumerate(l):
        if 20<=id<94: continue
        L=[(cells(x,1),x) for x in t.split('/')]; mo=max(cells(x,0) for x in re.split('\n',b))
        mn=max(L)[0]
        if mn>24 and mn>mo or mn>26: B.append((id,k,mn,mo,t))
if __name__=='__main__':
    print(len(B))
    for b in B: print(*b)
    print({n:[a[2] for a in T[n]] for n in(64,3,5) if n in T})
    print('-----')
    n=0
    for id,l in T.items():
        for k,(p,b,t,ne) in enumerate(l):
            if 20<=id<94 or 25000<=id<26000: continue
            f=lambda s,ko,sp: max(W(re.sub(r'\{\d+d\}|%s','조조조',re.sub(r'\{~[^}]*\}','',x)).replace('▼','')) for x in re.split(sp,exp(s,ko)))
            a=f(t,1,'/');o=f(b,0,'\n')
            if a>24 and o<=24 and '{C1' !=t[:3] : n+=1;print(id,k,a,o,t)
    print(n)
