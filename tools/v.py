# 키 입력 후 화면 모아보기: python tools/v.py out.png "p x w1" "p down" ...  (각 인수 뒤 촬영)
import sys,subprocess,os
from PIL import Image
out=sys.argv[1];ims=[]
for i,c in enumerate(sys.argv[2:]):
    f=f'scratch/_v{i}.png'
    r=subprocess.run([sys.executable,'tools/c.py',f'{c};shot {f}'],capture_output=True,text=True)
    if os.path.exists(f): ims.append(Image.open(f).convert('RGB').resize((640,480),0)); os.remove(f)
    else: print(r.stdout[-300:])
n=len(ims);k=2 if n>1 else 1;m=Image.new('RGB',(640*k,480*((n+k-1)//k)))
for i,im in enumerate(ims): m.paste(im,(i%k*640,i//k*480))
m.save(out)
