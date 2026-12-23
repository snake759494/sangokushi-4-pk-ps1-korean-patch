# 디스어셈블: dis.py 시작 명령수
import sys,capstone
o=open('orig/SLPS_009.79','rb').read()
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32|capstone.CS_MODE_LITTLE_ENDIAN)
def dis(a,n):
    for i in md.disasm(o[a-0x8000f800:a-0x8000f800+n*4],a):
        if i.mnemonic!='nop': print(hex(i.address)[4:],i.mnemonic,i.op_str.replace('$',''),end=' ; ')
    print()
if __name__=='__main__': dis(int(sys.argv[1],16),int(sys.argv[2]))
