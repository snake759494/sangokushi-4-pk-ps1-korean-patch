import sys,time;sys.path.insert(0,'tools')
from ev import C,shot,menu
from ss import ss
D='k down 0.1;w 0.8;'
ss('02_menu'); C('k o 0.2;w 3'); ss('t1'); C(D*3); ss('03_scenario'); C('k o 0.2;w 4'); C(D); ss('04_ruler'); C('k o 0.2;w 2.5'); ss('t2'); C('k o 0.2;w 2.5'); ss('t3'); C('k up 0.1;w 0.8;'*2); t=time.time(); n=0
while time.time()-t<65:
    C('k o 0.2;w 1.5'); im=shot(); n+=1; ss('n%02d'%n)
    if menu(im): C('k f2 0.3;w 1'); ss('05_map'); print('메뉴'); break
