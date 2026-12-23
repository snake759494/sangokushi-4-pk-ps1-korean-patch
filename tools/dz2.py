import sys
from capstone import *
import sys;sys.path.insert(0,'tools')
from iso import Disc
import glob
w=Disc(glob.glob('../*KR* (Track 01).bin')[0]);f={x[0]:x for x in w.walk()};e=w.read(f['/SLPS_009.79'][1],f['/SLPS_009.79'][2])
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32);md.skipdata=True
for r in sys.argv[1:]:
    a,n=[int(x,16) for x in r.split(':')]; print('==')
    for i in md.disasm(e[a-0x8000f800:a-0x8000f800+n],a): print(hex(i.address)[4:],i.mnemonic,i.op_str)
