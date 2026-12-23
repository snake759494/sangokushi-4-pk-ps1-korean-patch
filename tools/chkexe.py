import re,sys
sys.path.insert(0,'tools')
e=open('orig/SLPS_009.79','rb').read()
import glob
src={}
for f in 'abcd':
    for l in open(f'scratch/s_{f}.txt',encoding='utf8'):
        m=re.match(r"(\w+) +(\d+) +(.*)",l)
        if m: src[int(m[1],16)]=eval(m[3])
ko={}
for l in open('text/ko/exe.txt',encoding='utf8'):
    a,t=l.rstrip('\n').split('|',1);a=int(a,16)
    if a in ko: print('dup',hex(a))
    ko[a]=t.replace('\\n','\n').replace('\\x1b','\x1b')
def tok(s): return re.findall(r'%[-0-9]*[a-z]|\x1b..',s)
for a,t in ko.items():
    o=e[a:e.index(b'\0',a)].decode('cp932','replace')
    if e[a-1]!=0 and a not in range(0x10b900,0x10c800): print('notstart',hex(a),o)
    if tok(o)!=tok(t): print('TOK',hex(a),repr(o),repr(t))
miss=[a for a in src if a not in ko]
if __name__=='__main__':
    print(len(ko),'missing',len(miss))
    for a in miss: print(hex(a)[2:],repr(src[a]))
