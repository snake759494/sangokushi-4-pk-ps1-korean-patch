# 모든 STR 동영상의 몽타주: python tools/mvall.py 이름 장수 out [폭] [시작 끝]
import sys;sys.path[:0]=['tools','tools/sub']
from mvdec import *
import iso
TAB={p.rsplit('/',1)[1][:-4]:(l,s//2048) for p,l,s,_,_ in iso.Disc(BIN).walk() if '_STR/' in p}
def fr(n,binp=BIN): return [(i,b) for _,i,b in SI.frame_sectors(binp,*TAB[n])]
def dimd(a):
    info,buf=a; w,h=info.get('w',320),info.get('h',240)
    return one2(info,buf)
def one2(info,buf):
    w=info.get('width') or info.get('w') or 320; h=info.get('height') or info.get('h') or 240
    e=(w+15)//16*((h+15)//16)*6; q,b=M.decode_frame(buf,e)
    b=list(b)+[dict(dc=0,ac=[]) for _ in range(e-len(b))]
    return np.clip(MI.decode_image(b,w,h,q['qscale']),0,255).astype('u1')
def go(a): 
    try: return dimd(a)
    except Exception as e: return repr(e)
if __name__=='__main__':
    names=sys.argv[1].split(',');N=int(sys.argv[2]);W=int(sys.argv[4]) if len(sys.argv)>4 else 160
    J=[];L=[]
    for n in names:
        F=fr(n);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (1,len(F));print(n,len(F),F[0][0])
        for k in np.unique(np.linspace(a,min(b,len(F)),N).astype(int)): J.append(F[k-1]);L.append(f'{n} {k}')
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(go,J,chunksize=4))
    H=W*3//4;c=1600//W;o=Image.new('RGB',(c*W,-(-len(R)//c)*H));d=ImageDraw.Draw(o)
    for i,(t,x) in enumerate(zip(L,R)):
        if isinstance(x,str): print(t,x);continue
        im=Image.fromarray(x);im.thumbnail((W,H)) if im.width>W else None;o.paste(im,(i%c*W,i//c*H));d.text((i%c*W+2,i//c*H+2),t,fill=(255,255,0))
    o.save(sys.argv[3])
