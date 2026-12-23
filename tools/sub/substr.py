# -*- coding: utf-8 -*-
"""프레임에 자막을 굽고 MDEC 비트스트림을 다시 만든다.

핵심 원칙: **글자 블록은 절대 깎지 않는다.**
자막이 닿은 매크로블록은 손실 없이(dead=0, cut=64) 다시 인코딩하고,
넘치는 비트는 자막과 무관한 블록의 AC 계수를 직접 잘라서 만든다.
계수를 직접 자르므로 IDCT/DCT 왕복이 없어 배경에 새 왜곡이 생기지 않는다.
"""
import numpy as np
import mdec as M
import mdecimg as MI


def touched_mbs(mask, w, h):
    mw, mh = MI.mb_grid(w, h)
    out = []
    for my in range(mh):
        for mx in range(mw):
            sub = mask[my * 16:my * 16 + 16, mx * 16:mx * 16 + 16]
            if sub.size and sub.any(): out.append((mx, my))
    return out


def ac_bits(run, lv, esc):
    key = (run, abs(lv))
    return 22 if (esc or key not in M.ENC) else len(M.ENC[key]) + 1


def bits_of(blocks):
    """인코딩했을 때의 비트 수 (실제 인코딩 없이)"""
    n = 0
    for b in blocks:
        n += 12                      # DC 10 + EOB 2
        for run, lv, esc in b['ac']:
            n += ac_bits(run, lv, esc)
    return n


def split_mbs(tmask, fmask, w, h):
    """글자가 닿은 MB 와 그 밖의 변경 MB(띠) 로 나눈다."""
    text = set(touched_mbs(tmask, w, h))
    allm = touched_mbs(fmask if fmask is not None else tmask, w, h)
    bg = [m for m in allm if m not in text]
    return list(text), bg


def block_ids(mbs, w, h):
    """매크로블록 좌표 -> 블록 인덱스 집합 (MB 당 6블록, 열 우선)"""
    mw, mh = MI.mb_grid(w, h)
    out = set()
    for (mx, my) in mbs:
        i = mx * mh + my
        out.update(range(i * 6, i * 6 + 6))
    return out


def rebuild(blocks, w, h, qscale, img, text_mbs, bg_mbs=(),
            td=0, tc=64, bd=0, bc=64):
    """글자 블록(과 띠 블록)을 그림에서 다시 인코딩한다."""
    mw, mh = MI.mb_grid(w, h)
    out = list(blocks)
    pad = np.zeros((mh * 16, mw * 16, 3), np.uint8)
    pad[:h, :w] = img
    idx = {(mx, my): (mx * mh + my) for mx in range(mw) for my in range(mh)}
    for grp, d, c in ((text_mbs, td, tc), (bg_mbs, bd, bc)):
        for (mx, my) in grp:
            i = idx[(mx, my)]
            out[i * 6:(i + 1) * 6] = MI.encode_macroblock(
                pad[my * 16:my * 16 + 16, mx * 16:mx * 16 + 16], qscale, d, c)
    return out


def prune_block(b, dead, cut):
    """AC 를 지그재그 위치/레벨 기준으로 잘라낸다 (DC 는 건드리지 않는다)."""
    pos = []
    p = 0
    for run, lv, esc in b['ac']:
        p += run + 1
        if p > 63: break
        if abs(lv) <= dead or p >= cut: continue
        pos.append((p, lv))
    if len(pos) == len(b['ac']): return b
    ac = []
    prev = 0
    for p, lv in pos:
        run = p - prev - 1
        prev = p
        ac.append((run, lv, 0 if (run, abs(lv)) in M.ENC else 1))
    return dict(dc=b['dc'], ac=ac)


def prune(blocks, protect, dead, cut):
    """protect 에 없는 블록만 잘라낸다."""
    if dead <= 0 and cut >= 64: return list(blocks)
    return [b if i in protect else prune_block(b, dead, cut)
            for i, b in enumerate(blocks)]


# 자막과 무관한 블록에서 깎는 정도 (dead=버릴 레벨 상한, cut=버릴 지그재그 위치)
# 고주파부터 잘라 눈에 띄지 않게 한다.
PSTEPS = [(0, 64), (0, 56), (0, 48), (0, 40), (0, 34), (0, 28), (0, 24), (0, 20),
          (0, 17), (0, 14), (1, 14), (1, 12), (1, 10), (2, 10), (2, 8), (3, 7),
          (4, 6),  (5, 5),  (6, 4),  (8, 4),  (10, 3), (14, 3), (20, 2), (32, 2),
          (48, 2), (64, 2), (999, 1)]

# 그래도 안 들어갈 때만 글자를 깎는다 (거의 쓰이지 않아야 한다)
TFALL = [(0, 64), (0, 40), (0, 28), (0, 20), (1, 16), (2, 12)]


def fit_frame(blocks, w, h, qscale, img, mask, budget, fmask=None, step=None):
    """반환 (비트스트림, 단계, 글자MB수).

    단계 0..len(PSTEPS)-1 = 배경만 감축(글자는 무손실).
    그 이상 = 글자까지 감축하는 최후 수단.
    """
    text, band = split_mbs(mask, fmask, w, h)
    cap = (budget - 10) * 8 - 10       # 끝의 10비트는 프레임 종단 마커 몫
    protect = block_ids(text, w, h) | block_ids(band, w, h)
    NP = len(PSTEPS)
    total = NP + len(TFALL) - 1

    def encode(nb):
        if bits_of(nb) > cap: return None
        bs = M.encode_blocks(nb, qscale, 2)
        return bs if len(bs) <= budget else None

    def at(k, base=None):
        if k < NP:
            b = base if base is not None else rebuild(
                blocks, w, h, qscale, img, text, band, 0, 64, 0, 64)
            return encode(prune(b, protect, *PSTEPS[k]))
        td, tc = TFALL[k - NP + 1]
        b = rebuild(blocks, w, h, qscale, img, text, band, td, tc, 0, 64)
        return encode(prune(b, protect, *PSTEPS[-1]))

    if step is not None:
        if not (0 <= step < total): return None, None, len(text)
        bs = at(step)
        return (bs, step, len(text)) if bs is not None else (None, None, len(text))

    base = rebuild(blocks, w, h, qscale, img, text, band, 0, 64, 0, 64)
    for k in range(NP):
        bs = at(k, base)
        if bs is not None: return bs, k, len(text)
    for k in range(NP, total):
        bs = at(k)
        if bs is not None: return bs, k, len(text)
    return None, None, len(text)
