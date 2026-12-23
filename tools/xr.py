import struct,sys
o=open('orig/SLPS_009.79','rb').read()
def callers(t):
    t=[t] if isinstance(t,int) else t
    return [hex(j+0x8000f800) for j in range(0x800,len(o)-3,4) if (w:=struct.unpack_from('<I',o,j)[0])>>26==3 and ((w&0x3ffffff)<<2|0x80000000) in t]
def refs(a,b):
    hi={};L=[]
    for j in range(0x800,len(o)-3,4):
        w=struct.unpack_from('<I',o,j)[0];op=w>>26
        if op==15: hi[(w>>16)&31]=((w&0xffff)<<16,j)
        elif op in(9,32,33,35,36,37,40,41,43):
            r=(w>>21)&31
            if r in hi and j-hi[r][1]<60:
                i=w&0xffff;i-=(i&0x8000)*2
                if a<=hi[r][0]+i<b: L.append((hex(hi[r][0]+i),hex(j+0x8000f800)))
    return L
def func(a):
    a-=0x8000f800
    while struct.unpack_from('<I',o,a)[0]>>16!=0x27bd or not struct.unpack_from('<I',o,a)[0]&0x8000: a-=4
    return a+0x8000f800
if __name__=='__main__':
    for a in(0x80016a1e,0x80016600): 
        for r in refs(a,a+1): f=func(int(r[1],16)); print(r,hex(f),callers(f))
