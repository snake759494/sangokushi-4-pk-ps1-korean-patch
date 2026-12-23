# 이벤트 촬영: ev.py out.png 최대초 넘길차례수 ["선행 명령"] [화면당 대기]
# 메인 메뉴면 휴양(×→○)으로 차례를 넘기고, 그 밖에는 ○를 누르며 달라진 화면만 모음
import sys,socket,time
from PIL import Image,ImageChops,ImageStat
def C(x):
    s=socket.create_connection(('127.0.0.1',2394)); s.sendall(x.encode()); r=b''
    while (d:=s.recv(65536)): r+=d
    return r.decode()
def shot(f='scratch/_e.png'):
    C('shot '+f); im=Image.open(f).convert('RGB').resize((640,480),0); im.load(); return im
B=(150,386,538,428); T=Image.open('build/menu_tpl.png').convert('RGB').resize((640,480),0).crop(B)
def menu(im): return sum(ImageStat.Stat(ImageChops.difference(im.crop(B),T)).mean)/3<14
def sheet(L,out,k=5):
    if not L: return
    m=Image.new('RGB',(384*k,288*((len(L)+k-1)//k)))
    for i,im in enumerate(L): m.paste(im.resize((384,288),1),(i%k*384,i//k*288))
    m.save(out)
if __name__=='__main__':
    out,sec,turns=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
    w=float(sys.argv[5]) if len(sys.argv)>5 else 0.8
    if len(sys.argv)>4 and sys.argv[4]: C(sys.argv[4])
    L=[]; t0=time.time(); n=0; last=None
    while time.time()-t0<sec:
        im=shot()
        if menu(im):
            if n>=turns: print('끝: 메뉴'); break
            n+=1; C('k x 0.35;w 0.8;k o 0.35;w 0.6'); continue
        if last is None or sum(ImageChops.difference(im,last).convert('L').histogram()[40:])>1500: L.append(im)
        last=im; C(f'k o 0.35;w {w}')
        if len(L)%5==0: sheet(L,out)
    sheet(L,out); print('차례',n,'화면',len(L),'초',round(time.time()-t0),'날짜',C('rd 8011c1dc 4').strip())
