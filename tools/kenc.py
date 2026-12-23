# 한글 코드 배정·글리프·문자열 인코딩
import re,glob,struct
from PIL import Image,ImageDraw,ImageFont
B=0x8000f800
FONT='../NanumSquareNeo-aLt.ttf'
JOSA={'은':0x8740,'는':0x8740,'이':0x8742,'가':0x8742,'을':0x8744,'를':0x8744,'과':0x8746,'와':0x8746}
JVAR='는은가이를을와과'          # [코드][받침] 순서
JAMO='ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'
INI='ㄱㄱㄴㄷㄷㄹㅁㅂㅂㅅㅅㅇㅈㅈㅊㅋㅌㅍㅎ'
def ini(c): return JAMO.index(INI[(ord(c)-0xac00)//588])
def jong(c): return (ord(c)-0xac00)%28
SYM='　、。・？！～…（）［］「」『』％○●▲▼△▽□■☆★×＋－＝／：＆０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ年月日'
def used():
    s=set()
    for f in glob.glob('text/ko/*.txt'): s|=set(open(f,encoding='utf8').read())
    return s
def common():
    r=[]
    for a in range(0xb0,0xc9):
        for b in range(0xa1,0xff):
            c=bytes([a,b]).decode('euc-kr'); o=ord(c)-0xac00
            i,m,j=o//588,o//28%21,o%28
            if i in(1,4,8,10,13): continue            # 쌍자음
            if m in(3,7,10,15): continue               # ㅒㅖ제외(ㅖ는 아래) ㅙㅞ
            if j not in(0,1,4,8,16,17,19,21): continue
            r.append(c)
    return r+list('계례예폐혜')
class Enc:
    def __init__(s,exe,cap=1750):
        T=struct.unpack_from('<2156H',exe,0x1059a0); og={c:exe[0x116cd4+32*i:0x116cd4+32*i+32] for i,c in enumerate(T)}
        u=used(); han=sorted(x for x in u if '가'<=x<='힣'); s.need=len(han)
        han=set(han)|set(JVAR)
        syms=set(SYM)|{x for x in u if ord(x)>127 and not '가'<=x<='힣' and x not in JAMO and x not in'·\ufeff'}
        g={}; s.map={}
        for x in syms:
            if x=='▼': c=0xebfc
            else: c=int.from_bytes(x.encode('cp932'),'big')
            if c not in og: continue
            g[c]=og[c]; s.map[x]=c
        s.map['·']=s.map['・']
        room=cap-len(g)-14-len(han)
        for c in common():
            if room<=0: break
            if c not in han: han.add(c); room-=1
        s.han=sorted(han)
        import glyph; R=glyph.table(s.han+list(JAMO)); render=lambda c:R[c][0]
        # 자모(초성 검색용): 0x8750~
        c=0x8750
        for j in JAMO: s.map[j]=c; g[c]=render(j); c+=1
        c=0x8840
        def nxt(c):
            c+=1
            if c&0xff==0x7f: c+=1
            if c&0xff==0xfd: c=(c&0xff00)+0x140
            if c>>8==0xa0: c=0xe040
            return c
        for x in s.han:
            j=jong(x); want=(0,) if j==0 else (1,) if j==8 else (2,3)
            while c&3 not in want: c=nxt(c)
            assert c<0xeb00
            s.map[x]=c; g[c]=render(x); c=nxt(c)
        for c,x in((0xebf9,'전'),(0xebfa,'내'),(0xebfb,'군')): g[c]=circ(og[c],x)   # 원문자 戦·内·軍
        s.codes=sorted(g); s.glyph=[g[c] for c in s.codes]; s.n=len(s.codes)
    def ch(s,x):
        if ord(x)<128: return x.encode()
        return s.map[x].to_bytes(2,'big')
    def josa(s,t):
        t=re.sub(r'(%[-0-9]*[sdu]|\{[0-9][^}]*\}|\{C[^}]*\})(은|는|이|가|을|를|과|와)(?![가-힣])',lambda m:m[1]+chr(0xe000+JOSA[m[2]]-0x8740),t)
        return re.sub(r'\{(은|는|이|가|을|를|과|와)\}',lambda m:chr(0xe000+JOSA[m[1]]-0x8740),t)
    def text(s,t,j=True):
        if j: t=s.josa(t)
        return b''.join((0x8740+ord(x)-0xe000).to_bytes(2,'big') if 0xe000<=ord(x)<0xe010 else s.ch(x) for x in t)
def circ(o,x):
    """원본 원 테두리 안에 작은 글자(갈무리9)"""
    R=[o[2*y]<<8|o[2*y+1] for y in range(16)]; g=Image.new('1',(16,16)); f=ImageFont.truetype('fonts/Galmuri9.ttf',10); d=ImageDraw.Draw(g); d.fontmode='1'
    b=d.textbbox((0,0),x,font=f); t=Image.new('1',(16,16)); q=ImageDraw.Draw(t); q.fontmode='1'; q.text((2,2),x,font=f,fill=1); t=t.crop(t.getbbox())
    ring=set()
    # 원 테두리 = 바깥에서 이어진 첫 픽셀들
    P={(i,y) for y in range(16) for i in range(16) if R[y]>>(15-i)&1}; xs=[i for i,_ in P]; ys=[y for _,y in P]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    for y in range(y0,y1+1):
        l=[i for i in range(16) if (i,y) in P]; ring|={(l[0],y),(l[-1],y)}
    for i in range(x0,x1+1):
        l=[y for y in range(16) if (i,y) in P]; ring|={(i,l[0]),(i,l[-1])}
    ring={(i,y) for i,y in ring if ((i-(x0+x1)/2)**2+(y-(y0+y1)/2)**2)**.5>5.6}
    for z in ring: g.putpixel(z,1)
    g.paste(1,((x0+x1+2-t.width)//2,(y0+y1+2-t.height)//2),t)
    return b''.join(struct.pack('>H',sum((1<<(15-i)) if g.getpixel((i,y)) else 0 for i in range(16))) for y in range(16))
def render(c):
    """16x16 1비트 글리프(획이 빠지지 않는 것을 glyph.py가 고름)"""
    import glyph
    return glyph.table([c])[c][0]
if __name__=='__main__':
    e=open('orig/SLPS_009.79','rb').read(); E=Enc(e); print(E.need,len(E.han),E.n,hex(max(E.codes[:-1])),'빈공간',(2156-E.n)*32,(2156-E.n)*2)
    print(len(common()))
