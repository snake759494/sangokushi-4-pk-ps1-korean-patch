# 말풍선 표시 상태로 진입(메인 메뉴 저장 상태에서)
import sys,time;sys.path.insert(0,'tools')
import bal
from ev import C
a,b=bal.install(); C('k f1 0.3;w 2;'+a); C('k x 0.35;w 0.8;k o 0.35;w 0.6')
t=time.time()
while time.time()-t<50:
    if C('rd %x 4'%(bal.BUF+0x38)).strip()[:4]=='4fab': C(b); print('진입',round(time.time()-t)); break
    C('k o 0.2;w 0.4')
else: print('실패')
