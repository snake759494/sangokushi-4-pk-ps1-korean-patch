# 동영상 한글화: 타이틀 아래 검은 띠에 작은 한글 제목(원본 로고는 그대로), REKI05 지도 글자 → [KR] 디스크에 기록
import sys,os,pickle,struct
sys.path[:0]=['tools','tools/sub']
from mvdec import *
from mvall import fr,one2
import iso
from PIL import ImageFont,ImageFilter
from cdecc import fix_sector_mode2form1
TITLE='삼국지 IV  with 파워업키트'
def bar():
    """검은 띠(y216~239)에 얹을 밝기(0~1)"""
    S=8; ft=ImageFont.truetype('../NanumSquareNeo-cBd.ttf',12*S); b=ft.getbbox(TITLE)
    im=Image.new('L',(320*S,24*S)); ImageDraw.Draw(im).text(((320*S-b[2]-b[0])//2,3*S+(12*S-(b[3]-b[1]))//2-b[1]),TITLE,font=ft,fill=255)
    return np.array(im.resize((320,24),Image.LANCZOS)).astype(float)/255
def thin(bl,i,cut):
    """i번 블록의 고주파 ±1 계수 제거"""
    ac=bl[i]['ac']; p=0; pos=[]
    for r,l,_ in ac: p+=r+1; pos.append(p)
    k=len(ac)
    while k and pos[k-1]>=cut and abs(ac[k-1][1])<=1: k-=1
    if k<len(ac): bl[i]=dict(dc=bl[i]['dc'],ac=ac[:k])
def requant(b,q,q2):
    """계수를 q → q2 단계로 다시 양자화"""
    ac=[]; r=0
    for x in b['ac']:
        r+=x[0]; l=int(round(x[1]*q/q2))
        if l: ac.append((r,l,0 if (r,abs(l)) in M.ENC else 1)); r=0
        else: r+=1
    return dict(dc=b['dc'],ac=ac)
def job(a):
    """a=(번호,섹터,info,buf,w,h,종류,자료)"""
    n,secs,info,buf,w,h,kind,dat=a; mh=(h+15)//16; mw=(w+15)//16; e=mw*mh*6
    hd,bl=M.decode_frame(buf,e); q=hd['qscale']; bl=list(bl)+[dict(dc=0,ac=[]) for _ in range(e-len(bl))]
    new=list(bl); lim=len(secs)*2016
    if kind=='bar':
        Y=MI.decode_image(bl,w,h,q).astype(float)@np.array([.299,.587,.114]); T,al=dat
        Y[216:240]=Y[216:240]*(1-T*al)+235*T*al
        for mx in range(mw):
            for my,ks in((13,(4,5)),(14,(2,3,4,5))):
                for k in ks:
                    x=mx*16+(k&1)*8; y=my*16+(8 if k>=4 else 0)
                    if T[y-216:y-208,x:x+8].max()<=.02: continue
                    new[(mx*mh+my)*6+k]=MI.block_from_coefs(MI.dct_batch(Y[y:y+8,x:x+8][None]-128)[0],q,0,64)
        low=[(mx*mh+my)*6+k for mx in range(mw) for my in(1,2,11,12) for k in range(6) if my!=12]
    else:
        im=MI.decode_image(bl,w,h,q).astype(float); ch=np.zeros((h,w),bool); low=[]
        if dat[1] is not None: im=np.clip(im+dat[1],0,255); ch|=abs(dat[1]).max(2)>1
        if dat[2] is not None: sh,tx=(z[...,None]/255. for z in dat[2]); im=im*(1-.85*sh)*(1-tx)+245*tx; ch|=(np.maximum(sh,tx)[...,0]>.03)
        for mx in range(mw):
            for my in range(mh):
                s=np.s_[my*16:my*16+16,mx*16:mx*16+16]
                if ch[s].any(): new[(mx*mh+my)*6:(mx*mh+my)*6+6]=MI.encode_macroblock(im[s],q,0,64)
        low=[(mx*mh+my)*6+k for mx in range(mw) for my in range(mh) for k in range(6) if not ch[my*16:my*16+16,mx*16:mx*16+16].any()]
    keep={i for i in range(e) if new[i] is not bl[i]}; rest=[i for i in range(e) if i not in keep]
    # 넘치면 ①자막 없는 칸의 최고주파부터 ②양자화 단계를 하나씩 올리며 반복
    for q2 in range(q,q+8):
        cur=[requant(b,q,q2) for b in new] if q2>q else list(new)
        for L in((low,rest) if kind=='bar' else (low,)):
            for cut in(99,58,54,50,46,42):
                if cut<99:
                    for i in L: thin(cur,i,cut)
                bs=M.encode_blocks(cur,q2,hd['ver'])
                if len(bs)<=lim: return n,secs,bs,(q2-q,cut)
    return n,secs,None,len(bs)
FPS=15
LAB=(('조조',(80,41,121,62)),('손권',(114,95,157,116)),('유비',(33,87,76,108)))
def labels(F):
    """REKI05: {프레임: 차이 그림}"""
    P=lambda n:one2(*F[n-1][1:]).astype(float)
    full=sum(P(n) for n in(430,450,470,490))/4; clean=sum(P(n) for n in(205,212,218))/3; K={}; out={}
    ref={}
    for t,(x0,y0,x1,y1) in LAB:
        X0,Y0,X1,Y1=x0-6,y0-6,x1+6,y1+6; s=np.s_[Y0:Y1,X0:X1]; f=full[s]; c=clean[s]; g=f.min(2)>170
        g[:3]=g[-3:]=False; g[:,:3]=g[:,-3:]=False
        ys,xs=np.where(g); bb=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        m=np.array(Image.fromarray((g*255).astype('u1')).filter(ImageFilter.MaxFilter(7)))>0
        bg=f.copy()
        for k in range(3):
            A=np.c_[c[~m],np.ones((~m).sum())]; r,*_=np.linalg.lstsq(A,f[~m][:,k],rcond=None); bg[...,k][m]=np.clip(np.c_[c[m],np.ones(m.sum())]@r,0,255)
        S=8; ft=ImageFont.truetype('../NanumSquareNeo-dEb.ttf',20*S); b=ft.getbbox(t); q=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(q).text((-b[0],-b[1]),t,font=ft,fill=255)
        w,h=bb[2]-bb[0],bb[3]-bb[1]; big=Image.new('L',((X1-X0)*S,(Y1-Y0)*S)); big.paste(q.resize((w*S,h*S),Image.LANCZOS),(bb[0]*S,bb[1]*S))
        sh=big.filter(ImageFilter.MaxFilter(2*S+1)).transform(big.size,Image.AFFINE,(1,0,-S*.7,0,1,-S*.7)).filter(ImageFilter.GaussianBlur(S*.5))
        z=lambda i:np.array(i.resize((X1-X0,Y1-Y0),Image.LANCZOS)).astype(float)[...,None]/255
        n=bg*(1-z(sh)*.85); n=n*(1-z(big))+248*z(big); K[t]=(s,n-f,f,c); print(t,'원본 글자 영역',(X0+bb[0],Y0+bb[1],w,h))
    tail=P(536)
    for n in range(216,536):
        d=np.zeros((144,192,3)); cur=P(n); al=[]
        for t,(s,D,f,c) in K.items():
            o=c if n<480 else tail[s]; y=cur[s].reshape(-1); A=np.c_[f.reshape(-1),o.reshape(-1)]; r,*_=np.linalg.lstsq(A,y,rcond=None); a=float(np.clip(r[0],0,1)); a=0 if a<.04 else 1 if a>.93 else a
            al.append(round(a,2)); d[s]+=D*a
        if max(al)>0: out[n]=np.round(d).astype('i2')
        if n%12==0 or 515<n<536: print(n,al,end=' ')
    print(); return out
from subs import SUBS
def subimg(t,w=192,h=144):
    """자막 한 장 → (외곽 그림자, 글자) 불투명도"""
    S=8; ft=ImageFont.truetype('../NanumSquareNeo-dEb.ttf',11*S); L=t.split('/'); im=Image.new('L',(w*S,h*S)); d=ImageDraw.Draw(im)
    for i,l in enumerate(L):
        x=ft.getlength(l); assert x<=(w-6)*S,(l,x/S); d.text(((w*S-x)//2,(h-2-13*(len(L)-i))*S),l,font=ft,fill=255)
    c=im.crop((0,(h-40)*S,w*S,h*S))
    for _ in range(3*S//2): c=c.filter(ImageFilter.MaxFilter(3))   # 3칸 필터 12번 = 25칸 필터
    sh=Image.new('L',im.size); sh.paste(c,(0,(h-40)*S)); sh=sh.filter(ImageFilter.GaussianBlur(S*.4))
    return tuple(np.array(z.resize((w,h),Image.LANCZOS)) for z in(sh,im))
def run(out):
    tab={p.rsplit('/',1)[1][:-4]:l for p,l,_,_,_ in iso.Disc(BIN).walk() if '_STR/' in p}
    from mvall import TAB
    G={n:list(SI.frame_sectors(BIN,*TAB[n])) for n in{'OP_378','SN4_PRSS','REKI05',*SUBS}}; T=bar(); J={}
    fo=G['OP_378']; P=lambda n:one2(*fo[n-1][1:]).astype(float); bg=P(1740); full=P(1764); m=abs(full-bg).sum(2)>150; m[:48]=m[136:]=False; m[:,215:]=False
    for n in range(1755,len(fo)+1):
        a=1.
        if n<1764: d=(full-bg)[m]; a=float(np.clip(((P(n)-bg)[m]*d).sum()/(d*d).sum(),0,1)); print(n,round(a,2),end=' ')
        if a>.03: J[('OP_378',n)]=fo[n-1]+(320,240,'bar',(T,min(1,a)))
    print()
    for n in range(1,len(G['SN4_PRSS'])+1): J[('SN4_PRSS',n)]=G['SN4_PRSS'][n-1]+(320,240,'bar',(T,1.))
    L=labels(G['REKI05'])
    for n,d in L.items(): J[('REKI05',n)]=G['REKI05'][n-1]+(192,144,'lab',(n,d,None))
    for m,l in SUBS.items():
        for a,b,t in l:
            z=subimg(t)
            for n in range(max(1,int(a*FPS)+1),min(len(G[m]),int(b*FPS))+1):
                o=J.get((m,n)); J[(m,n)]=G[m][n-1]+(192,144,'lab',(n,o[6][1] if o else None,z))
    key={}
    for k,j in J.items(): key.setdefault((k[0],j[2],len(j[0]),j[5] and (j[6][1] if j[5]=='bar' else k[1])),[]).append(k)
    print('프레임',len(J),'고유',len(key))
    import hashlib
    cf='scratch/mvcache.pkl'; C=pickle.load(open(cf,'rb')) if os.path.exists(cf) else {}
    H=lambda j:hashlib.md5(pickle.dumps((j[2],len(j[0]),j[5],j[6]))+b'v3'+j[5].encode()).hexdigest()
    V=list(key.values()); hs=[H(J[v[0]]) for v in V]; todo=[i for i,h in enumerate(hs) if h not in C or C[h][0] is None]; print('남은 작업',len(todo),flush=True)
    for z,i in enumerate(todo):
        C[hs[i]]=job((V[i][0],)+J[V[i][0]])[2:]
        if z%50==49 or i==todo[-1]:
            pickle.dump(C,open(cf+'.tmp','wb')); os.replace(cf+'.tmp',cf); print(z+1,end=' ',flush=True)
    R=[(v[0],0)+C[h] for v,h in zip(V,hs)]
    W=[]; st={}
    for v,(n,_,bs,c) in zip(key.values(),R):
        assert bs is not None,(n,c); st[(n[0],c)]=st.get((n[0],c),0)+len(v)
        for k in v:
            secs=J[k][0]; pad=bs+bytes(len(secs)*2016-len(bs))
            for q,si in enumerate(secs): W.append((tab[k[0]]+si,pad[q*2016:q*2016+2016],len(bs),bs[:8]))
    print('고주파 절감 단계(99=그대로)',st); S=[]
    with open(BIN,'rb') as f:
        for lba,b,n,h in W:
            f.seek(lba*2352); s=bytearray(f.read(2352)); assert s[24:28]==b'\x60\x01\x01\x80'
            s[56:56+2016]=b; struct.pack_into('<I',s,36,n); s[44:52]=h; fix_sector_mode2form1(s); S.append((lba,bytes(s)))
    pickle.dump(S,open('build/movie.pkl','wb'))
def apply(out):
    c='build/movie.pkl'
    if not os.path.exists(c) or os.path.getmtime(c)<max(os.path.getmtime(x) for x in('tools/movie.py','tools/subs.py','tools/sub/mdecimg.py')): run(out)
    with open(out,'r+b') as f:
        for lba,s in pickle.load(open(c,'rb')):
            f.seek(lba*2352)
            if f.read(2352)!=s: f.seek(lba*2352); f.write(s)
if __name__=='__main__': apply(sys.argv[1])
