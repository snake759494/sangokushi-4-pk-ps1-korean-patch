import sys;sys.path[:0]=['tools','tools/sub']
from movie import *
o=Image.new('RGB',(384*4,288*((sum(len(SUBS[n]) for n in sys.argv[2:])+3)//4)));i=0
for n in sys.argv[2:]:
    F=fr(n)
    for a,b,t in SUBS[n]:
        im=one2(*F[int((a+b)/2*15)]).astype(float); sh,tx=(z[...,None]/255. for z in subimg(t))
        im=im*(1-.85*sh)*(1-tx)+245*tx
        o.paste(Image.fromarray(im.clip(0,255).astype('u1')).resize((384,288),0),(i%4*384,i//4*288)); i+=1
o.save(sys.argv[1])
