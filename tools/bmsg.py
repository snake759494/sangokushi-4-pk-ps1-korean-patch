# 메시지 조립 + 사전 압축. build(enc) → ({섹션:bytes}, 사전 [(코드,펼친바이트)])
import re,struct,sys,heapq
sys.path.insert(0,'tools')
import msg,komsg
from wrap import wid
from collections import Counter,defaultdict
TOK=re.compile(r'\{[^}]*\}|.',re.S)
def cells(t):
    t=re.sub(r'\{~[^}]*\}','',t); t=re.sub(r'\{\d+d\}|%s','조조조',t); return sum(1 if ord(c)<128 else 2 for c in t)
def center(t):
    if t[0]!='^': return t
    return '/'.join((' '*max(0,(30-cells(l))//2)+l) if l else '' for l in t[1:].split('/'))
def assemble(E):
    """섹션별 [(메시지번호, [항목…])] ; 항목: bytes(장벽) 또는 ('t',단위)"""
    F=msg.load();K=komsg.load_ko();T,miss=komsg.table(F,K)
    out={i:{} for i in F}
    for id,l in T.items():
        items=[]
        for k,(p,b,t,ne) in enumerate(l):
            if p: items.append(p)
            if id in range(20,94) and (id,k) not in K: t=''      # 어미류: 한글판에서 쓰지 않음
            if t[:1]=='^' and 25000<=id<25100: t=center(t)
            t=E.josa(t)
            for x in TOK.findall(t):
                if x[0]=='{':
                    if x[1]=='C': items.append(b'\1C'+struct.pack('<H',int(x[2:-1])))
                    elif x[1]=='~': items.append(bytes.fromhex(x[2:-1]))
                    else: items.append(bytes([2,int(x[1:-2]),0x64]))
                elif x=='/': items.append(b'\n')
                elif 0xe000<=ord(x)<0xe010: items.append(('t',(0x8740+ord(x)-0xe000).to_bytes(2,'big')))
                else: items.append(('t',E.ch(x)))
            if not ne: items.append(b'\5\5\5')
        out[id//1000][id%1000]=items
    return out
def bpe(out,maxlen=24):
    # 단위열(장벽=None)로 이어붙임
    seqs=[]; lit=set()
    for s in out:
        for m in out[s]:
            cur=[]
            for x in out[s][m]:
                if isinstance(x,tuple): cur.append(x[1]); lit|=set(x[1]) if len(x[1])==1 else set()
                else:
                    if cur: seqs.append(cur)
                    cur=[]
            if cur: seqs.append(cur)
    codes=[c for c in list(range(0xa0,0xe0))+[0xfd,0xfe,0xff]+list(range(0x21,0x80)) if c not in lit]
    w=Counter(map(tuple,seqs)); S=[list(k) for k in w]; W=[w[tuple(k)] for k in S]
    cost=lambda u: 1 if isinstance(u,int) else len(u)
    exp={}; flat=lambda u: exp[u] if isinstance(u,int) else u
    D=[];c1=Counter();c2=Counter();where=defaultdict(set)
    def cnt(i,sg):
        q=S[i];n=W[i]*sg;prev=None;f=isinstance
        for k,u in enumerate(q):
            if not f(u,int) and len(u)==2: c1[u]+=n
            if sg>0: where[u].add(i)
            if k:
                t=(q[k-1],u)
                if prev==t: prev=None
                else: c2[t]+=n;prev=t
    for i in range(len(S)): cnt(i,1)
    while codes:
        best=(0,None)
        for u,n in c1.items():
            if n-5>best[0]: best=(n-5,(u,))
        for (a,b),n in c2.items():
            if n*3<=best[0]: continue
            f=len(flat(a))+len(flat(b))
            if f>maxlen: continue
            g=n*(cost(a)+cost(b)-1)-f-3
            if g>best[0]: best=(g,(a,b))
        if not best[1]: break
        c=codes.pop(0); p=best[1]; exp[c]=b''.join(flat(u) for u in p); D.append(c);L=len(p)
        for i in (where[p[0]]&where[p[1]] if L==2 else set(where[p[0]])):
            q=S[i]; k=0;r=[]
            while k<len(q):
                if tuple(q[k:k+L])==p: r.append(c);k+=L
                else: r.append(q[k]);k+=1
            if len(r)!=len(q) or L==1: cnt(i,-1); S[i]=r; cnt(i,1)
    return {c:exp[c] for c in D}
IX={}
def encode(units,D):
    """펼친 바이트열 기준 최적(DP) 부호화"""
    s=b''.join(units); st=set();o=0
    for u in units: st.add(o);o+=len(u)
    st.add(o); INF=1e9; best=[INF]*(o+1);best[o]=0;ch=[None]*(o+1)
    P=sorted(st); ix=IX.get(id(D))
    if ix is None:
        ix=IX[id(D)]=defaultdict(list)
        for c,e in D.items(): ix[e[:2]].append((c,e))
    for a in reversed(P[:-1]):
        n=2 if s[a]>=0x80 else 1
        best[a]=n+best[a+n];ch[a]=(s[a:a+n],a+n)
        for c,e in ix.get(s[a:a+2],()):
            if s.startswith(e,a) and a+len(e) in st and best[a+len(e)]+1<best[a]: best[a]=1+best[a+len(e)];ch[a]=(bytes([c]),a+len(e))
    r=b'';a=0
    while a<o: r+=ch[a][0];a=ch[a][1]
    return r
def build(E):
    out=assemble(E); D=bpe(out); R={}; memo={}
    for s,ms in out.items():
        n=max(ms)+1; body=b'';of=[];seen={}
        for m in range(n):
            b=b'';cur=[]
            def fl():
                nonlocal cur
                if cur:
                    k=tuple(cur)
                    if k not in memo: memo[k]=encode(cur,D)
                    cur=[]; return memo[k]
                return b''
            for x in ms[m]:
                if isinstance(x,tuple): cur.append(x[1])
                else: b+=fl()+x
            b+=fl()
            if b not in seen: seen[b]=n*2+len(body);body+=b
            of.append(seen[b])
        R[s]=struct.pack('<%dH'%n,*of)+body
    return R,D
if __name__=='__main__':
    from kenc import Enc
    E=Enc(open('orig/SLPS_009.79','rb').read()); R,D=build(E)
    print({k:len(v) for k,v in R.items()}); print(len(D),sum(len(v)+1 for v in D.values()),sum((len(v)+2047)//2048 for v in R.values()))
    inv={v:k for k,v in E.map.items()}
    def dec(b):
        r='';i=0
        while i<len(b):
            if b[i]>=0x80: r+=inv.get(b[i]<<8|b[i+1],'?');i+=2
            else: r+=chr(b[i]);i+=1
        return r
    print([dec(v) for v in D.values()])
