# 이미지 전수 검사용 시트: 원본(위)과 한글판(아래)을 나란히
import sys,glob,os;sys.path.insert(0,'tools')
from tim import *
from PIL import ImageDraw
def load(f,ko):
    p='build/files/'+f
    return open(p if ko and os.path.exists(p) else 'orig/'+f,'rb').read()
def sheet(f,ids,out,sc=3,W=1500,both=True):
    a=load(f,0);b=load(f,1);T=scan(a);x=y=rh=0;L=[]
    for i in ids:
        t=T[i];w,h=t['w']*sc,t['h']*sc;H=h*(2 if both else 1)+16
        if x+w>W:x=0;y+=rh;rh=0
        L.append((i,x,y,w,h));x+=w+6;rh=max(rh,H+6)
    o=Image.new('RGB',(W,y+rh),(60,0,90));d=ImageDraw.Draw(o)
    for i,x,y,w,h in L:
        d.text((x,y),str(i),fill=(255,255,0));o.paste(img(a,T[i]).resize((w,h),0),(x,y+12))
        if both:o.paste(img(b,T[i]).resize((w,h),0),(x,y+14+h))
    o.save(out);print(out,o.size)
if __name__=='__main__':
    f,r,out=sys.argv[1:4];sc=int(sys.argv[4]) if len(sys.argv)>4 else 3;ids=[]
    n=len(scan(load(f,0)))
    for q in r.split(','):
        u=q.split('-');ids+=range(int(u[0]),min(n,int(u[-1])+1))
    sheet(f,ids,out,sc,both='-one' not in sys.argv)
