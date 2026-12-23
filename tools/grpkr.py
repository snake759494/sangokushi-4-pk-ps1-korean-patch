# 그림 글자 한글화 → build/files/…
import sys,os,struct,random
sys.path.insert(0,'tools')
from tim import *
from PIL import ImageDraw,ImageFont
import numpy as np
random.seed(4)
G11=ImageFont.truetype('fonts/Galmuri11.ttf',12)
def glyph(t,ft=G11,fm='1',pad=4):
    b=ft.getbbox(t); im=Image.new('L',(b[2]+pad*2,b[3]+pad*2+4)); d=ImageDraw.Draw(im); d.fontmode=fm; d.text((pad,pad),t,font=ft,fill=255)
    return np.array(im.crop(im.getbbox()))>127
def han(t,gap=1,ft=G11):
    """글자별 11×11 칸에 맞춘 비트맵"""
    out=[]
    for c in t:
        im=Image.new('1',(12,14)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,0),c,font=ft,fill=1); out.append(np.array(im)[1:13,0:11])
    r=out[0]
    for o in out[1:]: r=np.hstack([r,np.zeros((12,gap),bool),o])
    ys=np.where(r.any(1))[0]; return r[ys[0]:ys[-1]+1]
def tight(t,W):
    """글자 여백을 잘라 W픽셀 안에 붙여 씀(높이 맞춤 유지)"""
    L=[]
    for c in t:
        g=han2(c); xs=np.where(g.any(0))[0]; L.append(g[:,xs[0]:xs[-1]+1])
    gap=max(1,min(2,W-sum(x.shape[1] for x in L))); r=np.hstack([L[0],np.zeros((12,gap),bool),L[1]]); ys=np.where(r.any(1))[0]; return r[ys[0]:ys[-1]+1]
def han2(c):
    im=Image.new('1',(12,14)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,0),c,font=G11,fill=1); return np.array(im)[1:13]
def wr(d,t,a):
    a=a.astype('u1').reshape(-1)
    if t['bpp']==4: a=a[0::2]|a[1::2]<<4
    d[t['px']:t['px']+len(a)]=a.tobytes()
def fill(a,m,noisy=False,vert=False):
    """마스크를 같은 행(또는 열)의 가까운 바탕으로 메움"""
    if vert: return fill(a.T,m.T,noisy).T
    o=a.copy(); H,W=a.shape[:2]
    for y in range(H):
        ok=[x for x in range(W) if not m[y,x]]
        for x in np.where(m[y])[0]:
            if not ok: o[y,x]=o[y-1,x]; continue
            c=sorted(ok,key=lambda k:(abs(k-x)+(0 if (k-x)%2==0 else 1.5)))
            o[y,x]=a[y,random.choice(c[:6]) if noisy else c[0]]
    return o
def put(a,g,x,y,v):
    h,w=g.shape
    for j in range(h):
        for i in range(w):
            if g[j,i] and 0<=y+j<a.shape[0] and 0<=x+i<a.shape[1]: a[y+j,x+i]=v
def bbox(m):
    y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]
    return (int(x[0]),int(y[0]),int(x[-1]-x[0]+1),int(y[-1]-y[0]+1)) if len(x) else None
LOG=[]
def fit(g,bb,w,h):
    """원본 글자 영역 bb의 중심에 g를 놓을 좌표"""
    gh,gw=g.shape; gx=int(np.ceil(bb[0]+(bb[2]-gw)/2-.01)); gy=int(np.floor(bb[1]+(bb[3]-gh)/2+.01))
    return max(0,min(w-gw,gx)),max(0,min(h-gh,gy))
def tag(a,P,t,box,noisy=False,dark=None,gap=None,shadow=None,cls=None):
    """a의 box(x,y,w,h) 안 어두운 글자를 지우고 t를 가운데 씀"""
    x,y,w,h=box; s=a[y:y+h,x:x+w].copy(); lum=P[s].astype(int)
    if dark is None: dark=DK(P,s[2:-2,2:-2])
    m=(abs(lum-np.array(dark)).sum(2)<12)
    if shadow is not None: m|=(abs(lum-np.array(shadow)).sum(2)<12)
    m[0]=m[-1]=False; m[:,0]=m[:,-1]=False
    if w>24: m[:2]=m[-2:]=False
    v=np.bincount(s[abs(lum-np.array(dark)).sum(2)<12],minlength=256).argmax()
    ob=abs(lum-np.array(dark)).sum(2)<12; e=1 if h<16 else 2; ob[:e]=ob[h-e:]=False; ob[:,:1]=ob[:,-1:]=False; ob=bbox(ob)
    if cls is not None: s[m]=np.where(cls[m]==255,s[m],cls[m]); m=m&(cls==255)
    if w<=32 and not noisy:   # 테두리 열은 바탕으로 쓰지 않음
        k=2 if w>24 else 1; q=fill(s[:,k:w-2],m[:,k:w-2]); e=m.copy(); e[:,k:w-2]=False; s[:,k:w-2]=q; s=fill(s,e)
    else: s=fill(s,m,noisy)
    n=len(t)
    if gap is None: gap={24:1,32:3,40:4,48:6,56:9,64:12}.get(w,2)
    g=tight(t,22) if w==24 and n==2 else han(t,gap); gx=1+(22-g.shape[1])//2 if w==24 and n==2 else (w-g.shape[1]+(0 if w<=24 else 1))//2; gy=(h-g.shape[0])//2
    if n==2 and w!=24 and ob and ob[2]>=20:   # 글자 사이를 원본 폭에 맞춤
        g=han(t,max(1,gap+max(-3,min(3,ob[2]-g.shape[1]))))
    if ob and ob[3]>=7: gx,gy=fit(g,ob,w,h)
    LOG.append((t,box,ob,(gx,gy,g.shape[1],g.shape[0])))
    if shadow is not None:
        sv=np.bincount(a[y:y+h,x:x+w][abs(lum-np.array(shadow)).sum(2)<12],minlength=256).argmax(); put(s,g,gx+1,gy+1,sv)
    put(s,g,gx,gy,v); a[y:y+h,x:x+w]=s
SK='외교 정보 인재 제조 작적 구호 유언 방화 첩보 보병 기병 궁병 해전 화계 낙석 내분 천변 풍변 혼란 연환 낙뢰 수복 욕설 허보'.split()
def save(f,d):
    p='build/files/'+f; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d); assert len(d)==os.path.getsize('orig/'+f)
def load(f): d=bytearray(open('orig/'+f,'rb').read()); return d,scan(d)
def main():
    d,T=load('GRP/MAIN.TIM')
    N={}
    N.update(zip(range(9,33),SK))
    N.update(zip(range(33,138),'''이름 보병 기병 궁병 해전 천변 풍변 신분 충성 사관 나이 통솔 무력 지력 정치 매력 건강 체력 통솔 무력 지력 정치 매력 충성 민충 개발 치수 상업 기술 훈련 사기 현역 포로 재야 인구 금 군량 병사 훈련 사기 개발 치수 상업 기술 민충 무장 군마 노 강노 연노 충차 발석 소재 소재 도시 금 군량 인구 태수 적대 소재 동맹 군주 보 기 궁 해 행동 내정 이름 대장 부장 병과 병사 훈련 사기 소재 소재 소재 소재 소재 소재 소재 소재 소재 소재 소재 결정 판매 구매 군 태 사 시 금 군량 상성 야망 용맹 수명 의리 냉정 주전 이름 얼굴'''.split()))
    N.update(zip(range(138,247),'''군사 인사 외교 내정 상인 정보 계략 조언 지도 이동 등용 원조 거병 소문 군주 정보 이동 수송 전쟁 징병 훈련 제조 밀정 방랑 수색 등용 포상 구휼 위임 임명 처분 동맹 공동 예물 권고 파기 포로 요청 판매 구매 노 강노 군마 매복 작적 구호 유언 방화 첩보 조언 방문 황충 역병 풍작 흉작 홍수 태풍 군사 내정 양쪽 민중 영지 병사 본국 속국 석방 참수 군사 시중 장군 태수 담당 강경 간청 정중 매혹 직할 해임 해고 몰수 개발 치수 상업 기술 채용 각하 평정 속도 영상 음향 전쟁 저장 로드 종료 도시 무장 사건 보물 보고 승낙 거부 조건 금 군량 연노 충차 발석 무기 편집'''.split()))
    assert len(N)==238 and max(N)==246,(len(N),max(N))
    G={}
    for i in N: G.setdefault((T[i]['w'],T[i]['h'],bytes(d[T[i]['clut'][0]:T[i]['clut'][0]+32])),[]).append(i)
    CL={}
    for k,v in G.items():
        if len(v)<8: continue
        A=np.stack([idx(d,T[i]) for i in v]).copy();P=pal(d,T[v[0]]);D=DK(P,A[0][2:-2,2:-2]); nd=abs(P[A].astype(int)-D.astype(int)).sum(3)>=12; m=np.full(A.shape[1:],255,'u1')
        for y in range(m.shape[0]):
            for x in range(m.shape[1]):
                q=A[:,y,x][nd[:,y,x]]
                if len(q): m[y,x]=np.bincount(q).argmax()
        for i in v: CL[i]=m
    for i,t in N.items():
        a=idx(d,T[i]).copy();P=pal(d,T[i])
        if i in(39,106,107,108): tag(a,P,t,(0,0,T[i]['w'],T[i]['h']),dark=(0xb0,0xd0,0xe0),shadow=(0x10,0x10,0x30))
        else: tag(a,P,t,(0,0,T[i]['w'],T[i]['h']),cls=CL.get(i))
        wr(d,T[i],a)
    # 年 月
    a=idx(d,T[6]).copy();P=pal(d,T[6]); b=a[1:15].copy(); m=P[b].astype(int).sum(2)<60; m[:,:20]=m[:,70:]=False; m[:,40:55]=False; b=fill(b,m,True); a[1:15]=b; v=int(np.bincount(idx(d,T[6])[3:12,28:36][P[idx(d,T[6])[3:12,28:36]].astype(int).sum(2)<60]).argmax())
    o6=P[idx(d,T[6])].astype(int).sum(2)<60
    for c,x0,x1 in(('년',22,40),('월',55,71)):
        q=o6[2:15,x0:x1]; bb=bbox(q); g=han2(c); gb=bbox(g); g=g[gb[1]:gb[1]+gb[3],gb[0]:gb[0]+gb[2]]; gx,gy=bb[0],fit(g,bb,x1-x0,14)[1]; put(a,g,x0+gx,2+gy,v)   # 숫자에 닿지 않게 왼쪽 끝을 맞춤
        LOG.append((c,(x0,2,x1-x0,13),bb,(gx,gy,g.shape[1],g.shape[0])))
    wr(d,T[6],a)
    # 可 否
    for i in(7,8):
        a=idx(d,T[i]).copy();P=pal(d,T[i]); L=P[a].astype(int).sum(2)
        dk=int(P.astype(int).sum(1).argmin()); lt=int(P.astype(int).sum(1).argmax()); nz=[int(abs(P.astype(int)-v).sum(1).argmin()) for v in (112,128,160,112,128,160,128,192)]
        for ch,x0 in zip('가부',(8,26)):
            b=np.array([random.choice(nz) for _ in range(13*13)],'u1').reshape(13,13); g=han(ch)
            gx=(12-g.shape[1])//2+1; gy=(12-g.shape[0])//2; put(b,g,gx+1,gy+1,lt); put(b,g,gx,gy,dk); a[9:22,x0:x0+13]=b
        wr(d,T[i],a)
    # 상태창
    one=lambda a,P,t,x,y: tag(a,P,t,(x,y,14,14),True,dark=None)
    two=lambda a,P,t,x,y,w=28: tag(a,P,t,(x,y,w,16),True,dark=None,gap=2)
    for i in range(247,251):
        a=idx(d,T[i]).copy();P=pal(d,T[i]); col=lambda s,x,y0: [one(a,P,c,x,y0+16*k) for k,c in enumerate(s) if c!='.']
        if i==247: col('군태사시인금량병장',8,8); col('개치상기민',80,72)
        if i==248:
            col('군태사시',8,8)
            for k,(p,q) in enumerate(zip('훈련 사기 포로 재야 충차'.split(),'노 강노 군마 연노 발석'.split())): two(a,P,p,9,73+16*k); two(a,P,q,65,73+16*k)
        if i==249:
            col('군태사시',8,8); col('현입출예',8,88); col('현입출예',72,88)
            for x,n in((9,'1'),(72,'7')):
                s=a[73:87,x:x+52].copy(); m=P[s].astype(int).sum(2)<100; s=fill(s,m,True); put(s,glyph(n),4,1,0); put(s,han('월수지',2),12,1,0); a[73:87,x:x+52]=s
        if i==250: col('군태인개치방금량병',8,8); col('상기',72,56); col('장',72,136)
        wr(d,T[i],a)
    save('GRP/MAIN.TIM',d)
    # HEXOBJ2
    d,T=load('HEXGRP/HEXOBJ2.TIM')
    for i,t in list(zip(range(81,111),'계략 출진 함정 위임 정보 소화 수복 욕설 퇴각 배반 풍변 천변 혼란 화계 정전 허보 낙뢰 내분 낙석 연환 화살 돌격 일기 일제 통상 권고 화의 개성 투석 화시'.split()))+[(125,'병사')]:
        a=idx(d,T[i]).copy(); tag(a,pal(d,T[i]),t,(0,0,T[i]['w'],T[i]['h'])); wr(d,T[i],a)
    for i,t in zip((41,42,43),'강약무'):
        a=idx(d,T[i]).copy();P=pal(d,T[i]);L=P[a].astype(int).sum(2);bg=np.bincount(a[L<300]).argmax();fg=np.bincount(a[L>500]).argmax()
        a[L>500]=bg; put(a,han(t),2,2,fg); wr(d,T[i],a)
    for i,t in((66,'공격'),(67,'수비')):
        a=idx(d,T[i]).copy();P=pal(d,T[i]);m=P[a].astype(int).sum(2)<40; v=np.bincount(a[m]).argmax(); a=fill(a,m,vert=True)
        for k,c in enumerate(t): q=m[2+k*14:16+k*14,1:15]; g=han(c); gx,gy=fit(g,bbox(q),14,14); put(a,g,1+gx,2+k*14+gy,v)
        wr(d,T[i],a)
    for i,t in zip(range(70,75),'맑음 흐림 먹구름 비 폭우'.split()):
        a=idx(d,T[i]).copy();P=pal(d,T[i]);L=P[a].astype(int).sum(2); wm=L>700; W=np.bincount(a[wm]).argmax(); q=P[:16].astype(int); K=int((q.sum(1)+2*(q.max(1)-q.min(1)))[np.unique(a)].argmin()); K=int(np.unique(a)[K])
        sh=np.zeros_like(wm); sh[1:,1:]=wm[:-1,:-1]; m=wm|((a==K)&(sh|np.roll(wm,1,1)|np.roll(wm,1,0)))
        m[:, :1]=False
        a=fill(a,m); g=han(t,1 if len(t)<3 else 0); gx=(32-g.shape[1])//2; gx=max(0,gx); put(a,g,gx+1,3,K); put(a,g,gx,2,W); wr(d,T[i],a)
    save('HEXGRP/HEXOBJ2.TIM',d)
    # 完
    d,T=load('GRP/KAN2.TIM'); a=idx(d,T[0]).copy();P=pal(d,T[0]);L=P[a].astype(int).sum(2);bg=np.bincount(a[L<100]).argmax()
    im=Image.new('L',(480,480)); D=ImageDraw.Draw(im); ft=ImageFont.truetype('../NanumSquareNeo-dEb.ttf',400); D.text((20,0),'완',font=ft,fill=255)
    bb=bbox(L>250); im=im.crop(im.getbbox()).resize(bb[2:],Image.LANCZOS); q=Image.new('L',(48,48)); q.paste(im,bb[:2]); im=q
    A=np.array(im).astype(float)/255; top=P[a[L==L.max()][0]].astype(float); C=(A[...,None]*top); used=[c for c in range(16)]
    a=np.abs(P[None,None,:16].astype(float)-C[:,:,None]).sum(3).argmin(2); a[A<.1]=bg; wr(d,T[0],a); save('GRP/KAN2.TIM',d)
    # NBMARK
    d,T=load('GRP/NBMARK.TIM')
    for i,t in enumerate('이름 탄생 나이 성별 능력 혈연 얼굴'.split()): a=idx(d,T[i]).copy(); tag(a,pal(d,T[i]),t,(0,0,32,16)); wr(d,T[i],a)
    save('GRP/NBMARK.TIM',d)
    # BFILE
    def tab16(d,t):
        a=np.frombuffer(bytes(d),'<u2',192*64,t['px']).reshape(64,192).copy()
        for k,s in enumerate(SK):
            x,y=k%6*32,k//6*16; b=a[y:y+16,x:x+32]; L=((b&31)+(b>>5&31)+(b>>10&31)).astype(int); m=L<L.max()*0.28; m[:2]=m[-2:]=False;m[:,:2]=m[:,-2:]=False
            v=np.unique(b[m],return_counts=True); v=v[0][v[1].argmax()]; b=fill(b.copy(),m); g=han(s,3); put(b,g,(32-g.shape[1]+1)//2,(16-g.shape[0])//2,v); a[y:y+16,x:x+32]=b; MASK[y:y+16,x:x+32]=m
        d[t['px']:t['px']+192*64*2]=a.astype('<u2').tobytes()
    MASK=np.zeros((64,192),bool)
    d,T=load('GRP/BFILE.TIM'); tab16(d,T[1])
    for i,t in zip(range(2,32),'이름 통솔 무력 지력 정치 매력'.split()+SK): a=idx(d,T[i]).copy(); tag(a,pal(d,T[i]),t,(0,0,32,16)); wr(d,T[i],a)
    save('GRP/BFILE.TIM',d)
    d,T=load('GRP/BFILE_ON.TIM'); tab16(d,T[0]); save('GRP/BFILE_ON.TIM',d)
    # BG #4
    d,T=load('GRP/BG.TIM'); t=T[4]; a=idx(d,t).copy();P=pal(d,t).astype(int); M=MASK.copy()
    for k,(s) in enumerate(SK):
        x,y=64+k%6*32,120+k//6*16; b=a[y:y+16,x:x+32].copy(); m=M[k//6*16:k//6*16+16,k%6*32:k%6*32+32]
        L=P[b].sum(2); f=b.copy()
        for yy,xx in zip(*np.where(m)):
            c=[(abs(yy-j)*2+abs(xx-i),j,i) for j in range(max(1,yy-3),min(15,yy+4)) for i in range(max(1,xx-5),min(31,xx+6)) if not m[j,i]]; c.sort(); f[yy,xx]=b[c[0][1],c[0][2]] if c else b[yy,xx]
        r=[P[b[p]].sum()/max(30,P[f[p]].sum()) for p in zip(*np.where(m))]; r=min(.6,float(np.median(r)))
        g=han(s,3); gx,gy=(33-g.shape[1])//2,(16-g.shape[0])//2
        for j in range(g.shape[0]):
            for i in range(g.shape[1]):
                if g[j,i]: q=P[f[gy+j,gx+i]]*r; f[gy+j,gx+i]=np.abs(P-q).sum(1).argmin()
        a[y:y+16,x:x+32]=f
    for s,(x,y) in zip('나이 충성 통솔 무력 정치 지력 매력 건강'.split(),((32,80),(32,96),(96,80),(96,96),(160,80),(160,96),(224,80),(224,96))):
        b=a[y:y+16,x:x+32].copy(); L=P[b].sum(2); m=L<120; m[:2]=m[-2:]=False;m[:,:2]=m[:,-2:]=False; v=np.bincount(b[m]).argmax(); b=fill(b,m); g=han(s,3); put(b,g,(33-g.shape[1])//2,(16-g.shape[0])//2,v); a[y:y+16,x:x+32]=b
    wr(d,t,a); save('GRP/BG.TIM',d)
    # HENSEI
    d,T=load('GRP/HENSEI.TIM')
    for i,L in((0,(('대장',24),('부장',96),('부장',168))),(1,(('대장',24),('부장',96),('부장',168))),(2,(('대장',24),('병수',76),('병과',112)))):
        a=idx(d,T[i]).copy()
        for s,x in L: tag(a,pal(d,T[i]),s,(x,7,32,16),dark=tuple(DK(pal(d,T[i]),a[9:21,x+3:x+29])))
        wr(d,T[i],a)
    save('GRP/HENSEI.TIM',d)
    # NAISEI
    d,T=load('GRP/NAISEI.TIM'); a=idx(d,T[0]).copy();P=pal(d,T[0])
    for k,s in enumerate('개발 치수 상업 기술'.split()):
        for t,(x,y,w) in((s,(4,8+40*k,25)),('금',(5,24+40*k,14))): tag(a,P,t,(x,y,w,15),True,gap=1)
    wr(d,T[0],a); a=idx(d,T[1]).copy();P=pal(d,T[1]); b=a[8:24,14:50].copy(); L=P[b].astype(int).sum(2); lo,hi=np.percentile(P[a[8:24,6:14]].astype(int).sum(2),(5,95)); m=(L<lo)|(L>hi); dk=int(np.unique(b)[P[np.unique(b)].astype(int).sum(1).argmin()]); lt=int(np.unique(b)[P[np.unique(b)].astype(int).sum(1).argmax()])
    b=fill(b,m,True); g=han('결정',3); gx,gy=(36-g.shape[1])//2,(16-g.shape[0])//2; put(b,g,gx+1,gy+1,lt); put(b,g,gx,gy,dk); a[8:24,14:50]=b; wr(d,T[1],a); save('GRP/NAISEI.TIM',d)
    # SWARE
    from kenc import render
    d,T=load('GRP/SWARE.TIM')
    for i,s in zip(range(9,33),'천상,산화,취련,죽선,궐기,투야,유망,해신,훈풍,취월,창천,용채,춘양,암하,초선,염마,화연,빛의 지평,흉몽,암하,초선,염마,화연,빛의 지평'.split(',')):
        a=idx(d,T[i]).copy();P=pal(d,T[i]);L=P[a].astype(int).sum(2);bg=np.bincount(a.ravel()).argmax();fg=np.bincount(a[L>600]).argmax(); ob=bbox(L[:,22:98]>600); a[:,22:98]=bg; gs=[]
        for c in s:
            if c==' ': gs.append(np.zeros((16,6),bool)); continue
            q=render(c); gs.append(np.array([[(q[2*y]<<8|q[2*y+1])>>(15-k)&1 for k in range(16)] for y in range(16)],bool)[:,:15])
        g=np.hstack(gs); b2=bbox(g); g=g[b2[1]:b2[1]+b2[3],b2[0]:b2[0]+b2[2]]; gy=max(0,min(16-b2[3],round(ob[1]+(ob[3]-b2[3])/2))); put(a,g,22+ob[0],gy,fg)
        wr(d,T[i],a)
    save('GRP/SWARE.TIM',d)
    # REKISHI
    d,T=load('GRP/REKISHI.TIM'); a=idx(d,T[0]).copy();P=pal(d,T[0]).astype(int); S=8
    im=Image.new('L',(240*S,30*S)); D=ImageDraw.Draw(im); ft=ImageFont.truetype('../NanumSquareNeo-cBd.ttf',23*S); D.text((0,0),'역사 시뮬레이션 게임',font=ft,fill=255); im=im.crop(im.getbbox()); bb=bbox(P[a].sum(2)>200); w,h=bb[2:]; im=im.resize((w,h),Image.LANCZOS)
    A=np.array(im).astype(float)/255; bg=a[0,0]; a[90:122]=bg; y=bb[1]
    for j in range(h):
        for i in range(w):
            if A[j,i]>.06: a[y+j,bb[0]+i]=np.abs(P-A[j,i]*248).sum(1).argmin()
    wr(d,T[0],a); save('GRP/REKISHI.TIM',d)
def DK(P,b):
    u=np.unique(b); return P[u[P[u].astype(int).sum(1).argmin()]]
if __name__=='__main__': main()
