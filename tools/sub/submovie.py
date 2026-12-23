# -*- coding: utf-8 -*-
"""동영상 한국어 자막을 빌드된 [KR] 디스크에 굽는다 (build.py 실행 후).

text/movie_subs.json: { "S100": [ {"s": 1.0, "e": 4.2, "ko": ["1줄", "2줄"], "jp": "..."}, ... ] }
원본 디스크에서 프레임을 읽어 자막을 합성하고, [KR] 디스크의 같은 파일 위치에 쓴다.
"""
import sys, io, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import iso, subinject as SI

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOP = os.path.dirname(HERE)
JP = os.path.join(TOP, 'Ginga Eiyuu Densetsu (Japan).bin')
KO = os.path.join(TOP, 'Ginga Eiyuu Densetsu (Japan) [KR].bin')
FPS = 15.0


def run(subs, only=None, ko=KO):
    KO = ko
    fj = {p: (l, sz) for p, l, sz, _, _ in iso.Disc(JP).walk()}
    fk = {p: (l, sz) for p, l, sz, _, _ in iso.Disc(KO).walk()}
    for nm, cues in subs.items():
        if only and nm not in only: continue
        key = [p for p in fj if p.endswith('/%s.STR' % nm)][0]
        lba, size = fj[key]; klba, ksize = fk[key]
        assert size == ksize, key
        nsec = size // 2048
        cs = sorted(cues, key=lambda c: c['s'])
        fc = [(max(1, int(c['s'] * FPS)), int(c['e'] * FPS), c['ko']) for c in cs]
        fc = [(a, min(b, fc[i + 1][0] - 1) if i + 1 < len(fc) else b, t)
              for i, (a, b, t) in enumerate(fc)]
        fc = [x for x in fc if x[1] >= x[0]]
        t0 = time.time()
        changed, fails = SI.patch_movie(JP, KO, lba, nsec, fc, None, FPS, out_lba=klba)
        print('  %-8s 자막 %d프레임, 실패 %d (%.0fs)' % (nm, changed, len(fails), time.time() - t0))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
    subs = json.load(open(os.path.join(HERE, 'text', 'movie_subs.json'), encoding='utf-8'))
    run(subs, set(sys.argv[1:]) or None)
    print('완료')
