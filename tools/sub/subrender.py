# -*- coding: utf-8 -*-
"""동영상 자막 렌더링 (브리간다인과 같은 형식).

게임 대사 글꼴(나눔스퀘어네오 15px, 1bpp)로 흰 글씨 + 검은 2픽셀 테두리를
프레임 하단 가운데에 그린다. 띠는 깔지 않는다.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FONT = os.path.join(ROOT, 'NanumSquareNeo-cBd.ttf')
SIZE = 15
GH = 15
LINE_GAP = 17
BOTTOM_MARGIN = 12
OUTLINE = 2
_ft = ImageFont.truetype(FONT, SIZE)


def text_mask(line):
    asc, desc = _ft.getmetrics()
    w = int(_ft.getlength(line)) + 2
    im = Image.new('L', (w, GH), 0)
    ImageDraw.Draw(im).text((0, (GH - (asc + desc)) // 2), line, font=_ft, fill=255)
    m = (np.array(im) >= 110).astype(np.uint8)
    cols = np.nonzero(m.any(axis=0))[0]
    if len(cols): m = m[:, :cols[-1] + 1]
    return m, m.shape[1]


def _dilate(m, n):
    out = m.copy()
    for _ in range(n):
        d = out.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                d |= np.roll(np.roll(out, dy, 0), dx, 1)
        out = d
    return out


def draw(img, exe, lines, band=0.0):
    h, w = img.shape[:2]
    total = len(lines) * LINE_GAP - (LINE_GAP - GH)
    y0 = h - BOTTOM_MARGIN - total
    p = OUTLINE
    for li, line in enumerate(lines):
        m0, tw = text_mask(line)
        m = np.zeros((GH + p * 2, tw + p * 2), np.uint8)
        m[p:p + GH, p:p + tw] = m0
        ed = _dilate(m, OUTLINE) & (1 - m)
        x0 = (w - tw) // 2 - p
        y = y0 + li * LINE_GAP - p
        for mask, col in ((ed, (0, 0, 0)), (m, (255, 255, 255))):
            ys, xs = np.nonzero(mask)
            ys = ys + y; xs = xs + x0
            ok = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
            img[ys[ok], xs[ok]] = col
    return max(0, y0 - p - 1), min(h, y0 + total + p + 1)
