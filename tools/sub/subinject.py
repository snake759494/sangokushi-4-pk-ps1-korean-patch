# -*- coding: utf-8 -*-
"""STR 무비에 한국어 자막을 굽고 디스크 이미지에 다시 써넣는다.

한 자막 구간(cue) 안에서는 화질 절감 단계를 하나로 고정한다.
프레임마다 단계가 달라지면 자막 주변 매크로블록이 깜박이기 때문이다.
"""
import sys, io, os, json, struct
import numpy as np
import strinfo as S, mdec as M, mdecimg as MI, subrender as SR, substr as SB
from cdecc import fix_sector_mode2form1

SEC = 2352
DATA = 24
VHDR = 32
PAY = 2016


def frame_sectors(binp, lba, nsec):
    f = open(binp, 'rb'); f.seek(lba * SEC)
    cur = []; info = None; buf = bytearray()
    for i in range(nsec):
        s = f.read(SEC)
        if len(s) < SEC: break
        if not S.is_video(s): continue
        h = S.vhdr(s)
        if h['cur'] == 0:
            if info is not None and cur:
                yield cur, info, bytes(buf)
            cur = []; info = h; buf = bytearray()
        if info is None: continue
        cur.append(i)
        buf += s[DATA + VHDR:DATA + VHDR + PAY]
    f.close()
    if info is not None and cur:
        yield cur, info, bytes(buf)


MAXNB = None       # 영상 안 최대 프레임 크기 (게임 버퍼는 이만큼 담는다)
BAND = 0.0           # 자막 배경 띠 없음 (흰 글자 + 검은 테두리만)


def budget_of(secs, info):
    """프레임 비트스트림 상한.

    섹터 여유뿐 아니라 **원본 프레임 크기(nbytes)** 도 넘으면 안 된다.
    게임은 MDEC 비트스트림을 원본 최대 프레임에 맞춰 잡은 버퍼(VRAM)에 담는데,
    그보다 큰 프레임을 주면 버퍼를 넘겨 이웃 VRAM(지도 텍스처)을 망가뜨린다.
    """
    return min(len(secs) * PAY, MAXNB or int(info['nbytes']))


def prepare(info, buf, exe, lines):
    """(헤더, 블록, 자막 그린 이미지, 글자마스크, 전체마스크)"""
    exp = ((info['w'] + 15) // 16) * ((info['h'] + 15) // 16) * 6
    hdr, blocks = M.decode_frame(buf, exp)
    if len(blocks) < exp:
        blocks = list(blocks) + [dict(dc=0, ac=[]) for _ in range(exp - len(blocks))]
    img = MI.decode_image(blocks, info['w'], info['h'], hdr['qscale'])
    before = img.copy()
    only = before.copy()
    SR.draw(only, exe, lines)                 # 글자만
    tmask = (only != before).any(axis=2)
    SR.draw(img, exe, lines, band=BAND)       # 띠 + 글자
    fmask = (img != before).any(axis=2)
    return hdr, blocks, img, tmask, fmask


def patch_movie(binp, outp, lba, nsec, cues, exe, fps, report=None, out_lba=None):
    """cues: [(f0, f1, [lines...])]"""
    global MAXNB
    frames = list(frame_sectors(binp, lba, nsec))
    MAXNB = max(int(i['nbytes']) for _, i, _ in frames)
    # 1단계: 구간별로 필요한 최대 절감 단계를 구한다
    step_of = {}
    for ci, (f0, f1, lines) in enumerate(cues):
        need = 0
        for n, (secs, info, buf) in enumerate(frames, 1):
            if not (f0 <= n <= f1): continue
            hdr, blocks, img, tm, fm = prepare(info, buf, exe, lines)
            bs, k, _ = SB.fit_frame(blocks, info['w'], info['h'], hdr['qscale'],
                                    img, tm, budget_of(secs, info), fmask=fm)
            if k is None: need = None; break
            need = max(need, k)
        step_of[ci] = need
    # 2단계: 고정 단계로 다시 인코딩해 기록
    f = open(outp, 'r+b')
    olba = lba if out_lba is None else out_lba
    changed = 0; fails = []
    for n, (secs, info, buf) in enumerate(frames, 1):
        ci = None
        for k, (f0, f1, lines) in enumerate(cues):
            if f0 <= n <= f1: ci = k; break
        if ci is None: continue
        step = step_of[ci]
        hdr, blocks, img, tm, fm = prepare(info, buf, exe, cues[ci][2])
        budget = budget_of(secs, info)
        bs, used, _ = SB.fit_frame(blocks, info['w'], info['h'], hdr['qscale'],
                                   img, tm, budget, fmask=fm,
                                   step=step if step is not None else None)
        if bs is None:
            bs, used, _ = SB.fit_frame(blocks, info['w'], info['h'], hdr['qscale'],
                                       img, tm, budget, fmask=fm)
        if bs is None:
            fails.append(n); continue
        # 비트스트림 길이는 원본 nbytes 이하로 제한하되, 섹터 페이로드는 끝까지 채운다
        pad = bs + bytes(len(secs) * PAY - len(bs))
        for k, si in enumerate(secs):
            f.seek((olba + si) * SEC)
            sec = bytearray(f.read(SEC))
            sec[DATA + VHDR:DATA + VHDR + PAY] = pad[k * PAY:(k + 1) * PAY]
            struct.pack_into('<I', sec, DATA + 0x0C, len(bs))
            # 섹터 헤더 0x14~0x1B 는 그 프레임 MDEC 헤더(nwords,0x3800,qscale,ver)의
            # 사본이며 원본은 프레임의 모든 섹터에 같은 값을 복제해 둔다.
            # 갱신하지 않으면 낡은(더 큰) 코드워드 수가 남아 DMA 길이가 어긋난다.
            sec[DATA + 0x14:DATA + 0x1C] = bs[0:8]
            fix_sector_mode2form1(sec)
            f.seek((olba + si) * SEC); f.write(sec)
        changed += 1
    f.close()
    if report is not None:
        report.update(frames=len(frames), changed=changed, fails=fails,
                      steps={k: v for k, v in step_of.items()})
    return changed, fails
