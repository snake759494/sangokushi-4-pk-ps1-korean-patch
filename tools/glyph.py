# 16칸 한글 글리프 고르기: 같은 글꼴을 여러 크기·소수 위치로 그려, 고해상도 글자와 획 구조가 같은 것을 채택
import os,pickle,struct,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
FONT='../NanumSquareNeo-aLt.ttf'; CF='build/glyph.pkl'; S=6; N8=np.ones((3,3),int)
SZ=(15,14.75,14.5,14.25,14,15.25,15.5)
_f={}; _C=None
def ft(z): return _f.setdefault(z,ImageFont.truetype(FONT,z))
def crop(a):
    y,x=np.where(a); return a[y.min():y.max()+1,x.min():x.max()+1],(x.min(),y.min(),x.max()+1,y.max()+1)
def topo(a): return nd.label(a,N8)[1],nd.label(~np.pad(a,1))[1]
def cands(c,fine=False):
    out={}; F=[k/8 for k in range(8)] if fine else (0,.25,.5,.75)
    for z in ([13.75+k/8 for k in range(17)] if fine else SZ):
        for fx in F:
            for fy in F:
                g=Image.new('1',(26,26)); d=ImageDraw.Draw(g); d.fontmode='1'; d.text((4+fx,4+fy),c,font=ft(z),fill=1)
                a,b=crop(np.array(g)>0)
                if a.shape[0]>15 or a.shape[1]>15: continue
                out.setdefault((a.shape,a.tobytes()),(a,b,z,(fx,fy)))
    return list(out.values())
def best(c,fine=False):
    H=Image.new('L',(26*20,26*20)); ImageDraw.Draw(H).text((60,60),c,font=ft(15*20),fill=255); H,_=crop(np.array(H)>128); T=topo(H)
    L=[]
    for a,b,z,f in cands(c,fine):
        h,w=a.shape; t=topo(a); hi=np.array(Image.fromarray((H*255).astype('u1')).resize((w*S,h*S),Image.BOX))>128; lo=np.kron(a,np.ones((S,S)))>0
        d1=nd.distance_transform_cdt(~lo,'chessboard'); d2=nd.distance_transform_cdt(~hi,'chessboard')
        miss=np.maximum(0,d1[hi]-2).sum()/S**2; extra=np.maximum(0,d2[lo]-3).sum()/S**2
        thick=(a[1:,1:]&a[:-1,1:]&a[1:,:-1]&a[:-1,:-1]).sum()     # 2x2로 뭉친 곳
        L.append((3*abs(t[0]-T[0])+4*abs(t[1]-T[1])+miss+extra+.5*thick+.5*abs(z-15)+.4*(15-h if h<14 else 0),len(L),a,b,z,t))
    m=min(L,key=lambda q:q[:2])
    if not fine and (m[0]>5 or m[-1]!=T): return best(c,True)
    return m,T
def table(cs):
    global _C
    if _C is None: _C=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
    C=_C
    todo=[c for c in cs if c not in C]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: B=list(ex.map(best,todo,chunksize=20)) if len(todo)>40 else [best(c) for c in todo]
    for c,(m,T) in zip(todo,B):
        a,b,z,t=m[2:]
        n=Image.new('1',(26,26)); d=ImageDraw.Draw(n); d.fontmode='1'; bb=ft(15).getbbox(c); d.text((4+(16-(bb[2]-bb[0]))//2-bb[0],4),c,font=ft(15),fill=1); _,q=crop(np.array(n)>0)
        h,w=a.shape; x=max(0,min(15-w,round((q[0]+q[2]-w)/2)-4)); y=max(0,min(15-h,q[3]-5-h))
        g=np.zeros((16,16),bool); g[y:y+h,x:x+w]=a; C[c]=(np.packbits(g).tobytes(),float(m[0]),t==T,z)
    if todo:
        os.makedirs('build',exist_ok=True); pickle.dump(C,open(CF+'.tmp','wb')); os.replace(CF+'.tmp',CF)
    return C
