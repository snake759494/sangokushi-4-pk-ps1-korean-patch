# 부팅 → 메뉴까지
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
bash tools/boot.sh; sleep 20
for i in $(seq 16); do timeout 60 python tools/c.py "k start 1.2;w 5;shot scratch/a.png" >/dev/null; python - <<'P' && exit 0
from PIL import Image;import sys
p=Image.open('scratch/a.png').convert('RGB');w,h=p.size;c=p.getpixel((int(w*.35),int(h*.42)));sys.exit(0 if c[0]==c[1]==c[2] and 120<c[0]<160 else 1)
P
done; echo 실패; exit 1
