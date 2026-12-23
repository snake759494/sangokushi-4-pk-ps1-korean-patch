import struct,sys
sys.path.insert(0,'tools')
d=open('orig/SLPS_009.79','rb').read(); B=0x8000f800
tg={0x800209a8:'9a8',0x80020b0c:'b0c',0x80020b30:'b30',0x80020b54:'b54',0x80020b78:'b78',0x80020ba0:'ba0'}
W=[struct.unpack_from('<I',d,i)[0] for i in range(0x800,len(d)-3,4)]
from collections import defaultdict
R=defaultdict(list)
for i,w in enumerate(W):
    if w>>26==3:
        t=0x80000000|(w&0x3ffffff)<<2
        if t in tg:
            v=None
            for k in [i+1]+list(range(i-1,i-14,-1)):
                x=W[k]
                if x>>16 in(0x2404,0x3404): v=x&0xffff;break   # li a0
            R[v].append((hex(i*4+0x80010000),tg[t]))
print({k:v for k,v in sorted(R.items(),key=lambda x:(x[0] or 0)) if k is None or k<1000})
print(len(R),sorted(k for k in R if k and k>=1000))
