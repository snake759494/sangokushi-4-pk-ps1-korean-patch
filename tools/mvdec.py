import sys,glob,os,time
sys.path[:0]=['tools','tools/sub']
import numpy as np, subinject as SI, mdec as M, mdecimg as MI
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
BIN=glob.glob('../*(Rev 1) (Track 01).bin')[0]
MV={'op':(27341,42788864//2048),'ti':(73381,6150144//2048)}
def one(a):
    info,buf=a
    exp=300*6; h,b=M.decode_frame(buf,exp)
    if len(b)<exp: b=list(b)+[dict(dc=0,ac=[]) for _ in range(exp-len(b))]
    return np.clip(MI.decode_image(b,320,240,h['qscale']),0,255).astype('u1'),h['qscale'],len(buf),info['nbytes']
def dec(k,sel,binp=BIN):
    fr=[(i,b) for _,i,b in SI.frame_sectors(binp,*MV[k])]
    sel=[n for n in sel if n<=len(fr)]
    with ProcessPoolExecutor(2) as ex: return sel,list(ex.map(one,[fr[n-1] for n in sel],chunksize=2))
if __name__=='__main__':
    k,a,b,s,out=sys.argv[1:6]; sc=float(sys.argv[6]) if len(sys.argv)>6 else .5; binp=sys.argv[7] if len(sys.argv)>7 else BIN
    t=time.time(); sel,r=dec(k,range(int(a),int(b)+1,int(s)),binp)
    w,h=int(320*sc),int(240*sc); c=max(1,1280//w); o=Image.new('RGB',(c*w,-(-len(r)//c)*h)); d=ImageDraw.Draw(o)
    for i,(n,x) in enumerate(zip(sel,r)): o.paste(Image.fromarray(x[0]).resize((w,h)),(i%c*w,i//c*h)); d.text((i%c*w+2,i//c*h+2),f'{n} q{x[1]} {x[3]}',fill=(255,255,0))
    o.save(out); print(len(r),round(time.time()-t,1))
