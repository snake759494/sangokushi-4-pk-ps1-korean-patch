# 시험용 RAM 치트: list | merge 나 남길군주… | rich 도시 | troops 도시
import sys,subprocess,struct
def C(s): return subprocess.run([sys.executable,'tools/c.py',s],capture_output=True,text=True).stdout
C('dump scratch/ram.bin');D=open('scratch/ram.bin','rb').read()
def rd(a,n): return D[a&0x1fffff:(a&0x1fffff)+n]
R=0x80120928;Y=0x8011fa08
r=[rd(R+56*i,56) for i in range(25)]
c=[rd(Y+90*i,90) for i in range(43)]
def chain(f):
    L=[]
    while f<43 and f not in L: L.append(f);f=c[f][0]
    return L
N=open('text/ko/names.txt',encoding='utf8').read().split()
own={}
for i,x in enumerate(r):
    q=struct.unpack_from('<H',x)[0]
    if q!=0xffff: own[i]=(q,chain(x[2]))
if sys.argv[1]=='list':
    for i,(q,L) in own.items(): print(i,q,L,r[i][3:20].hex())
    for i in range(43): print(i,[struct.unpack_from('<H',c[i],16+2*k)[0] for k in range(4)],end=' ')
if sys.argv[1]=='merge':
    me=int(sys.argv[2]);keep=[int(x) for x in sys.argv[3:]];last=own[me][1][-1];w=[]
    for i,(q,L) in own.items():
        if i==me or i in keep: continue
        if not L: w.append('wr %x ffffff'%(R+56*i)); continue
        w.append('wr %x %02x'%(Y+90*last,L[0]));last=L[-1];w.append('wr %x ffffff'%(R+56*i)) ;print('병합',i,L)
    w+=['wr %x %02x'%(Y+90*i+24,me) for L in [x[1] for x in own.values()] for i in L]
    C(';'.join(w))
if sys.argv[1]=='rich':
    for i in map(int,sys.argv[2:]): C('wr %x %s'%(Y+90*i+18,struct.pack('<3H',50000,60000,2000).hex()));print(rd(Y+90*i+16,24).hex())
