# 모든 lui+addiu/ori/load/store 참조를 (대상주소 → 명령 주소들)로
import struct
B=0x8000f800
def refs(d,lo=0x800,hi=None):
    hi=hi or len(d)-3; R={}; reg={}
    for o in range(lo,hi,4):
        w,=struct.unpack_from('<I',d,o); op=w>>26; rs=(w>>21)&31; rt=(w>>16)&31; im=w&0xffff; s=im-0x10000 if im&0x8000 else im
        if op==0xf: reg[rt]=(im<<16,o); continue
        if op in(9,0xd,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b) and rs in reg and o-reg[rs][1]<200:
            a=(reg[rs][0]+(im if op==0xd else s))&0xffffffff
            R.setdefault(a,[]).append((o+B,reg[rs][1]+B,op))
        if op in(9,0xd,8,0xc,0x20,0x21,0x23,0x24,0x25) and rt in reg and rt!=rs or (op in(9,0xd) and rt==rs): reg.pop(rt,None)
        if op==0 and ((w>>11)&31) in reg: reg.pop((w>>11)&31)
    return R
if __name__=='__main__':
    import sys
    R=refs(open('orig/SLPS_009.79','rb').read())
    a,b=int(sys.argv[1],16),int(sys.argv[2],16)
    for k in sorted(R):
        if a<=k<=b: print(hex(k),[(hex(x),hex(y),op) for x,y,op in R[k]][:12])
