# 군주 확인창("이대로 좋습니까?") 상태에서 메인 메뉴까지: newgame.py 위로누를횟수
import sys,time;sys.path.insert(0,'tools')
from ev import C,shot,sheet,menu
t=time.time();L=[];n=int(sys.argv[1])
if n: C('k o 0.25;w 2.5;'+'k up 0.15;w 0.9;'*n+'w 0.3');L.append(shot())
while time.time()-t<80:
    C('k o 0.35;w 1.5'); im=shot();L.append(im); sheet(L,'scratch/v.png',5)
    if menu(im): C('k f2 0.3;w 1'); print('메뉴',C('rd 8011c1dc 4')); break
