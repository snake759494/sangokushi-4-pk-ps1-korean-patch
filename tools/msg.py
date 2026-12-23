# MSGSEC*.DAT 메시지 바이트코드 ↔ 토큰 텍스트
import struct
B=0x8000f800
KANA=None
def load_kana(exe):
    global KANA; KANA=exe[0x8010d27e+0xa6-B:0x8010d27e+0xe0-B]
def kana(c,k,nxt):
    v=KANA[c-0xa6]; used=0
    if nxt==0xde: v=0x94 if v==0x45 else v+1; used=1
    elif nxt==0xdf: v+=2; used=1
    if not k: v=(v+0x5f if v<0x80 else v+0x5e)&0xff
    return bytes([0x83 if k else 0x82,v]).decode('cp932'),used
class P:
    def __init__(s,d,o): s.d=d;s.o=o
    def b(s): s.o+=1; return s.d[s.o-1]
    def pk(s): return s.d[s.o]
    def digits(s):
        r=''
        while len(r)<4 and 0x30<=s.pk()<=0x39: r+=chr(s.b())
        return r
    def val(s):
        a=s.o; c=s.b()
        if c==2:
            n=s.b()
            if n<0xb:
                if s.b()==0x30: s.b()
            elif n<0xe or n==0x64: s.b()
            elif n in(0x14,0x15): s.digits()
            elif n in(0x16,0x17,0x18,0x19,0x1c,0x1d,0x1e): s.o+=4
            elif n==0x1b: s.o+=2
        elif 0x30<=c<=0x39: s.o-=1; s.digits()
        else: raise ValueError('val %02x @%x'%(c,a))
    def expr(s):
        s.val()
        while s.pk()==3: s.o+=2; s.val()
    def cond(s):
        while 1:
            s.expr()
            if s.pk()==4: s.o+=2; s.expr()
            if s.pk()==6: s.o+=2; continue
            return
def hx(b): return b.hex()
def parse(d,o,end):
    """→ [('t',text)|('c',bytes)] ; 세그먼트 끝 05 05 05 는 ('e',)"""
    p=P(d,o); out=[]; k=0
    def t(x):
        if out and out[-1][0]=='t': out[-1]=('t',out[-1][1]+x)
        else: out.append(('t',x))
    while p.o<end:
        a=p.o; c=p.b()
        if c<0x20 and c: k=0
        if c==5:
            if d[a:a+3]==b'\5\5\5': p.o=a+3; out.append(('e',b'')); continue
            out.append(('c',d[a:p.o]))
        elif c==0x0a: t('\n')
        elif c==1:
            l=p.b()
            if l==0x43 or l==0x4a: p.o+=2
            elif l==0x49: p.cond()
            elif l==0x53: p.expr()
            out.append(('c',d[a:p.o]))
        elif c==2: p.o=a; p.expr(); out.append(('c',d[a:p.o]))
        elif c==0x1b:
            l=p.b()
            if l==0x4b: k=1
            elif l==0x48: k=0
            else: 
                out.append(('c',d[a:p.o]))   # ESC C / ESC W : 뒤의 한 글자는 일반문자로 출력
        elif c<0x20: out.append(('c',d[a:p.o]))
        elif 0xa6<=c<=0xdf:
            ch,u=kana(c,k,p.pk() if p.o<len(d) else 0); p.o+=u; t(ch)
        elif 0x80<=c<=0x9f or 0xe0<=c<=0xfc:
            t(bytes([c,p.b()]).decode('cp932','replace'))
        else: t(chr(c))
    return out
def show(tk):
    s=''
    for x in tk:
        if x[0]=='t': s+=x[1]
        elif x[0]=='e': s+='<e>'
        else:
            b=x[1]
            if b[:2]==b'\1C': s+='<C%d>'%(b[2]|b[3]<<8)
            elif b[:2]==b'\1J': s+='<J%d>'%(b[2]|b[3]<<8)
            elif b[:2]==b'\1I': s+='<I:%s>'%hx(b[2:])
            elif b[:2]==b'\1S': s+='<S:%s>'%hx(b[2:])
            elif b[0]==0x1b: s+='<x%s>'%hx(b)
            elif b[0]==2: s+='<v%s>'%hx(b[1:])
            else: s+='<x%s>'%hx(b)
    return s
def messages(d):
    n=struct.unpack_from('<H',d,0)[0]//2; of=struct.unpack_from('<%dH'%n,d,0)
    return of
def load():
    exe=open('orig/SLPS_009.79','rb').read(); load_kana(exe)
    F={0:exe[0x80137f84-B:0x80137f84-B+5946]}
    for i in range(1,28): F[i]=open(f'orig/MSG/MSGSEC{i}.DAT','rb').read()
    return F
if __name__=='__main__':
    F=load(); tot=0; f=open('text/msg_ja.txt','w',encoding='utf8')
    for i,d in F.items():
        of=list(messages(d)); 
        for j,o in enumerate(of):
            e=min([x for x in of if x>o]+[len(d)]); tot+=1
            try: s=show(parse(d,o,e))
            except Exception as ex: s='!!ERR '+repr(ex)+d[o:e].hex(); print(i,j,s)
            f.write(f'#{i*1000+j}\n{s}\n')
    print(tot)
