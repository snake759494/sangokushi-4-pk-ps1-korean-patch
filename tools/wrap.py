def w(c): return 2 if ord(c)>0x7f else 1
def wid(s): return sum(map(w,s))
def wrap(t,W=27,N=4):
    L=['']
    for x in t.split(' '):
        if L[-1] and wid(L[-1])+1+wid(x)<=W: L[-1]+=' '+x
        elif not L[-1]: L[-1]=x
        else: L.append(x)
    if len(L)<=N and all(wid(l)<=W for l in L): return L,0
    # 글자 단위 줄바꿈
    L=['']
    for c in t:
        if wid(L[-1])+w(c)>W:
            if c==' ': L.append(''); continue
            if c in '.,)"' : 
                # 행두 금칙: 앞 글자를 데려감
                p=L[-1][-1]; L[-1]=L[-1][:-1]; L.append(p)
            else: L.append('')
        if c==' ' and not L[-1]: continue
        L[-1]+=c
    return L,1 if len(L)<=N else 2
