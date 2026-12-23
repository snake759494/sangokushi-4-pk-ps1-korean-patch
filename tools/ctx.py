import struct,re,sys
B=0x8000F800
e=open('orig/SLPS_009.79','rb').read()
S={}
for n in 'abcd':
    for l in open(f'scratch/s_{n}.txt',encoding='utf8'):
        m=re.match(r'(\S+) (\d+) (.*)',l)
        if m:
            S[int(m[1],16)+B]=eval(m[3])
W=struct.unpack('<%dI'%(len(e)//4),e)
refs={}
def scan(a0=0x9000,a1=0xfe000):
    out=[];hi={}
    for i in range(a0//4,a1//4):
        w=W[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff;si=im-65536 if im&32768 else im
        pc=i*4+B
        if op==15: hi[rt]=(im<<16,i)
        elif op in(9,13) and rs in hi and i-hi[rs][1]<200:
            v=(hi[rs][0]+(si if op==9 else im))&0xffffffff
            if v in S: out.append((pc,'s',v)); refs.setdefault(v,[]).append(('hl',hi[rs][1]*4+B,pc))
            if rt!=rs: pass
            if rt==rs: hi.pop(rs,None)
        elif op==3: out.append((pc,'c',(w&0x3ffffff)<<2|0x80000000))
        elif w==0x03e00008: out.append((pc,'r',0))
    return out
o=scan()
ptr={}
for i,w in enumerate(W):
    if w in S: ptr.setdefault(w,[]).append(i*4)
if __name__=='__main__':
    f=open('scratch/ctx.txt','w',encoding='utf8')
    buf=[]
    for pc,k,v in o:
        if k=='s': buf.append('%x:%r'%(v-B,S[v]))
        elif k=='c' and buf: f.write('%x %x | '%(pc,v)+' ; '.join(buf)+'\n'); buf=[]
        elif k=='r': 
            f.write(('RET '+' ; '.join(buf) if buf else '')+'--\n');buf=[]
    un=[v for v in S if v not in refs and v not in ptr]
    print(len(S),len(refs),len(ptr),len(un))
    print([ '%x %s'%(v-B,S[v]) for v in un if v-B<0x7300 or v-B>0xfe000][:300])
