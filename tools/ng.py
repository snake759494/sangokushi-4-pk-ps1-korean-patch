# 시작 메뉴 → 새 게임 자동: ng.py 시나리오(0부터) 군주(0부터) [결과 그림]; 메인 메뉴 도달 시 f2 저장
import sys,time;sys.path.insert(0,'tools')
from ev import C,shot,sheet,menu
sc,lo=int(sys.argv[1]),int(sys.argv[2]);L=[];D='k down 0.1;w 0.8;'
def s(c): C(c);L.append(shot())
s('k o 0.2;w 3'); s(D*sc or 'w 0.1'); s('k o 0.2;w 4'); s(D*lo or 'w 0.1'); s('k o 0.2;w 2.5'); s('k o 0.2;w 2.5'); s('k up 0.1;w 0.8;'*(lo+1))
t=time.time()
while time.time()-t<65:
    C('k o 0.2;w 1.5');im=shot();L.append(im)
    if menu(im): C('k f2 0.3;w 1');print('메뉴',C('rd 8011c1dc 4'));break
sheet(L,sys.argv[3] if len(sys.argv)>3 else 'scratch/v.png',5)
