import sys,capstone,struct
d=open('orig/SLPS_009.79','rb').read() if len(sys.argv)<4 else open(sys.argv[3],'rb').read()
a,n=int(sys.argv[1],16),int(sys.argv[2],16)
if n>0x80000000: n-=a
n=min(n,0x4000)
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32+capstone.CS_MODE_LITTLE_ENDIAN)
for x in range(a,a+n,4):
    r=list(md.disasm(d[x-0x8000f800:x-0x8000f800+4],x)); print('%x: %s'%(x,(r[0].mnemonic+' '+r[0].op_str) if r else '?'))
