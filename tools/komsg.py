# 한국어 MSG 조립: load_ko() → {(id,seg):번역}, build(F,enc) → {섹션:bytes}
import sys,re,glob
sys.path.insert(0,'tools')
import msg,segs
def load_ko():
    K={}
    for f in sorted(glob.glob('text/ko/m*.txt')):
        id=None
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\n')
            if not l: continue
            if l[0]=='#' and l[1:].isdigit(): id=int(l[1:]);continue
            k,t=l.split('|',1)
            if (id,int(k)) in K and K[id,int(k)]!=t: print('중복',id,k)
            K[id,int(k)]=t
    for l in open('text/ko/zfix.txt',encoding='utf8'):
        a,b,t=l.rstrip('\n').split('|',2); K[int(a),int(b)]=t
    return K
def cells(t):
    t=re.sub(r'\{~[^}]*\}','',t);t=re.sub(r'\{C(\d+)\}',lambda x:'나'*(3 if int(x[1])<20 else 4),t); t=re.sub(r'\{\d+d\}|%s','조조조',t); return sum(1 if ord(c)<128 else 2 for c in t.replace('▼',''))
WIN=set(map(int,open('text/ko/win.lst').read().split()))|set(range(24000,24169))   # 하단 창(28칸×2줄)으로 나가는 번호
def rewrap(id,b,t):
    '끝줄에 의존명사만 남지 않게 앞줄 마지막 낱말을 내림'
    t=_rewrap(id,b,t)
    if t[:1]=='^' or '▼' in t or id in(17016,17020): return t
    L=t.split('/')
    for i in range(len(L)-1,0,-1):
        if re.match(r'(것(입니다|이다|이오|인가|을|은|이)|수(는|도)? (없|있)|바입니다|듯합|못했)',L[i]) and ' ' in L[i-1]:
            h,w=L[i-1].rsplit(' ',1)
            if h.strip() and re.search('[가-힣]',w) and cells(w+' '+L[i])<=24 and cells(h)>=6: L[i-1]=h; L[i]=w+' '+L[i]
    if len(L)>2 and id not in WIN and not L[-2].rstrip()[-1:] in '.!?…,' and cells(L[-1])<=11 and cells(L[-2])<=14 and cells(L[-2]+' '+L[-1])<=(20 if '{C' in L[-2]+L[-1] else 23): L[-2:]=[L[-2]+' '+L[-1]]
    return '/'.join(L)
def _rewrap(id,b,t):
    'def: 원문보다 넓은(>24칸) 줄을 3줄 이내로 다시 나눔'
    if t[:1]=='^' or '▼' in t or '\n' not in b or id in(17016,17020): return t
    bw=max(cells(x) for x in b.split('\n')); win=id in WIN or (b.count('\n')<2 and bw>24)
    W=28 if win else max(24,bw)
    if max(cells(x) for x in t.split('/'))<=W: return t
    L=['']
    for x in t.rstrip('/').replace('/',' ').split(' '):
        if L[-1] and cells(L[-1]+' '+x)<=W: L[-1]+=' '+x
        elif L==['']: L=[x]
        else: L.append(x)
    return '/'.join(L) if len(L)<=(2 if win else max(3,b.count('\n')+1)) and max(map(cells,L))<=W else t
strip=lambda b: re.sub(r'\{[^}]*\}','',b).strip()
def table(F,K):
    """세그먼트별 (접두바이트, 원문, 번역|None, noend)"""
    R=segs.split(F); by={}
    for id,ss in R:
        for k,(p,b,ne) in enumerate(ss):
            if b and (id,k) in K: by.setdefault(b,K[id,k])
    out={};miss=[]
    for id,ss in R:
        l=[]
        for k,(p,b,ne) in enumerate(ss):
            t='' if b=='' else K.get((id,k))      # 원문이 빈 자리는 비워 둠(조건 불일치 시 무언)
            if t is None: t=by.get(b)
            if t is None:
                t=b.replace('\n','/')
                if re.search('[぀-鿿]',b): miss.append((id,k,b))
            l.append((p,b,rewrap(id,b,t) if id>93 else t,ne))
        out[id]=l
    return out,miss
if __name__=='__main__':
    F=msg.load();K=load_ko();T,m=table(F,K)
    ids=set((i,k) for i in T for k in range(len(T[i])))
    print('불필요',[x for x in K if x not in ids])
    print('누락',len(m)); 
    for x in m[:60]: print(x[0],x[1],repr(x[2]))
    # 토큰 비교
    tk=lambda s: sorted(x for x in re.findall(r'\{[^}]*\}|%s',s) if not x.startswith('{C'))
    n=0
    for i,l in T.items():
        for k,(p,b,t,ne) in enumerate(l):
            if t and set(tk(b))!=set(tk(t)) :
                n+=1
                if n<80: print('토큰',i,k,repr(b),'=>',t)
    print(n)
    sz={}
    for i,l in T.items():
        s=2
        for p,b,t,ne in l:
            s+=len(p)+3
            for x in re.findall(r'\{[^}]*\}|.',t):
                s+= 4 if x[:2]=='{C' else (len(x)-3)//2 if x[:2]=='{~' else 3 if x[0]=='{' else 1 if ord(x)<128 else 2
        sz[i//1000]=sz.get(i//1000,0)+s
    print(sz, {i:len(d) for i,d in F.items()})
