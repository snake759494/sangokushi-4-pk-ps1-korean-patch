# python mont.py out scale maxw file[:a-b] ...
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from tim import *
from PIL import ImageDraw
def sheet(items,maxw,sc):
    x=y=rh=0; pos=[]
    for im,l in items:
        w,h=im.width*sc+4,im.height*sc+12
        if x+w>maxw: x=0;y+=rh;rh=0
        pos.append((x,y)); x+=w; rh=max(rh,h)
    o=Image.new('RGB',(maxw,y+rh),(60,0,60)); D=ImageDraw.Draw(o)
    for (im,l),(x,y) in zip(items,pos):
        o.paste(im.convert('RGB').resize((im.width*sc,im.height*sc),0),(x,y+10)); D.text((x,y-1),l,fill=(255,255,0))
    return o
if __name__=='__main__':
    out,sc,mw=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); it=[]
    for a in sys.argv[4:]:
        f,_,r=a.partition(':'); d=open('orig/'+f,'rb').read(); T=scan(d)
        lo,hi=(map(int,r.split('-')) if r else (0,999))
        for i,t in enumerate(T):
            if lo<=i<=hi:
                im=img(d,t)
                if im: it.append((im,str(i)))
    sheet(it,mw,sc).save(out)
