import sys,glob,subprocess;sys.path.insert(0,'tools')
from iso import Disc
w=Disc(glob.glob('../*KR* (Track 01).bin')[0]);f={x[0]:x for x in w.walk()};n=w.read(f['/SLPS_009.79'][1],f['/SLPS_009.79'][2])
o=open(f'scratch/{sys.argv[1]}.exe','rb').read(); L=[];i=0x800
while i<len(n):
    if n[i]!=o[i]:
        j=i
        while j<len(n) and n[j:j+64]!=o[j:j+64] and j-i<8000: j+=64
        L.append((i,min(j,len(n))));i=j
    else: i+=1
print('주입',len(L),sum(b-a for a,b in L))
import socket
for q in range(0,len(L),40):
    c=socket.create_connection(('127.0.0.1',2394)); c.sendall(';'.join('wr %x %s'%(a+0x8000f800,n[a:b].hex()) for a,b in L[q:q+40]).encode()); c.recv(100)
