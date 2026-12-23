import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SRC=os.path.join(W,'..','Sangokushi IV with Power-Up Kit (Japan) (Rev 1) (Track 01).bin')
d=Disc(SRC)
for p,l,sz,_,_ in d.walk():
    if p.endswith('.DA') or 'STR/' in p or 'SOUND' in p: continue
    o=os.path.join(W,'orig')+p; os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d.read(l,sz))
