# 스크린샷: ss.py 이름  (에뮬레이터 자체 촬영 → scratch/ss/이름.png)
import sys,time,glob,os;sys.path.insert(0,'tools')
from ev import C
from emu import SHOTS
from PIL import Image
def ss(n):
    for f in glob.glob(SHOTS+'/*'): os.remove(f)
    C('k shot 0.05')
    for j in range(100):
        time.sleep(.05); f=glob.glob(SHOTS+'/*')
        if f:
            try: im=Image.open(f[0]); im.load(); break
            except OSError: pass
    im=im.convert('RGB'); im.save('scratch/ss/%s.png'%n); os.remove(f[0]); return im.size
if __name__=='__main__': print(ss(sys.argv[1]))
