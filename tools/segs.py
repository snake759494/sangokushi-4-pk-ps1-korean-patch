# 메시지를 세그먼트로: 앞쪽 조건/점프 토큰(prefix) + 본문. 본문 토큰 축약: {C25}=서브메시지, {2d}=02 02 64, 그 외 {~hex}
import sys,re
sys.path.insert(0,'tools')
import msg
def body(tk):
    s=''
    for x in tk:
        if x[0]=='t': s+=x[1]
        else:
            b=x[1]
            if b[:2]==b'\1C': s+='{C%d}'%(b[2]|b[3]<<8)
            elif b[0]==2 and len(b)==3 and b[2]==0x64: s+='{%dd}'%b[1] if b[1]<20 else '{~%s}'%b.hex()
            else: s+='{~%s}'%b.hex()
    return s
def split(F):
    R=[]
    for i,d in F.items():
        of=list(msg.messages(d))
        for j,o in enumerate(of):
            e=min([x for x in of if x>o]+[len(d)])
            tk=msg.parse(d,o,e); seg=[];cur=[]
            for x in tk:
                if x[0]=='e': seg.append(cur);cur=[]
                else: cur.append(x)
            if cur: seg.append(cur+[('NOEND',b'')])
            out=[]
            for s in seg:
                k=0
                while k<len(s) and s[k][0]=='c' and s[k][1][:2] in(b'\1I',b'\1S',b'\1J'): k+=1
                out.append((b''.join(x[1] for x in s[:k]),body([x for x in s[k:] if x[0]!='NOEND']),any(x[0]=='NOEND' for x in s)))
            R.append((i*1000+j,out))
    return R
if __name__=='__main__':
    R=split(msg.load()); seen={}; n=0
    from collections import Counter
    odd=Counter()
    f=open('text/seg.txt','w',encoding='utf8')
    for id,ss in R:
        l=[]
        for k,(p,b,ne) in enumerate(ss):
            if ne and b: print('noend',id,k,b[:40])
            for m in re.findall(r'\{~[^}]*\}',b): odd[m]+=1
            if b in seen or not re.sub(r'\{[^}]*\}','',b).strip(): continue
            seen[b]=(id,k); l.append('%d|%s'%(k,b.replace('\n','/')))
        if l: f.write('#%d\n'%id+'\n'.join(l)+'\n')
    print(len(seen),sum(len(re.sub(r'\{[^}]*\}','',b)) for b in seen),odd.most_common(40))
