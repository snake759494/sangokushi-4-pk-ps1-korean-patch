# python strsheet.py NAME n out : STR 에서 n 프레임 균등 추출
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/sub']
import iso,mdec as M,mdecimg as MI,subinject as SI,strinfo as S
from PIL import Image,ImageDraw
W=H+'/..'; SRC=W+'/../Sangokushi IV with Power-Up Kit (Japan) (Rev 1) (Track 01).bin'
nm,n,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
F={p:(l,s) for p,l,s,_,_ in iso.Disc(SRC).walk()}; lba,sz=F['/F_STR/%s.STR'%nm]; ns=sz//2048
f=open(SRC,'rb'); ims=[]; tot=0
for k in range(n):
    p=int(ns*(k+.3)/n)
    # 다음 프레임 시작 찾기
    cur=None; buf=b''
    while p<ns:
        f.seek((lba+p)*2352); s=f.read(2352); p+=1
        if not S.is_video(s): continue
        h=S.vhdr(s)
        if h['cur']==0:
            if cur: break
            cur=h
        if cur: buf+=s[56:56+2016]
    if not cur: continue
    try:
        hd,bl=M.decode_frame(buf,((cur['w']+15)//16)*((cur['h']+15)//16)*6)
        ims.append((Image.fromarray(MI.decode_image(bl,cur['w'],cur['h'],hd['qscale'])),cur))
    except Exception as e: print(nm,p,repr(e))
print(nm,ns,len(ims),ims[0][1] if ims else '')
if ims:
    w,h=ims[0][0].size; c=6; o=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c)))
    for i,(im,q) in enumerate(ims):
        o.paste(im,(i%c*w,i//c*h)); ImageDraw.Draw(o).text((i%c*w+2,i//c*h),str(q.get('frame',i)),fill=(255,255,0))
    o.resize((o.width*2//3,o.height*2//3)).save(out)
