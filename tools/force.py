# 이벤트 강제 실행 코드 생성: force.py 이름 … → 제어 명령(wr …) 출력. 다음 달 첫머리에 차례로 실행됨
import struct,sys
B=0x80054ca8                      # 연합 조건 함수 자리를 임시 코드로 사용
G=lambda x:0x80110000-x
class A:
    def __init__(s): s.w=[]
    def e(s,*x): s.w+=x
    def jal(s,t,d=0): s.e(0x0c000000|(t&0xfffffff)>>2,d)
    def li(s,r,v): s.e(0x34000000|r<<16|v&0xffff)
    def off(s,pid):                # v0 = 무장 번호
        s.li(4,pid); s.jal(0x8002a9cc)
    def st(s,g,op):                # sh/sb v0,-g(0x80110000)
        s.e(0x3c018011,op<<26|1<<21|2<<16|(-g)&0xffff)
    def lh(s,r,g): s.e(0x3c018011,0x25<<26|1<<21|r<<16|(-g)&0xffff,0)
    def lb(s,r,g): s.e(0x3c018011,0x24<<26|1<<21|r<<16|(-g)&0xffff,0)
    def who(s,g,pid,gl=None):
        s.off(pid); s.st(g,0x29)
        if gl: s.e(0x3044ffff); s.jal(0x8002169c); s.st(gl,0x28)
    def prep(s):
        s.jal(0x80031b24); s.li(4,2); s.li(5,0); s.jal(0x80042948); s.e(0x3c018011,0xa420e200); s.jal(0x80031b04)
C,L,S,Z=0x3b,0x23,0x3f,0x2c        # 조조 유비 손권 제갈량
DIE={'die1':(0x21,0x21,0x8005a114,(0x8005a1a8,)),'die2':(0xc0,0xc0,0x8005a4c0,(0x8005a584,)),
 'die3':(C,0x2f,0x8005a82c,(0x8005a8f8,)),'die4':(C,0x14,0x8005abd8,(0x8005aca4,)),'die5':(C,0xfd26,0x8005af58,(0x8005b024,)),
 'mul':(Z,L,0x80059ee4,(0x80059f14,0x80059f2c,0x80059f48,0x80059fc8))}
def ev(a,n):
    P=[]
    def lord(pid,f): a.who(0x109c,pid,0x108a); a.prep(); a.lb(4,0x108a); a.lh(5,0x109c); a.jal(f)
    if n=='jobi': lord(0x3c,0x80055150)
    elif n=='yubi': lord(L,0x80055820)
    elif n=='son': lord(S,0x80055ec0)
    elif n=='wonsul': lord(0x1f,0x80056520)
    elif n=='oksae': lord(C,0x80053920)
    elif n=='seon': a.who(0x109c,C,0x108a); a.who(0x109a,L,0x1089); a.prep(); a.jal(0x80056c00)
    elif n=='ojang': a.prep(); a.jal(0x800570f4)
    elif n in('dong1','dong2','dong3','dong4'):
        a.who(0x109c,C,0x108a); a.who(0x1098,0x9c); a.who(0x1096,0x2f); a.prep()
        if n>'dong2': a.li(4,int(n[4])-3)
        a.jal({'dong1':0x80057228,'dong2':0x8005797c}.get(n,0x80057b48))
    elif n=='nam': a.who(0x109c,0x47,0x108a); a.who(0x1098,Z); a.who(0x1096,L); a.prep(); a.jal(0x80057cf4)
    elif n=='e586': a.who(0x109c,C,0x108a); a.prep(); a.jal(0x800586c0)
    elif n in('e58d','e592','e597'): a.who(0x109c,C,0x108a); a.who(0x1098,Z); a.who(0x1096,0xc5); a.prep(); a.jal({'e58d':0x80058d28,'e592':0x80059200,'e597':0x800597a8}[n])
    elif n=='jang': P=[(0x8004fbc0,(0x03e00008,0x24020001))]; a.jal(0x8004fdbc)
    elif n in('samgo1','samgo2','samgo3'):
        P=[(0x80051420,(0x03e00008,0x24020001))]
        a.who(0x109c,L,0x108a); a.who(0x1098,1); a.who(0x1094,0); a.who(0x1096,Z)
        a.jal({'samgo1':0x800515d4,'samgo2':0x800516d4,'samgo3':0x800517d0}[n])
    elif n in DIE:                 # 군주 사망·후계 장면: 사망자, 후계자, 본문, 조건 분기
        x,y,f,c=DIE[n]; P=[(q,(0,)) for q in c]
        a.who(0x109c,x,0x108a); a.who(0x109a,y); a.prep(); a.jal(f)
    elif n[:4]=='msg:':            # 하단 창에 메시지 번호들을 차례로 표시(인물 자리는 제갈량)
        I=[int(x) for x in n[4:].split(',')]+[0]; I+=[0]*(len(I)&1)
        a.e(0x27bdffd0,0xafb00020,0xafb10024); a.off(Z); a.e(0x00408825); a.prep()
        q=len(a.w); T=B+4*(q+32)
        a.e(0x3c100000|T>>16,0x36100000|T&0xffff)
        p=len(a.w)
        a.e(0x96040000,0x26100002); at=len(a.w); a.e(0,0)
        a.e(0x02202825,0x02203025); a.jal(0x80020ba0); a.e(0x00402025); a.li(5,4); a.li(6,3); a.e(0x2407ffff,0x2402ffff,0xafa20010); a.jal(0x80038fb0)
        a.e(0x10000000|(p-len(a.w)-1)&0xffff,0)
        a.w[at]=0x10800000|(len(a.w)-at-1)
        a.e(0x8fb00020,0x8fb10024,0x27bd0030); a.e(0x10000000,0); br=len(a.w)-2
        a.w+=[0]*(q+32-len(a.w)); a.w+=[I[i]|I[i+1]<<16 for i in range(0,len(I),2)]
        a.w[br]=0x10000000|(len(a.w)-br-1)
    elif n=='cho4': P=[(0x80052e5c,(0x03e00008,0x24020001))]; a.jal(0x8005309c)
    return P
def make(N):
    a=A(); a.e(0x27bdffe0,0xafbf0018); P=[]
    for n in N: P+=ev(a,n)
    a.jal(0x80033360); a.e(0x8fbf0018,0,0x03e00008,0x27bd0020)
    if len(a.w)>158: raise SystemExit('너무 김 %d'%len(a.w))
    P+=[(B,a.w),(0x80046bd0,(0x0c000000|(B&0xfffffff)>>2,)),(0x8002aa30,(0x34020001,))]   # 없는 무장은 1번으로 대체
    return ';'.join('wr %x %s'%(x,struct.pack('<%dI'%len(w),*w).hex()) for x,w in P)
if __name__=='__main__': print(make(sys.argv[1:]))
