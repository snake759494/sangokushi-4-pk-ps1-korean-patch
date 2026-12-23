import sys;sys.path.insert(0,'tools')
from kenc import *
import numpy as np,collections
o=open('orig/SLPS_009.79','rb').read();E=Enc(o)
A=lambda c:np.unpackbits(np.frombuffer(render(c),'u1')).reshape(16,16)
S=4;bf=ImageFont.truetype(FONT,15*S)
def dil(m,r):
    for ax in(0,1):
        q=m.copy()
        for k in range(1,r+1):
            for g in(k,-k):
                z=np.roll(m,g,ax); q|=z
        m=q
    return m
def miss(c):
    a=A(c)>0; ys,xs=np.where(a); b=bf.getbbox(c)
    t=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(t).text((-b[0],-b[1]),c,font=bf,fill=255)
    h=Image.new('L',(24*S,24*S)); h.paste(t.resize(((xs.max()-xs.min()+1)*S,(ys.max()-ys.min()+1)*S)),(int(xs.min()+4)*S,int(ys.min()+4)*S))
    m=(np.array(h)>128)&~dil(np.kron(np.pad(a,4),np.ones((S,S)))>0,3)
    return m.sum()/(S*S)
if __name__=='__main__':
    R=sorted(((float(miss(c)),c) for c in E.han),reverse=True)
    used=collections.Counter(''.join(open(f,encoding='utf8').read() for f in glob.glob('text/ko/*.txt')))
    print([(c,round(m,1),used[c]) for m,c in R if m>.6][:150]); print(sum(m>.6 for m,_ in R),len(R))
    T=([c for m,c in R[:65]]+list('완안환황관원권왕괜괴좌화확과'))[:80]
    im=np.zeros((16*4,16*20),'u1')
    for i,c in enumerate(T): im[i//20*16:i//20*16+16,i%20*16:i%20*16+16]=A(c)
    Image.fromarray(255-255*im).resize((1280,256),0).save('scratch/f.png');print(''.join(T))
