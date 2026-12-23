# 원문 줄 수·폭과 번역 비교: ovl.py [전체]  (말풍선이 아닌 창 포함)
import sys,re;sys.path.insert(0,'tools')
from ov import T,cells
def row():
    for id,l in T.items():
        if 20<=id<94: continue
        for k,(p,b,t,ne) in enumerate(l):
            if not t: continue
            a=[cells(x,0) for x in re.split('\n',b)]; c=[cells(x,1) for x in t.replace('^','').split('/')]
            yield id,k,a,c,b,t
if __name__=='__main__':
    n=0
    for id,k,a,c,b,t in row():
        bad=(max(c)>max(a) and max(c)>24) or len(c)>len(a) or (len(a)==1 and max(a)>24)
        if bad: n+=1; print(id,k,a,c,repr(b)[:90],'→',t[:80])
    print(n)
