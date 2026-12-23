# 처음부터 부팅(백그라운드)
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
(nohup python tools/srv.py "../Sangokushi IV with Power-Up Kit (Japan) (Rev 1) [KR].cue" $1 > scratch/srv.log 2>&1 < /dev/null &) >/dev/null 2>&1
