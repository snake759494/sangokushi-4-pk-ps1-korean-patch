# EXE 패치: 폰트·훅·사전·문자열 재배치·이름·열전
import struct,sys,re
sys.path.insert(0,'tools')
from kenc import *
from wrap import wrap
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
_ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
def asm(t,a):
    L=[l.split('#')[0].strip() for l in t.strip().split('\n')];o=[];n=0;fix=[]
    for l in L:
        if not l: continue
        if l.endswith(':'): o.append(l);continue
        m=re.match(r'(b\w*\s.*?|b\s+)(0x8[0-9a-f]{7})$',l)
        if m: fix.append((n,int(m[2],16))); l=m[1]+'zz'
        o.append(l);n+=1
    if fix: o.append('zz:')
    r,_=_ks.asm(('.set noreorder\n.set noat\n'+'\n'.join(o)+'\n').encode(),a); r=bytearray(r)
    assert len(r)==4*n,(len(r),n,t)
    for i,v in fix: struct.pack_into('<h',r,4*i,(v-(a+4*i+4))>>2)
    return bytes(r)
CODE=(0x800,0x1059a0)        # 넉넉히: 텍스트 영역 끝은 아래에서 판정
class Exe:
    def __init__(s,E):
        s.o=open('orig/SLPS_009.79','rb').read(); s.d=bytearray(s.o); s.E=E
        n=E.n; s.free=[[0x1059a0+2*n+3&~3,0x106a78],[0x116cd4+32*n,0x127a54]]
        for i,c in enumerate(E.codes): struct.pack_into('<H',s.d,0x1059a0+2*i,c); s.d[0x116cd4+32*i:0x116cd4+32*i+32]=E.glyph[i]
        for a in s.free: s.d[a[0]:a[1]]=bytes(a[1]-a[0])
        for a,old in((0x800e6224,0x2406086b),(0x80042a48,None),(0x80042c3c,None)):
            w=s.w(a); assert w&0xffff in(0x86b,0x86c),hex(w); s.sw(a,w&0xffff0000|(n-(0x86c-(w&0xffff))))
    def w(s,a): return struct.unpack_from('<I',s.d,a-B)[0]
    def sw(s,a,v): struct.pack_into('<I',s.d,a-B,v)
    def alloc(s,b,al=4):
        for r in s.free[::-1]:
            p=r[0]+al-1&~(al-1)
            if p+len(b)<=r[1]: s.d[p:p+len(b)]=b; r[0]=p+len(b); return p+B
        raise Exception('공간 부족')
    def code(s,t,size):
        a=s.alloc(bytes(size)); b=asm(t,a); assert len(b)<=size,len(b); s.d[a-B:a-B+len(b)]=b; return a
    # ---- 참조 찾기(흐름 추적) ----
    def scan(s):
        o=s.o; N=0x100000; W=struct.unpack_from('<%dI'%(N//4),o,0)
        s.uses={}   # lui주소 → [(명령,대상)]
        for i in range(0x200,N//4):
            w=W[i]
            if w>>26!=15: continue
            r=w>>16&31;hi=(w&0xffff)<<16
            if not 0x8001<=w&0xffff<=0x8015: continue
            seen=set();U=[];st=[(i+1,0)]
            # 지연 슬롯에 lui가 있으면 분기 대상도
            pw=W[i-1];pop=pw>>26
            if pop in(1,4,5,6,7): st.append((i+(pw&0xffff)-(0x10000 if pw&0x8000 else 0),0))
            elif pop==2: st=[(((pw&0x3ffffff)<<2|0x80000000)-B>>2,0)]
            elif pop==3 or (pop==0 and pw&63 in(8,9)): st=[(i+1,0)]
            while st:
                j,dep=st.pop()
                while 0x200<=j<len(W) and j not in seen and dep<400:
                    seen.add(j);dep+=1;x=W[j];op=x>>26;rs=x>>21&31;rt=x>>16&31;im=x&0xffff;si=im-65536 if im&32768 else im
                    dead=False
                    if op in(9,13) or op>=32:
                        if rs==r: U.append((j*4+B,(hi+(im if op==13 else si))&0xffffffff,op))
                        if rt==r and op<40: dead=True
                    elif op in(8,10,11,12,14,15) and rt==r: dead=True
                    elif op==0 and (x>>11&31)==r and x&63 not in(8,): dead=True
                    if op in(1,4,5,6,7) or op in(2,3) or (op==0 and x&63 in(8,9)):
                        # 지연 슬롯 처리
                        y=W[j+1];yo=y>>26;ys=y>>21&31;yt=y>>16&31;yi=y&0xffff
                        if (yo in(9,13) or yo>=32) and ys==r and j+1 not in seen:
                            U.append(((j+1)*4+B,(hi+(yi if yo==13 or yi<32768 else yi-65536))&0xffffffff,yo)); 
                        dl=(yo in(8,9,10,11,12,13,14,15) or 32<=yo<40) and yt==r or (yo==0 and (y>>11&31)==r and y)
                        if dl: dead=True
                        if dead: break
                        if op in(1,4,5,6,7): st.append((j+1+si,dep)); j+=2; continue
                        if op==2: j=((x&0x3ffffff)<<2|0x80000000)-B>>2; continue
                        if op==3 or (op==0 and x&63==9):
                            if r in range(16,24) or r==30: j+=2; continue
                            break
                        break
                    if dead: break
                    j+=1
            s.uses[i*4+B]=sorted(set(U))
        s.byt={}
        for l,U in s.uses.items():
            for a,t,op in U: s.byt.setdefault(t,[]).append((a,l,op))
        s.ptr={}
        for i,w in enumerate(struct.unpack_from('<%dI'%(len(o)//4),o,0)):
            if i>=0x200 and 0x80010000<=w<0x80153000 and not 0x1059a0<=i*4<0x10a600 and not 0x116cd4<=i*4<0x129e80 and not 0x129ec4<=i*4<0x12ecc8: s.ptr.setdefault(w,[]).append(i*4)
    def strings(s,ko):
        s.scan(); d=s.d;o=s.o
        S={}   # 파일오프셋 → (길이,용량,새바이트)
        for a,t in ko.items():
            z=o.index(0,a); end=z+1
            while end%4 and o[end]==0: end+=1
            S[a]=(z-a,end-a-1,s.E.text(t))
        starts=sorted(S)
        import bisect
        def owner(v):
            v-=B; i=bisect.bisect_right(starts,v)-1
            if i>=0 and v<=starts[i]+S[starts[i]][0]: return starts[i],v-starts[i]
        move={a for a in S if len(S[a][2])>S[a][1]}
        # lui 공유 묶음
        while 1:
            add=set()
            for l,U in s.uses.items():
                ow=[owner(t) for a,t,op in U]
                if any(x and x[0] in move for x in ow):
                    for x,(a,t,op) in zip(ow,U):
                        if x is None: raise Exception('공유 lui에 문자열 아닌 대상 %x %x→%x'%(l,a,t))
                        if x[0] not in move: add.add(x[0])
            if not add: break
            move|=add
        new={};pool={}
        for a in sorted(move):
            b=S[a][2]
            if b not in pool: pool[b]=s.alloc(b+b'\0',1)
            new[a]=pool[b]
        s.moved=len(move)
        for a in S:
            L,cap,b=S[a]
            if a in move:   # 놓친 참조 대비: 잘린 글을 남김
                k=0
                while k<len(b) and k+(2 if b[k]>=0x80 else 1)<=cap: k+=2 if b[k]>=0x80 else 1
                b=b[:k]
            d[a:a+cap+1]=b.ljust(cap+1,b'\0')
        cnt=0;PL=[]
        for l,U in s.uses.items():
            hs=set()
            for a,t,op in U:
                x=owner(t)
                if x and x[0] in move:
                    n=new[x[0]]+x[1]
                    if x[1] and op in(9,13): print('중간 참조',hex(a),hex(t))
                    h=(n+0x8000)>>16 if op!=13 else n>>16
                    hs.add(h); s.sw(a,s.w(a)&0xffff0000|n&0xffff); cnt+=1
            if hs:
                assert len(hs)==1,(hex(l),hs); s.sw(l,s.w(l)&0xffff0000|hs.pop())
        for a in move:
            for p in s.ptr.get(a+B,()): PL.append(p); struct.pack_into('<I',d,p,new[a]); cnt+=1
            if not s.ptr.get(a+B) and not s.byt.get(a+B): print('참조 없음',hex(a))
        s.new=new; print("포인터 위치",[hex(p) for p in sorted(PL)])
        print('재배치',len(move),'참조',cnt,'남은 공간',[r[1]-r[0] for r in s.free])
    def hooks(s,D):
        # 압축 사전
        blob=b'\0';of=[0]*224
        for c,e in D.items(): of[c-32]=len(blob); blob+=e+b'\0'
        dic=s.alloc(blob,1); tab=s.alloc(struct.pack('<224H',*of))
        hi=lambda a:(a+0x8000)>>16
        lo=lambda a:(a&0xffff)-(0x10000 if a&0x8000 else 0)
        out=s.code(f'''
        addiu $sp,$sp,-0x20
        sw $ra,0x1c($sp)
        sw $s1,0x18($sp)
        sll $t0,$a0,1
        lui $t1,{hi(tab-64)}
        addu $t1,$t1,$t0
        lhu $t2,{lo(tab-64)}($t1)
        nop
        beqz $t2,lit
        lui $s1,{hi(dic)}
        addiu $s1,$s1,{lo(dic)}
        addu $s1,$s1,$t2
        lbu $a0,0($s1)
        nop
        loop:
        jal 0x8001f7dc
        addiu $s1,$s1,1
        lbu $a0,0($s1)
        nop
        bnez $a0,loop
        nop
        b done
        nop
        lit:
        jal 0x8001f7dc
        nop
        andi $v0,$s0,0xff
        addiu $v1,$v0,-0x80
        sltiu $v1,$v1,0x20
        bnez $v1,two
        addiu $v1,$v0,-0xe0
        andi $v1,$v1,0xff
        sltiu $v1,$v1,0x1d
        beqz $v1,done
        nop
        two:
        jal 0x8001f778
        nop
        jal 0x8001f7dc
        andi $a0,$v0,0xff
        done:
        lw $ra,0x1c($sp)
        lw $s1,0x18($sp)
        addiu $sp,$sp,0x20
        jr $ra
        nop
        ''',200)
        s.put(0x80020a70,f'jal {out}\nnop\nj 0x80020acc\nnop')
        jt=s.alloc(b''.join(struct.pack('<H',s.E.map[c]) for c in JVAR),2); last=s.alloc(bytes(4))
        h=s.code(f'''
        andi $t4,$a0,0xffff
        ori $t6,$zero,0x8740
        subu $t5,$t4,$t6
        sltiu $t6,$t5,8
        beqz $t6,store
        lui $t7,{hi(last)}
        lhu $t8,{lo(last)}($t7)
        nop
        sltiu $t6,$t8,0x100
        beqz $t6,han
        addiu $t6,$t8,-0x30
        sltiu $t9,$t6,10
        beqz $t9,pick
        ori $t8,$zero,0x1cb
        srlv $t9,$t8,$t6
        b pick
        andi $t9,$t9,1
        han:
        ori $t6,$zero,0x8840
        sltu $t6,$t8,$t6
        bnez $t6,pick
        move $t9,$zero
        andi $t9,$t8,3
        sltu $t9,$zero,$t9
        pick:
        or $t5,$t5,$t9
        sll $t5,$t5,1
        lui $t6,{hi(jt)}
        addu $t6,$t6,$t5
        lhu $a0,{lo(jt)}($t6)
        nop
        andi $t4,$a0,0xffff
        store:
        sh $t4,{lo(last)}($t7)
        addiu $sp,$sp,-0x28
        j 0x800e6220
        move $t0,$zero
        ''',200)
        s.put(0x800e6218,f'j {h}\nnop')
        h2=s.code(f'''
        andi $t4,$a0,0xff
        lui $t7,{hi(last)}
        sh $t4,{lo(last)}($t7)
        addiu $sp,$sp,-0x50
        j 0x800e6334
        sw $a1,0x54($sp)
        ''',32)
        s.put(0x800e632c,f'j {h2}\nnop')
    def put(s,a,t):
        b=asm(t,a); s.d[a-B:a-B+len(b)]=b
def ui(x):
    """이름 입력·초성 검색·숨은 이름을 한글에 맞춤"""
    E=x.E;P=x.put
    def h(a,v): struct.pack_into('<%dH'%len(v),x.d,a-B,*v)
    M=E.map
    # --- 이름 입력 ---
    n=len(E.han); st=[n*i//48 for i in range(49)]
    assert max(b-a for a,b in zip(st,st[1:]))<=50
    seg=[(M[E.han[a]],M[E.han[b-1]],b-a) for a,b in zip(st,st[1:])]
    al=[c for c in E.codes if M['０']<=c<=M['Ｚ']]; sy=[c for c in E.codes if 0x8140<=c<M['０']]
    T=seg[:44]+[(al[0],al[-1],len(al)),(sy[0],sy[-1],len(sy))]+seg[44:]
    assert len(T)==50 and len(sy)<=50
    h(0x8010e630,[t[2] for t in T]); h(0x8010e698,[t[1] for t in T]); h(0x8010e6fc,[t[0] for t in T])
    h(0x8010e760,[t[0] for t in seg]+[0x8140]*2)
    P(0x80042cd0,'b 0x80042d14\nnop')
    P(0x8003eb3c,'sb $zero,0x10($sp)\naddiu $v0,$zero,1')   # 읽기 입력 생략
    P(0x80043348,"""sltiu $v0,$v1,0x2e
        bnez $v0,0x800433a8
        andi $v0,$s1,0xffff
        bnez $v0,0x800433a8
        addiu $a1,$zero,1
        lui $a0,0x8011
        lw $a0,-0x2fd4($a0)
        j 0x800433b8
        move $a2,$zero""")
    P(0x80044018,"""lui $v0,0x8011
        lhu $v0,-0x19da($v0)
        andi $v1,$s0,0xffff
        lui $at,0x8011
        sh $v0,-0x1a00($at)
        sltiu $v0,$v1,48
        bnez $v0,ok
        lui $at,0x8011
        sh $zero,-0x19e4($at)
        j 0x80044180
        addiu $v0,$zero,2
        ok:
        sltiu $v0,$v1,44
        bnez $v0,st
        nop
        addiu $v1,$v1,2
        st:
        j 0x800440b4
        sh $v1,-0x19e4($at)""")
    half(x)
    # --- 숨은 이름 ---
    nm=b''.join(E.text(t).ljust(10,b'\0') for t in('노부나가','도키치','유비현덕','사쿠라코'))
    t=x.alloc(nm,2); hi=(t+0x8000)>>16; lo=(t&0xffff)-(0x10000 if t&0x8000 else 0)
    P(0x8003ebd8,f"""lui $v0,0x8011
        lhu $v0,-0x1adc($v0)
        nop
        bnez $v0,0x8003ee50
        move $v0,$zero
        lui $a1,{hi}
        addiu $a1,$a1,{lo}
        move $t0,$zero
        k:
        move $t1,$zero
        c:
        addu $t2,$a0,$t1
        addu $t3,$a1,$t1
        lbu $t2,0($t2)
        lbu $t3,0($t3)
        nop
        bne $t2,$t3,nx
        nop
        beqz $t2,hit
        nop
        b c
        addiu $t1,$t1,1
        nx:
        addiu $t0,$t0,1
        sltiu $v0,$t0,4
        beqz $v0,0x8003ee50
        move $v0,$zero
        b k
        addiu $a1,$a1,10
        hit:
        sll $t0,$t0,1
        lui $at,0x8011
        addu $at,$at,$t0
        addiu $v0,$zero,1
        j 0x8003ee50
        sh $v0,-0x1ae4($at)""")
    # --- 초성 검색 ---
    lab=0x8013f0f4; blank=0x8001686c
    x.d[blank-B:blank-B+4]=b'\x81\x40\0\0'
    for i in range(50):
        if i<14:
            p=x.alloc(E.ch(JAMO[i])+b'\0\0'); struct.pack_into('<I',x.d,lab-B+4*i,p)
        else: struct.pack_into('<I',x.d,lab-B+4*i,blank)
    h(0x8013f090,x.rng[:50])
    mask=sum(1<<i for i in range(14) if x.rng[i]!=x.rng[i+1])
    for site,reg,dis,ok,ld in((0x800f0abc,'$s0',0x800f0b4c,0x800f0be0,'move $a2,$zero'),(0x800f0d1c,'$a1',0x800f0dac,0x800f1018,'ori $v0,$zero,0xffff'),(0x800f0e00,'$s0',0x800f0e90,0x800f0f24,'move $a2,$zero')):
        pre='andi $a1,$s2,0xffff\nori $v0,$zero,0xffff\nbeq $a1,$v0,0x800f1018\nnop\n' if reg=='$a1' else ''   # 0xffff=취소
        a1='' if reg=='$a1' else 'addiu $a1,$zero,1'
        P(site,pre+f"""sltiu $v0,{reg},14
        beqz $v0,{dis:#x}
        ori $v1,$zero,{mask}
        srlv $v1,$v1,{reg}
        andi $v1,$v1,1
        beqz $v1,{dis:#x}
        {a1 or 'nop'}
        j {ok:#x}
        {ld}""")
        if a1: P(site,f"""addiu $a1,$zero,1
        sltiu $v0,{reg},14
        beqz $v0,{dis:#x}
        ori $v1,$zero,{mask}
        srlv $v1,$v1,{reg}
        andi $v1,$v1,1
        beqz $v1,{dis:#x}
        nop
        j {ok:#x}
        {ld}""")
    # 무장 편집: 이름 첫 글자의 초성으로 비교
    b=[0]*15; 
    for i in range(14): b[i]=min(M[c] for c in E.han if ini(c)==i)
    b[14]=0xeb00; tb=x.alloc(struct.pack('<15H',*b),2); hi=(tb+0x8000)>>16; lo=(tb&0xffff)-(0x10000 if tb&0x8000 else 0)
    f=x.code(f"""addiu $sp,$sp,-0x20
        sw $ra,0x18($sp)
        jal 0x80020d9c
        sw $a1,0x14($sp)
        lbu $t0,0($v0)
        lbu $t1,1($v0)
        lw $a1,0x14($sp)
        sll $t0,$t0,8
        or $t0,$t0,$t1
        lui $t2,{hi}
        sll $a1,$a1,1
        addu $t2,$t2,$a1
        lhu $t3,{lo}($t2)
        lhu $t4,{lo+2}($t2)
        sltu $v0,$t0,$t3
        bnez $v0,e
        sltu $v0,$t0,$t4
        xori $v0,$v0,1
        e:
        lw $ra,0x18($sp)
        addiu $sp,$sp,0x20
        jr $ra
        nop""",120)
    P(0x8008587c,f'jal {f}\nlhu $a1,0x320($sp)\nb 0x800858a4\nnop')
HALF={'[':(1,'''
......#.
#.....#.
#..####.
#.....#.
#..####.
#.....#.
####..#.
......#.
........
#.......
#.......
#.......
######..'''),'\\':(1,'''
.###..#.
#...#.#.
#...#.#.
.###..#.
......#.
#####.#.
..#.###.
..#...#.
........
.######.
......#.
.######.
.#......
.######.'''),']':(1,'''
.##...#.
#..#..#.
#..#..#.
#..#..#.
.##...#.
......#.
......#.
........
.######.
......#.
.######.
.#......
.######.'''),'_':(1,'''
....#.#.
###.#.#.
..#.#.#.
..#.#.#.
..#.###.
..#.#.#.
..#.#.#.
.#..#.#.
.#..#.#.
#...#.#.
#...#.#.
....#.#.
....#.#.''')}
def half(x):
    for c,(y,g) in HALF.items():
        b=bytearray(16)
        for i,l in enumerate(g.strip().split('\n')): b[y+i]=int(l.replace('.','0').replace('#','1'),2)
        a=0x801147a0-B+(ord(c)-32)*16; x.d[a:a+16]=b
def load_ko():
    ko={}
    for l in open('text/ko/exe.txt',encoding='utf8'):
        a,t=l.rstrip('\n').split('|',1); ko[int(a,16)]=t.replace('\\n','\n').replace('\\x1b','\x1b')
    return ko
def names(x):
    E=x.E;o=x.o;N=open('text/ko/names.txt',encoding='utf8').read().split(); M={}
    for i,n in enumerate(N):
        p=0x106a78+36*i; ja=o[p:p+9].split(b'\0')[0]; rd=o[p+9:p+20].split(b'\0')[0]
        M.setdefault(ja,[]).append((rd,n)); x.d[p:p+20]=E.text(n,False).ljust(20,b'\0')
    bio=dict((int(a),b) for a,b in (l.rstrip('\n').split('|',1) for l in open('text/ko/bio.txt',encoding='utf8') if '|' in l))
    T=0x8013_96c4-B; rec=[];miss=[]
    for i in range(454):
        r=bytearray(o[T+44*i:T+44*i+44]); ja=bytes(r[2:11]).split(b'\0')[0]
        assert struct.unpack_from('<H',r)[0]==i,(i,r[:2])
        c=M.get(ja) or ([(b'','오강')] if i==126 else None)
        if not c: miss.append((i,ja.decode('cp932'))); continue
        rd=bytes(r[11:24]).split(b'\0')[0]
        n=c[0][1]
        r[2:20]=E.text(n,False).ljust(18,b'\0'); rec.append((n,i,r,bio[i]))
    print('열전 이름 미대응',miss)
    rec.sort(key=lambda t:(t[0],t[1]))
    B4=b''
    for k,(n,i,r,b) in enumerate(rec):
        struct.pack_into('<H',r,0,k); x.d[T+44*k:T+44*k+44]=r
        L,m=wrap(b)
        if len(L)>4: print('열전 넘침',i,L)
        for q in range(4):
            t=E.text(L[q],False) if q<len(L) else b''; assert len(t)<28; B4+=t.ljust(28,b'\0')
    # 초성 칸
    cells=list(JAMO)
    rng=[0]
    for j in cells: rng.append(rng[-1]+sum(1 for n in rec if JAMO[ini(n[0][0])]==j))
    for i in range(43):      # 도시 이름 읽기(일본어) 제거
        p=0x10b975+30*i; n=o.index(0,p)-p; assert 1<n<8 and 0xa6<=o[p]<=0xdf; x.d[p:p+n]=bytes(n)
    x.cells=cells; x.rng=rng+[454]*(51-len(rng))
    return B4
