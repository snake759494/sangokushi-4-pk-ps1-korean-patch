import sys,glob,os;sys.path.insert(0,'tools')
from multiprocessing import Pool
from cdsec import form1
from iso import Disc
A=glob.glob('../*(Rev 1) (Track 01).bin')[0];B=glob.glob('../*KR* (Track 01).bin')[0]
def part(r):
    a=open(A,'rb');b=open(B,'rb');n=bad=t=0
    a.seek(r[0]*2352);b.seek(r[0]*2352)
    for s0 in range(r[0],r[1],512):
        c=min(512,r[1]-s0); x=a.read(2352*c);y=b.read(2352*c); t+=len(x)//2352
        if x==y: continue
        for i in range(0,len(x),2352):
            p,q=x[i:i+2352],y[i:i+2352]
            if p!=q:
                n+=1; s=bytearray(q); form1(s); bad+=(bytes(s)!=q); bad+=p[:16]!=q[:16]
    return t,n,bad
if __name__=='__main__':
    T=os.path.getsize(A)//2352
    with Pool(3) as p: R=p.map(part,[(i,min(i+2048,T)) for i in range(0,T,2048)],1)
    t,n,bad=map(sum,zip(*R))
    print('섹터',t,'변경',n,'오류',bad,'크기같음',os.path.getsize(A)==os.path.getsize(B)); print(len(list(Disc(B).walk())),len(list(Disc(A).walk())))
