# 연속 촬영: sev.py 접두 초 간격 "선행명령" "매회 명령"
import sys,time,glob;sys.path.insert(0,'tools')
from ev import C
from ss import ss
from PIL import Image,ImageChops
p,sec,pre,each=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]
if pre: C(pre)
t=time.time();n=0;last=None
while time.time()-t<sec:
    f='%s%03d'%(p,n); ss(f); im=Image.open('scratch/ss/%s.png'%f)
    if last is None or sum(ImageChops.difference(im,last).convert('L').histogram()[40:])>800: n+=1; last=im
    C(each)
F=['scratch/ss/%s%03d.png'%(p,i) for i in range(n)];k=6;m=Image.new('RGB',(k*300,(len(F)+k-1)//k*206))
for i,f in enumerate(F): m.paste(Image.open(f).crop((15,0,335,240)).resize((296,204)),(i%k*300,i//k*206))
m.save('scratch/v.png'); print(n)
