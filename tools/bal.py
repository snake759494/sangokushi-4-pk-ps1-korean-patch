# 말풍선 전수 표시: bal.py list | run 시작 끝 | sheet  — 게임의 해석기(80020b0c)와 말풍선 함수(80033bdc)로 한 화면에 3개씩 그림
import sys,re,struct,os,time,glob;sys.path.insert(0,'tools')
from PIL import Image
from ovl import row
import ov,komsg,force
from ov import T,W
from bmsg import TOK
D='scratch/baln' if '-new' in sys.argv else 'scratch/bal';BUF=0x80173100;Y=(2,12,21)
def fill(t):
    t=re.sub(r'\{~014a[^}]*\}|\{~0153[^}]*\}|\{~00\}','',t); t=ov.exp(t,1)
    t=re.sub(r'\{~(02[^}]*)\}|\{(\d+)d\}|%s',lambda m:'{N%s}'%(m[2] or int(m[1][2:4],16) if m[0]!='%s' else 1),t)
    return t
def items():
    R=[];seen=set()
    for id,k,a,c,b,t in row():
        if id<1000 or id in komsg.WIN or id//1000 in(24,) or '^' in t or 25000<=id<25036 or 6000<=id<7000: continue
        for q in re.split(r'\{~0d\}',fill(t)):
            q=q.strip('/')
            if not re.search('[가-힣]',q) or q in seen: continue
            seen.add(q); R.append((id,k,q,b))
    return R
def enc(E,q):
    # {Nn}: 11~13은 도시, 나머지는 인물 → 이름을 직접 넣되 조사 표식은 그대로
    q=E.josa(re.sub(r'\{N(\d+)\}',r'{\1d}',q)); o=b''
    for x in TOK.findall(q):
        if x[0]=='{':
            m=re.match(r'\{(\d+)d',x); o+=b''.join(E.ch(c) for c in ('상용' if m and 11<=int(m[1])<=13 else '제갈량'))
        elif x=='/': o+=b'\n'
        elif 0xe000<=ord(x)<0xe010: o+=(0x8740+ord(x)-0xe000).to_bytes(2,'big')
        else: o+=E.ch(x)
    return o+b'\5\5\5\0'
def install():
    a=force.A();e=a.e
    e(0x27bdffd0,0xafb00020,0xafb10024,0xafbf0028); a.prep()
    e(0x3c100000|BUF>>16,0x36100000|BUF&0xffff,0xae000000,0x3402ab4f,0xae020038)   # 진입 표식
    top=len(a.w)
    a.li(4,0); a.jal(0x800187dc)            # 1프레임 대기
    e(0x8e020000,0,0x1040fffb|0)            # flag==0 → 대기
    a.w[-1]=0x10400000|((top-len(a.w))&0xffff); e(0)
    e(0x24030002); ex=len(a.w); e(0,0)      # beq v0,v1,끝
    a.li(4,0); a.jal(0x8004e570); e(0x00008825)
    lp=len(a.w)
    # t = BUF+4+i*8 : y, ptr
    e(0x001110c0,0x02021021,0x8c420008,0,0x3c018011,0xac228000|0); a.w[-1]=0x3c018017; 
    a.w=a.w[:-2]; e(0xae02003c)             # CUR=BUF+0x3c
    sk=len(a.w); e(0,0)                     # ptr==0 건너뜀
    a.li(4,1000); a.li(5,0); a.li(6,0); a.jal(0x80020b0c)
    e(0x00403025,0x001110c0,0x02021021,0x8c450004); a.li(4,2); a.li(7,1); a.jal(0x80033bdc)
    a.w[sk]=0x10400000|(len(a.w)-sk-1)
    e(0x26310001,0x2e220003); e(0x14400000|((lp-len(a.w)-1)&0xffff),0)
    e(0xae000000); e(0x10000000|((top-len(a.w)-1)&0xffff),0)
    a.w[ex]=0x10430000|(len(a.w)-ex-1)
    a.jal(0x80033360); e(0x8fbf0028,0x8fb00020,0x8fb10024,0x03e00008,0x27bd0030)
    s=force.A(); cur=BUF+0x3c
    s.e(0x3c020000|cur>>16,0x34420000|cur&0xffff,0x8c420000,0x3c018011,0xac22d320,0x3c018011,0xa420d312,0x3c018011,0xa420d30e,0x03e00008,0)
    f=lambda x,w:'wr %x %s'%(x,struct.pack('<%dI'%len(w),*w).hex())
    return ';'.join([f(force.B,a.w),f(0x80046bd0,[0x0c000000|(force.B&0xfffffff)>>2]),f(BUF,[0]*16)]),f(0x8001fa40,s.w)
def pages(R):
    P=[];cur=[]
    for x in R:
        cur.append(x)
        if len(cur)==3: P.append(cur);cur=[]
    if cur: P.append(cur)
    return P
if __name__=='__main__':
    R=__import__("pickle").load(open("scratch/new.pkl","rb")) if "-new" in sys.argv else items();P=pages(R)
    if sys.argv[1]=='list':
        print(len(R),len(P)); from collections import Counter
        print(Counter(x[2].count('/')+1 for x in R), [ (x[0],x[1],x[2]) for x in R if x[2].count('/')>3])
        print([(x[0],x[1],x[2]) for x in R if '{~' in x[2]][:20])
    if sys.argv[1]=='run':
        from ev import C
        from kenc import Enc
        from emu import SHOTS
        for f in glob.glob(SHOTS+'/*'): os.remove(f)
        E=Enc(open('orig/SLPS_009.79','rb').read()); os.makedirs(D,exist_ok=True); lim=float(sys.argv[4]) if len(sys.argv)>4 else 100;t0=time.time()
        n=int(sys.argv[2])
        for n in range(int(sys.argv[2]),min(int(sys.argv[3]),len(P))):
            if time.time()-t0>lim: break
            hd=[1];body=b''
            for i in range(3):
                if i<len(P[n]):
                    q=P[n][i][2];h=q.count('/')+1;b=enc(E,q); assert len(b)<0xf0
                    hd+=[max(0,Y[i]-(h>3)+h-3),BUF+0x80+i*0xf0]; body+=b.ljust(0xf0,b'\0')
                else: hd+=[0,0]
            C('wr %x %s'%(BUF,(struct.pack('<7I',*hd).ljust(0x80,b'\0')+body).hex()))
            for j in range(60):
                time.sleep(.05)
                if C('rd %x 1'%BUF).strip()=='00': break
            else: print('멈춤',n,P[n]); break
            time.sleep(.08); C('k shot 0.05'); im=None
            for j in range(100):
                time.sleep(.05); f=glob.glob(SHOTS+'/*')
                if f:
                    try: im=Image.open(f[0]); im.load(); im=im.convert('RGB'); os.remove(f[0]); break
                    except OSError: im=None
            if im is None: print('촬영실패',n); break
            im.save('%s/%04d.png'%(D,n))
        print('다음',n+1,'초',round(time.time()-t0))
    if sys.argv[1]=='sheet':
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; k=8; m=None
        for i,n in enumerate(range(a,min(b,len(P)))):
            im=Image.open('%s/%04d.png'%(D,n)).convert('RGB'); w,h=im.size
            im=im.crop((int(w*.02),0,int(w*.72),h)).resize((238,240),1)
            if m is None: m=Image.new('RGB',(240*k,242*((b-a+k-1)//k)))
            m.paste(im,(i%k*240,i//k*242))
        m.save(out)
