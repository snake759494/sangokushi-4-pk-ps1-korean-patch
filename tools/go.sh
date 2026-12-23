# 빌드 후 메뉴 상태에서 재시작: bash tools/go.sh [nobuild]  (상태저장 + 바뀐 EXE 바이트만 주입)
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
timeout 5 python tools/c.py quit >/dev/null 2>&1
[ "$1" = nobuild ] || python tools/build.py || exit 1
S=${2:-menu}
(nohup python tools/srv.py "../Sangokushi IV with Power-Up Kit (Japan) (Rev 1) [KR].cue" "$(cygpath -w "$PWD/scratch/$S.sav")" > scratch/srv.log 2>&1 &)
sleep 6; timeout 60 python tools/inj.py $S
