# TIM 파싱/렌더 (파일 안의 여러 TIM 연속 지원)
import struct,numpy as np
from PIL import Image
def scan(d):
    o=0; r=[]
    while o+8<=len(d):
        m,f=struct.unpack_from('<2I',d,o)
        if m!=0x10 or f&~0xf or (f&7)>3: o+=4; continue
        p=o+8; cl=None; bpp=[4,8,16,24][f&7]
        try:
            if f&8:
                n,cx,cy,cw,ch=struct.unpack_from('<I4H',d,p)
                if n!=12+cw*ch*2 or p+n>len(d): o+=4; continue
                cl=(p+12,cx,cy,cw,ch); p+=n
            n,x,y,w,h=struct.unpack_from('<I4H',d,p)
        except struct.error: break
        if n!=12+w*h*2 or p+n>len(d) or not w or not h: o+=4; continue
        r.append(dict(off=o,bpp=bpp,clut=cl,px=p+12,x=x,y=y,w=w*16//bpp,h=h,end=p+n)); o=p+n
    return r
def pal(d,t,k=0):
    o,cx,cy,cw,ch=t['clut']; n=16 if t['bpp']==4 else 256
    c=np.frombuffer(d,'<u2',cw*ch,o)[k*n:k*n+n]
    c=np.pad(c,(0,n-len(c))); return np.dstack([(c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8])[0].astype('u1')
def idx(d,t):
    n=t['w']*t['h']*t['bpp']//8; a=np.frombuffer(d,'u1',n,t['px'])
    if t['bpp']==4: a=np.stack([a&15,a>>4],1).reshape(-1)
    return a.reshape(t['h'],t['w'])
def img(d,t,k=0):
    if t['bpp']==16:
        c=np.frombuffer(d,'<u2',t['w']*t['h'],t['px']).reshape(t['h'],t['w'])
        return Image.fromarray(np.dstack([(c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8]).astype('u1'))
    if t['bpp']==24: return None
    if not t['clut']: return Image.fromarray(idx(d,t)*(17 if t['bpp']==4 else 1))
    return Image.fromarray(pal(d,t,k)[idx(d,t)])
if __name__=='__main__':
    import glob,sys
    for f in sorted(glob.glob('orig/GRP/*')+glob.glob('orig/HEXGRP/*')):
        d=open(f,'rb').read(); T=scan(d)
        print(f[5:],len(d),len(T),[(t['bpp'],t['w'],t['h'],t['clut'] and t['clut'][3:5],t['x'],t['y']) for t in T[:6]], 'rest',len(d)-(T[-1]['end'] if T else 0))
