import re
o=open('orig/SLPS_009.79','rb').read()
def w(t):
    t=re.sub(r'\{[^}]*\}','을',re.sub('\x1bC.','',t)); t=re.sub(r'%-?0?(\d+)[sdu]',lambda m:'x'*int(m[1]),t); t=re.sub(r'%[du]','xxx',t)
    t=re.sub(r'%s$','x'*8,t,flags=re.M).replace('%s','x'*5)
    return [sum(1 if ord(c)<128 else 2 for c in l) for l in t.split('\n')]
n=0
for l in open('text/ko/exe.txt',encoding='utf8'):
    a,t=l.rstrip('\n').split('|',1); a=int(a,16); t=t.replace('\\n','\n').replace('\\x1b','\x1b'); j=o[a:o.index(b'\0',a)].decode('cp932','replace'); W=w(t);J=w(j)
    if max(W)>26: n+=1; print(hex(a)[2:],W,J,repr(t),repr(j))
print(n)
