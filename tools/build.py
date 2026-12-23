# 전체 빌드: python tools/build.py  → ../… [KR] (Track 01).bin / .cue
import sys,os,shutil,struct,pickle,hashlib,glob,time
sys.path.insert(0,'tools')
from kenc import *
import bmsg,bexe
from disc import Writer
N='../Sangokushi IV with Power-Up Kit (Japan) (Rev 1)'
OUT=N+' [KR] (Track 01).bin'
def main():
    E=Enc(open('orig/SLPS_009.79','rb').read())
    key=hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob('text/ko/*.txt'))+['tools/bmsg.py','tools/komsg.py','tools/kenc.py'])).hexdigest()
    cf='build/msg.pkl'; os.makedirs('build',exist_ok=True)
    c=pickle.load(open(cf,'rb')) if os.path.exists(cf) else {}
    if c.get('k')!=key: R,D=bmsg.build(E); pickle.dump(dict(k=key,R=R,D=D),open(cf,'wb'))
    else: R,D=c['R'],c['D']
    x=bexe.Exe(E); x.hooks(D); bio=bexe.names(x); bexe.ui(x); x.strings(bexe.load_ko())
    s0=R[0]; assert len(s0)<=5946; x.d[0x128784:0x128784+5946]=s0.ljust(5946,b'\0')
    if not os.path.exists(OUT) or '-full' in sys.argv: shutil.copyfile(N+' (Track 01).bin',OUT)
    w=Writer(OUT)
    w.replace('/SLPS_009.79',bytes(x.d),False)
    assert len(bio)==50848; w.replace('/DATA/BFILEMSG.DAT',bio,False)
    # MSG 재배치
    lba=94756; P={p.rsplit('/',1)[1]:p for p in w.files if '/MSG/' in p}
    for k in P:
        if 'MSGDAT1' in k: w._update_dir(P[k],94756,2048)
        if k=='MSGSEC0.DAT': w._update_dir(P[k],94756,2048)
    lba+=1; w.wsec(94756,bytes(2048),last=True)
    for i in range(1,28):
        assert len(R[i])<=8192,(i,len(R[i]))
        w.write_at(P[f'MSGSEC{i}.DAT'],lba,R[i]); lba+=(len(R[i])+2047)//2048
    assert lba<=94837; print('MSG 끝',lba)
    for f in glob.glob('build/files/**/*.*',recursive=True):
        p='/'+os.path.relpath(f,'build/files').replace(os.sep,'/'); w.replace(p,open(f,'rb').read(),False); print(p)
    w.f.close()
    cue=open(N+'.cue',encoding='utf8').read().replace('(Rev 1) (Track 01)','(Rev 1) [KR] (Track 01)'); open(N+' [KR].cue','w',encoding='utf8',newline='\r\n').write(cue)
if __name__=='__main__': t=time.time(); main(); sys.path.insert(0,'tools/sub'); (os.environ.get('NOMV') or __import__('movie').apply(OUT)); print('%.1fs'%(time.time()-t))
