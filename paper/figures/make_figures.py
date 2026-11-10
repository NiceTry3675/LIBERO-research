"""Figures for the 2-page paper (A4, two columns, 300 dpi).

Column width 85 mm = 1004 px, full width 175 mm = 2067 px.
Run with a Python that has PIL and numpy:
    python paper/figures/make_figures.py
All inputs are files already in the repo (run frames, replay renders, deck media).
No model calls.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
RUNS = ROOT / "outputs/robodawn_colab"
MEDIA = ROOT / "outputs/deck_media"
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
FACE = {"regular": 0, "medium": 2, "semibold": 4, "bold": 6}
DPI = (300, 300)

INK = (11, 11, 11)
INK2 = (82, 81, 78)
WHITE = (255, 255, 255)


def font(px, weight="regular"):
    return ImageFont.truetype(FONT, px, index=FACE[weight])


def text_size(draw, s, f):
    x0, y0, x1, y1 = draw.textbbox((0, 0), s, font=f)
    return x1 - x0, y1 - y0, x0, y0


def fit(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def tag(draw, xy, s, f, fg=INK, bg=WHITE, pad=(7, 4), anchor="tl"):
    """Text in a filled box. xy is the box corner given by anchor (tl/tr/bl/br)."""
    tw, th, ox, oy = text_size(draw, s, f)
    bw, bh = tw + 2 * pad[0], th + 2 * pad[1]
    x, y = xy
    if "r" in anchor:
        x -= bw
    if "b" in anchor:
        y -= bh
    draw.rectangle([x, y, x + bw - 1, y + bh - 1], fill=bg)
    draw.text((x + pad[0] - ox, y + pad[1] - oy), s, font=f, fill=fg)
    return bw, bh


def letter(draw, xy, s):
    tag(draw, xy, s, font(34, "bold"), pad=(7, 5))


# ---------------------------------------------------------------- fig1
def fig1(named=True):
    W, H = 2067, 640
    m, gap = 4, 18
    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)

    # (a) what Gemini receives in one turn: perspective + top view with overlays
    ep = RUNS / "rt8b/robodawn/gemini_flash_flex/place_dual_shoes/shard_0/episode_000"
    aw, ah = 416, 312
    for k, cam in enumerate(["agent", "top"]):
        im = Image.open(ep / f"turn004_{cam}_camera.png").convert("RGB")
        canvas.paste(fit(im, aw, ah), (m, m + k * (ah + 8)))
    letter(d, (m, m), "(a)")

    # (c) knockover: place_shoe episode 5, turn-start agent images t02-t04
    ep5 = RUNS / "rt8b/robodawn/gemini_flash_flex/place_shoe/shard_5/episode_005"
    cw, ch = 273, 205
    box = (250, 130, 530, 340)  # 280 x 210 around shoe, gripper and target mat
    cx = W - m - cw
    ftag = font(30, "bold")
    for k, t in enumerate([2, 3, 4]):
        im = Image.open(ep5 / f"turn{t:03d}_agent_camera.png").convert("RGB").crop(box)
        y = m + k * (ch + 8)
        canvas.paste(fit(im, cw, ch), (cx, y))
        tag(d, (cx + cw, y + ch), f"t{t:02d}", ftag, fg=WHITE, bg=(0, 0, 0), pad=(6, 3), anchor="br")
    letter(d, (cx, m), "(c)")

    # (b) the 8 tasks, turn-1 raw renders (rt8d replay), order as in the deck sheet
    tasks = [("place_shoe", 0), ("place_bread_basket", 1), ("place_dual_shoes", 1),
             ("place_object_scale", 0), ("put_bottles_dustbin", 7), ("rotate_qrcode", 0),
             ("scan_object", 5), ("pick_diverse_bottles", 4)]
    bx0 = m + aw + gap
    bx1 = cx - gap
    tw = (bx1 - bx0 - 3 * 8) // 4
    lab = 36 if named else 0
    rgap = 14 if named else 8
    th = (H - 2 * m - rgap - 2 * lab) // 2
    # crop the 640x480 render to the tile aspect, trimming the sides equally
    cw_src = round(480 * tw / th)
    xoff = (640 - cw_src) // 2
    fname = font(30, "regular")
    for i, (task, e) in enumerate(tasks):
        r, c = divmod(i, 4)
        im = Image.open(RUNS / f"rt8d/replay/eval_baseline/{task}/episode_{e:03d}/images/c000_agent_camera_raw.jpg").convert("RGB")
        im = im.crop((xoff, 0, xoff + cw_src, 480))
        x = bx0 + c * (tw + 8)
        y = m + r * (th + lab + rgap)
        canvas.paste(fit(im, tw, th), (x, y))
        if named:
            s = task
            sw, sh, ox, oy = text_size(d, s, fname)
            assert sw <= tw, (s, sw, tw)
            d.text((x + (tw - sw) // 2 - ox, y + th + 5 - oy), s, font=fname, fill=INK)
    letter(d, (bx0, m), "(b)")

    name = "fig1_robodawn_robotwin.png" if named else "fig1_robodawn_robotwin_nonames.png"
    canvas.save(OUT / name, dpi=DPI)
    print(name, canvas.size, f"tile {tw}x{th}", f"src crop x {xoff}..{xoff + cw_src}")


# ---------------------------------------------------------------- fig1 (paper): overview
TEAL, TEAL_BG = (0, 122, 122), (200, 228, 226)  # Clef; the box stays apart from grey ones in grayscale
SLOW = (150, 40, 40)                            # Gemini latency
BOX_BG, RULE = (243, 243, 241), (215, 215, 215)
FAIL, SEM, OTHER = (214, 98, 20), (40, 70, 140), (205, 205, 205)


def draw_text(d, xy, s, f, fill=INK, anchor="l"):
    """Draw s with the top of its ink at y; anchor l/c/r puts x at its left edge, centre or right edge."""
    w, h, ox, oy = text_size(d, s, f)
    x, y = xy
    x -= {"l": 0, "c": w / 2, "r": w}[anchor]
    d.text((x - ox, y - oy), s, font=f, fill=fill)
    return w, h


def path_arrow(d, pts, color, w=4, head=14):
    """Polyline through pts with an arrowhead at the last point."""
    d.line(pts, fill=color, width=w, joint="curve")
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    d.polygon([(x1, y1), (bx - uy * head * 0.6, by + ux * head * 0.6), (bx + uy * head * 0.6, by - ux * head * 0.6)],
              fill=color)


def fig1_overview():
    """Full width, same 2067 x 640 frame as fig1. (a) one RoboDawn turn, the three places Clef was attached
    and a log time axis; (b) primary causes of the 47 failures of
    the 8-task baseline (outputs/analysis/failure_ceiling/coding.json 'post_skeptic': collision_knockover 25,
    orientation 5 + identity 1, the rest) and the knock-over of place_shoe episode 5 seen by the top camera at
    the start of turns 1-4. Every number is in the paper text."""
    W, H = 2067, 640
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    fT, fTb = font(34, "medium"), font(35, "bold")
    fB, fBb = font(32), font(32, "bold")
    fS, fSb = font(30), font(30, "semibold")
    ep5 = RUNS / "rt8b/robodawn/gemini_flash_flex/place_shoe/shard_5/episode_005"

    # (a) one turn: the four images Gemini gets (turn 2 of the (b) episode, top camera in front) -> Gemini ->
    # command -> motion planner, and Clef below it
    AX1 = 1040
    w, _ = draw_text(d, (6, 6), "(a)", fTb)
    draw_text(d, (6 + w + 10, 7), "RoboDawn의 한 턴과 Clef를 붙인 세 곳", fT)
    tw_, th_, dx, dy = 164, 123, 13, 11
    sx, sy = 12, 86
    for k, cam in enumerate(["right", "left", "agent", "top"]):
        t = Image.open(ep5 / f"turn002_{cam}_camera.png").convert("RGB").resize((tw_, th_), Image.LANCZOS)
        x, y = sx + (3 - k) * dx, sy + (3 - k) * dy
        d.rectangle([x - 2, y - 2, x + tw_ + 1, y + th_ + 1], fill=WHITE)
        im.paste(t, (x, y))
    stack_r, stack_b = sx + 3 * dx + tw_, sy + 3 * dy + th_
    stack_cx = sx + (3 * dx + tw_) // 2
    draw_text(d, (stack_cx, stack_b + 8), "영상 4장·상태", fB, anchor="c")

    by0, by1, ymid = 80, 232, 156
    gx0, gx1 = 266, 528
    d.rounded_rectangle([gx0, by0, gx1, by1], radius=12, fill=BOX_BG, outline=INK2, width=3)
    gcx = (gx0 + gx1) / 2
    draw_text(d, (gcx, by0 + 14), "계획 VLM", fBb, anchor="c")
    draw_text(d, (gcx, by0 + 58), "Gemini 3.8 Flash", fS, INK2, anchor="c")
    draw_text(d, (gcx, by0 + 102), "턴당 37~50초", fBb, SLOW, anchor="c")
    path_arrow(d, [(stack_r + 8, ymid), (gx0 - 4, ymid)], INK)

    rx0, rx1 = 742, AX1
    d.rounded_rectangle([rx0, by0, rx1, by1], radius=12, fill=BOX_BG, outline=INK2, width=3)
    rcx = (rx0 + rx1) / 2
    draw_text(d, (rcx, by0 + 14), "운동 계획기 → 로봇", fBb, anchor="c")
    draw_text(d, (rcx, by0 + 58), "명령마다 팔 경로 계산", fS, INK2, anchor="c")
    draw_text(d, (rcx, by0 + 102), "턴당 2.0초", fBb, anchor="c")
    path_arrow(d, [(gx1 + 4, ymid), (rx0 - 4, ymid)], INK)
    draw_text(d, ((gx1 + rx0) / 2, ymid - 46), "명령", fS, INK2, anchor="c")
    draw_text(d, ((gx1 + rx0) / 2, ymid + 14), "“왼팔 z –5 cm”", fS, anchor="c")  # the font has no U+2212

    # next turn, back along the top
    ytop = 58
    d.line([(rcx, by0), (rcx, ytop), (stack_cx + 40, ytop)], fill=INK2, width=3)
    path_arrow(d, [(stack_cx + 40, ytop), (stack_cx + 40, sy - 4)], INK2, w=3, head=12)
    lw, lh = text_size(d, "다음 턴", fS)[:2]
    lx = (gx1 + rx0) / 2
    d.rectangle([lx - lw / 2 - 8, ytop - 18, lx + lw / 2 + 8, ytop + 18], fill=WHITE)
    draw_text(d, (lx, ytop - lh / 2 - 2), "다음 턴", fS, INK2, anchor="c")

    # Clef and its three uses
    cx0, cx1, cy0, cy1 = 266, 528, 290, 402
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=12, fill=TEAL_BG, outline=TEAL, width=4)
    ccx = (cx0 + cx1) / 2
    draw_text(d, (ccx, cy0 + 14), "Clef (결정 모델)", fBb, TEAL, anchor="c")
    draw_text(d, (ccx, cy0 + 60), "호출당 0.45초", fBb, TEAL, anchor="c")
    path_arrow(d, [(stack_cx, stack_b + 48), (stack_cx, 346), (cx0 - 4, 346)], TEAL, head=13)
    draw_text(d, (14, 358), "크롭", fSb, TEAL)
    path_arrow(d, [(ccx, cy0 - 2), (ccx, by1 + 6)], TEAL, head=13)
    draw_text(d, (ccx + 12, by1 + 10), "의미 판단 (앞코·재식별)", fSb, TEAL)
    sv_y, mo_y, up_x = 326, 384, rx1 - 46
    path_arrow(d, [(cx1 + 2, sv_y), (up_x, sv_y), (up_x, by1 + 6)], TEAL, head=13)
    draw_text(d, (cx1 + 16, sv_y - 38), "시각 서보: Gemini 없이 2 cm씩 이동", fSb, TEAL)
    path_arrow(d, [(cx1 + 2, mo_y), (812, mo_y)], TEAL, head=13)
    draw_text(d, (cx1 + 16, mo_y - 38), "물체 모니터 (매 턴)", fSb, TEAL)
    tag(d, (818, mo_y - 20), "넘어지면 종료", fS, fg=WHITE, bg=INK, pad=(8, 4))
    draw_text(d, (14, cy1 + 14), "질문·목표·깊이는 VLM이나 규칙이 준다", fSb)

    # time axis (log), 1 ms .. 100 s
    d.line([(6, 452), (AX1, 452)], fill=RULE, width=2)
    ax_y, ax_x0, ax_x1 = 572, 34, AX1 - 26
    X = lambda t: ax_x0 + (math.log10(t) + 3) / 5 * (ax_x1 - ax_x0)
    draw_text(d, (6, 462), "한 번에 걸리는 시간 (로그 축)", fSb)
    d.line([(ax_x0, ax_y), (ax_x1, ax_y)], fill=INK2, width=3)
    for t, s in [(0.001, "1 ms"), (0.01, "10 ms"), (0.1, "0.1초"), (1, "1초"), (10, "10초"), (100, "100초")]:
        d.line([(X(t), ax_y), (X(t), ax_y + 9)], fill=INK2, width=3)
        draw_text(d, (X(t), ax_y + 15), s, fS, INK2, anchor="c")
    d.rectangle([X(0.002), ax_y - 24, X(0.06), ax_y - 4], fill=(200, 200, 200))
    draw_text(d, (X(0.002), ax_y - 62), "System 1 수~수십 ms", fS, INK2)
    xm = X(0.45)
    d.ellipse([xm - 12, ax_y - 26, xm + 12, ax_y - 2], fill=TEAL)
    draw_text(d, (xm + 8, ax_y - 62), "Clef 0.45초", fSb, TEAL, anchor="r")
    xm = X(2.0)
    d.rectangle([xm - 10, ax_y - 24, xm + 10, ax_y - 4], fill=INK2)
    draw_text(d, (xm - 6, ax_y - 62), "동작 2.0초", fS, INK2)
    d.rectangle([X(37), ax_y - 24, X(50), ax_y - 4], fill=SLOW)
    draw_text(d, (AX1, ax_y - 62), "Gemini 37~50초", fSb, SLOW, anchor="r")

    # (b) the most common failure
    BX0 = 1090
    d.line([(BX0 - 24, 10), (BX0 - 24, H - 10)], fill=RULE, width=2)
    w, _ = draw_text(d, (BX0, 6), "(b)", fTb)
    w2, _ = draw_text(d, (BX0 + w + 10, 7), "가장 흔한 실패:", fT)
    draw_text(d, (BX0 + w + 10 + w2 + 10, 7), "접근 충돌", font(34, "bold"), FAIL)
    draw_text(d, (BX0, 62), "8과제 실패 47", fSb)
    bx1, y0, y1 = BX0 + 62, 106, 580
    per = (y1 - y0) / 47
    y = y0
    for n, col, lines in [(25, FAIL, None), (6, SEM, ["방향·대상", "판단 6"]), (16, OTHER, ["그 밖"])]:
        h = n * per
        d.rectangle([BX0, y, bx1, y + h - 3], fill=col)
        cy = y + h / 2
        if lines is None:
            draw_text(d, (bx1 + 12, cy - 42), "접근 충돌", fBb, FAIL)
            draw_text(d, (bx1 + 12, cy + 2), "25", font(42, "bold"), FAIL)
        else:
            for j, s in enumerate(lines):
                draw_text(d, (bx1 + 12, cy - 17 * len(lines) + 34 * j + 2), s, fS, INK2 if col == OTHER else col)
        y += h
    draw_text(d, (BX0, 598), "10과제에서도 최다: 실패 43 중 17", fS, INK2)

    crop = (240, 112, 540, 337)  # 300 x 225 of the 640 x 480 top-camera frame: shoe, target mat, gripper
    fx0 = BX0 + 262
    fw = (W - 4 - fx0 - 10) // 2
    fh = round(fw * 3 / 4)
    s = fw / (crop[2] - crop[0])
    labels = {1: "1턴 접근 전", 2: "2턴 접근", 3: "3턴 넘어짐", 4: "4턴 뒤집힘"}
    for k, t in enumerate([1, 2, 3, 4]):
        r, c = divmod(k, 2)
        x, y = fx0 + c * (fw + 10), 52 + r * (fh + 8)
        fr = Image.open(ep5 / f"turn{t:03d}_top_camera.png").convert("RGB").crop(crop)
        im.paste(fit(fr, fw, fh), (x, y))
        tag(d, (x, y + fh), labels[t], fSb, fg=WHITE, bg=FAIL if t >= 3 else (0, 0, 0), pad=(8, 4), anchor="bl")
        if t == 1:
            tag(d, (x + 4, y + 4), "놓을 자리", fS, fg=WHITE, bg=(30, 30, 150), pad=(6, 3))
        if t == 2:  # ring RoboDawn's own orange gripper-tip marker, at about (452, 226) in the raw frame
            gx, gy, R = x + (452 - crop[0]) * s, y + (226 - crop[1]) * s, 24
            tbw, tbh = tag(d, (x + 4, y + 4), "그리퍼 끝", fSb, fg=INK, bg=WHITE, pad=(7, 3))
            lead = [(x + 4 + tbw - 20, y + 4 + tbh), (gx - R * 0.7, gy - R * 0.7)]
            d.line(lead, fill=WHITE, width=6)
            d.line(lead, fill=FAIL, width=3)
            d.ellipse([gx - R - 3, gy - R - 3, gx + R + 3, gy + R + 3], outline=WHITE, width=9)
            d.ellipse([gx - R, gy - R, gx + R, gy + R], outline=FAIL, width=4)
    im.save(OUT / "fig1_overview.png", dpi=DPI)
    print("fig1_overview.png", im.size, f"frame {fw}x{fh}")


# ---------------------------------------------------------------- fig2
# Post-skeptic counts over the 47 failures of the 8-task baseline
# (reports/실패_상한_재코딩.md:11-23; recounted from
# outputs/analysis/failure_ceiling/coding.json 'post_skeptic').
# (label, likely, likely+possible). Expected = 0.65*likely + 0.35*possible-only.
CEILING = [
    ("닫기 전 정렬", 1, 19),
    ("충돌 예측", 0, 16),
    ("놓기 위치", 4, 7),
    ("방향", 3, 5),
    ("숨은 조건", 0, 3),
    ("대상 정체", 1, 2),
    ("넘어짐 감지", 0, 1),
]
DETECT = 17  # about 17 episodes: smallest difference an 80-episode A/B can detect
C_LIKELY = (0x1C, 0x5C, 0xAB)
C_POSSIBLE = (0x86, 0xB6, 0xEF)
C_GRID = (0xE4, 0xE3, 0xDF)


def bar_end_rounded(d, x0, y0, x1, y1, fill, r=4):
    """Rectangle with only the right-hand (data-end) corners rounded."""
    if x1 - x0 <= 2 * r:
        d.rectangle([x0, y0, x1, y1], fill=fill)
        return
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    d.rectangle([x0, y0, x0 + r, y1], fill=fill)


def diamond(d, cx, cy, r, fill, ring=WHITE, ring_w=2):
    d.polygon([(cx, cy - r - ring_w), (cx + r + ring_w, cy), (cx, cy + r + ring_w), (cx - r - ring_w, cy)], fill=ring)
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def dashed_vline(d, x, y0, y1, fill, width=3, dash=12, gapl=8):
    y = y0
    while y < y1:
        d.line([(x, y), (x, min(y + dash, y1))], fill=fill, width=width)
        y += dash + gapl


def fig2():
    W = 1004
    f = font(30, "regular")
    fs = font(30, "regular")
    fb = font(30, "semibold")
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    lab_w = max(text_size(probe, s, f)[0] for s, _, _ in CEILING)
    x0 = 10 + lab_w + 16          # plot origin
    scale = 38                     # px per episode
    xmax = 20
    head = 52                      # legend + threshold label row
    row_h, bar_h = 54, 30
    top = head + 12
    plot_h = row_h * len(CEILING)
    axis_y = top + plot_h + 4
    H = axis_y + 10 + 34 + 12 + 36 + 8
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    X = lambda v: x0 + round(v * scale)

    # recessive grid + axis
    # no gridline at xmax: it would run through the '1/19' label at the end of the top bar
    for v in range(5, xmax, 5):
        d.line([(X(v), top), (X(v), axis_y)], fill=C_GRID, width=2)
    d.line([(x0, top - 4), (x0, axis_y)], fill=INK2, width=2)
    d.line([(x0, axis_y), (X(xmax), axis_y)], fill=INK2, width=2)
    for v in range(0, xmax + 1, 5):
        d.line([(X(v), axis_y), (X(v), axis_y + 8)], fill=INK2, width=2)
        s = str(v)
        sw, sh, ox, oy = text_size(d, s, fs)
        d.text((X(v) - sw // 2 - ox, axis_y + 12 - oy), s, font=fs, fill=INK2)
    s = "실패 에피소드 수 (47개 중, 정답 기준)"
    sw, sh, ox, oy = text_size(d, s, fs)
    d.text(((x0 + X(xmax)) // 2 - sw // 2 - ox, axis_y + 12 + 34 + 12 - oy), s, font=fs, fill=INK)

    # detection limit
    dashed_vline(d, X(DETECT), 8, axis_y, INK2)

    # bars
    for i, (name, lk, tot) in enumerate(CEILING):
        cy = top + i * row_h + row_h // 2
        y0, y1 = cy - bar_h // 2, cy + bar_h // 2
        sw, sh, ox, oy = text_size(d, name, f)
        d.text((x0 - 14 - sw - ox, cy - sh // 2 - oy), name, font=f, fill=INK)
        if lk:
            if tot > lk:
                d.rectangle([X(0) + 1, y0, X(lk) - 2, y1], fill=C_LIKELY)
            else:
                bar_end_rounded(d, X(0) + 1, y0, X(lk), y1, C_LIKELY)
        if tot > lk:
            bar_end_rounded(d, X(lk) + 1, y0, X(tot), y1, C_POSSIBLE)
        exp = 0.65 * lk + 0.35 * (tot - lk)
        diamond(d, X(exp), cy, 9, INK)
        s = f"{lk}/{tot}"
        sw, sh, ox, oy = text_size(d, s, fs)
        # white backing so a label that crosses the dashed limit line stays legible
        d.rectangle([X(tot) + 5, cy - sh // 2 - 6, X(tot) + 10 + sw + 5, cy + sh // 2 + 6], fill=WHITE)
        d.text((X(tot) + 10 - ox, cy - sh // 2 - oy), s, font=fs, fill=INK)

    # legend (left) and threshold label (right, ending at the line)
    lx = 10
    ly = 10
    for kind, label in [("likely", "유력"), ("possible", "가능"), ("exp", "기대 뒤집힘")]:
        if kind == "exp":
            diamond(d, lx + 12, ly + 15, 9, INK)
            lx += 30
        else:
            d.rectangle([lx, ly + 3, lx + 24, ly + 27], fill=C_LIKELY if kind == "likely" else C_POSSIBLE)
            lx += 32
        sw, sh, ox, oy = text_size(d, label, fs)
        d.text((lx - ox, ly + 15 - sh // 2 - oy), label, font=fs, fill=INK)
        lx += sw + 26
    s = f"80 에피소드 A/B 감지 한계 ≈ {DETECT}"
    sw, sh, ox, oy = text_size(d, s, fb)
    tx = X(DETECT) - 10 - sw
    assert tx > lx, (tx, lx)
    d.rectangle([tx - 4, ly - 2, X(DETECT) - 6, ly + 32], fill=WHITE)
    d.text((tx - ox, ly + 15 - sh // 2 - oy), s, font=fb, fill=INK2)

    im.save(OUT / "fig2_ceiling.png", dpi=DPI)
    print("fig2_ceiling.png", im.size, f"{im.size[1] / 300 * 25.4:.1f} mm tall")


# ---------------------------------------------------------------- fig3
# Exact Clef inputs. src/ holds copies of the monitor re-render (t29) and the
# claw retest crops (byte-identical to what Clef was sent, see deck result.json).
SRC = OUT / "src"
CLEF_EXAMPLES = [
    # (letter, title, [(image path, label), (image path, label)])
    ("(a)", "넘어짐", [
        (SRC / "monitor_sent_t29_START.png", "높이 25.0 cm"),
        (SRC / "monitor_sent_t29_NOW.png", "높이 8.1 cm"),
    ]),
    ("(b)", "정렬", [
        (SRC / "claw_sent_on_target.png", "0.0 cm → 그대로 0.41"),
        (SRC / "claw_sent_off_target_6p9cm.png", "6.9 cm → 그대로 0.50"),
    ]),
    ("(c)", "앞코 방향", [
        (RUNS / "rt9a/robodawn_dev/relay_baseline_gateclef_standard/place_dual_shoes/"
                "shard_26/episode_026/turn007_gate_left.jpg", "가려짐 → 오른쪽 0.68"),
        (ROOT / "outputs/analysis/clef_semantic/img/12039d170c3a_top.jpg", "보임 → 왼쪽 0.96"),
    ]),
]


def fig3(wide=False):
    fl = font(31, "bold")
    ft = font(30, "regular")
    fs = font(30, "regular")
    m = 8
    head, lab = 46, 40
    if wide:
        W = 2067
        ggap, tgap = 36, 10
        tile = (W - 2 * m - 2 * ggap - 3 * tgap) // 6
        H = m + head + tile + lab + 8
    else:
        W = 1004
        ggap, tgap = 22, 12
        tile = (W - 2 * m - 2 * ggap) // 3
        H = m + head + 2 * (tile + lab) + tgap + 8
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    for g, (let, title, pair) in enumerate(CLEF_EXAMPLES):
        gx = m + g * ((2 * tile + tgap if wide else tile) + ggap)
        # group header: bold letter + title
        lw, lh, ox, oy = text_size(d, let, fl)
        d.text((gx - ox, m + 4 - oy), let, font=fl, fill=INK)
        tw_, th_, ox2, oy2 = text_size(d, title, ft)
        d.text((gx + lw + 10 - ox2, m + 4 + (lh - th_) // 2 - oy2 + 1), title, font=ft, fill=INK)
        for k, (path, label) in enumerate(pair):
            if wide:
                x, y = gx + k * (tile + tgap), m + head
            else:
                x, y = gx, m + head + k * (tile + lab + tgap)
            src = Image.open(path).convert("RGB")
            im.paste(fit(src, tile, tile), (x, y))
            sw, sh, ox, oy = text_size(d, label, fs)
            assert sw <= tile, (label, sw, tile)
            d.text((x + (tile - sw) // 2 - ox, y + tile + 6 - oy), label, font=fs, fill=INK)
    name = "fig3_clef_questions_wide.png" if wide else "fig3_clef_questions.png"
    im.save(OUT / name, dpi=DPI)
    print(name, im.size, f"tile {tile}", f"{im.size[1] / 300 * 25.4:.1f} mm tall")


def fig3_compact():
    """Column-width, one row: alignment (same item without and with the target ring) and toe examples.
    Inside a tile is only what Clef saw (plus a condition tag and one identifying pointer); Clef's answer for
    the example sits below it (○ right, × wrong), the panel title carries the full-evaluation numbers and the
    grey line the non-Clef comparison, all as in the paper text.
    The marked crop is scripts/claw_marked_offline.marked_crop of eval_baseline/scan_object/0/left/c3; its answer
    (right 0.88, scored good) is in outputs/analysis/claw_marked/clef.jsonl."""
    # Each tile: (image, condition tag, Clef's answer, correct?, kind)
    # The alignment crops (320 px) carry the harness's own thin cross at (164, 160) and target ring at
    # (229.5, 172.5) r 15.5; both are redrawn thicker at tile scale so they read at column width.
    groups = [("(a)", "정렬 판별: AUC 0.61 → 1.00", "비교: 목표 좌표면 운동 계획기가 한 번에 이동", [
                  (SRC / "claw_sent_off_target_6p9cm.png", "목표 원 없음", "그대로", False, "align"),
                  (SRC / "claw_marked_off_target_6p9cm.png", "+ 목표 원", "오른쪽 이동 →", True, "align_ring"),
              ]),
              # place_shoe episode 1, the same shoe: its release moment (clef_vantage P0, toe hidden, answer
              # right 0.62, truth left) and its arm-clear pre-grasp crop placed from the depth blob
              # (toe_armclear eval_baseline/place_shoe/1|c000|shoe, TOP, answer left 0.86, truth left).
              # The title pairs two different scene sets (14 hidden releases, all pre-grasp crops), hence '·'.
              ("(b)", "앞코 정확도: 가려짐 3/14 · 잡기 전 0.93", "잡기 전 비교: Gemini 1.00, 깊이 규칙 0.98", [
                  (SRC / "toe_release_hidden_shoe1.jpg", "놓는 순간", "앞코 →", False, "toe_hidden"),
                  (SRC / "toe_armclear_pre_shoe1.png", "잡기 전", "앞코 ←", True, "toe"),
              ])]
    OK_C, NG_C = (0, 120, 72), (60, 60, 60)  # no red: red stays the gripper-tip cross
    CROSS, RING = (230, 30, 30), (30, 100, 230)
    fl, ft, fa = font(30, "bold"), font(28, "medium"), font(28)
    fc, ftag = font(26), font(25, "semibold")
    W, m, ggap, tgap, head, ans, foot = 1004, 6, 26, 8, 42, 38, 34
    tile = (W - 2 * m - ggap - 2 * tgap) // 4
    H = m + head + tile + 6 + ans + foot + m
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)

    def outlined_line(pts, color, w, edge=WHITE):
        d.line(pts, fill=edge, width=w + 4)
        d.line(pts, fill=color, width=w)

    def mark(cx, cy, ok, r=11):
        if ok:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OK_C, width=4)
        else:
            d.line([(cx - r + 2, cy - r + 2), (cx + r - 2, cy + r - 2)], fill=NG_C, width=4)
            d.line([(cx - r + 2, cy + r - 2), (cx + r - 2, cy - r + 2)], fill=NG_C, width=4)

    for g, (let, title, compare, tiles) in enumerate(groups):
        gx = m + g * (2 * tile + tgap + ggap)
        gw = 2 * tile + tgap
        lw, _ = draw_text(d, (gx, m + 6), let, fl)
        tw_, _ = draw_text(d, (gx + lw + 9, m + 7), title, ft)
        assert lw + 9 + tw_ <= gw, (title, lw + 9 + tw_, gw)
        for k, (path, cond, answer, correct, kind) in enumerate(tiles):
            x, y = gx + k * (tile + tgap), m + head
            src = Image.open(path).convert("RGB")
            im.paste(fit(src, tile, tile), (x, y))
            s = tile / src.size[0]
            if kind.startswith("align"):  # cross on the gripper tip, ring on the grasp point
                cx, cy, h = x + 164 * s, y + 160 * s, 17
                outlined_line([(cx - h, cy), (cx + h, cy)], CROSS, 5)
                outlined_line([(cx, cy - h), (cx, cy + h)], CROSS, 5)
            if kind == "align_ring":
                rx, ry, r = x + 229.5 * s, y + 172.5 * s, 15.5 * s  # true size: the ring is the 1.5 cm tolerance
                d.ellipse([rx - r - 3, ry - r - 3, rx + r + 3, ry + r + 3], outline=WHITE, width=8)
                d.ellipse([rx - r, ry - r, rx + r, ry + r], outline=RING, width=4)
            if kind == "align":  # name the object once; its shaft runs (150, 206)-(294, 156) in the crop
                bw, bh = tag(d, (x + tile - 4, y + tile - 4), "집을 물체", ftag, fg=INK, bg=WHITE, pad=(5, 3),
                             anchor="br")
                outlined_line([(x + 250 * s, y + tile - 4 - bh), (x + 250 * s, y + 186 * s)], WHITE, 2, INK)
            if kind == "toe_hidden":  # the beige opening right of the gripper is the heel end (truth: toe left)
                bw, bh = tag(d, (x + tile - 4, y + 4), "뒤꿈치 쪽", ftag, fg=INK, bg=WHITE, pad=(5, 3), anchor="tr")
                outlined_line([(x + tile - 4 - bw / 2, y + 4 + bh), (x + 190 * s, y + 120 * s)], WHITE, 2, INK)
            tag(d, (x, y), cond, ftag, fg=WHITE, bg=(0, 0, 0), pad=(5, 3))
            d.rectangle([x, y, x + tile - 1, y + tile - 1], outline=(190, 190, 186), width=2)
            ay = y + tile + 6 + ans // 2
            aw, ah = text_size(d, answer, fa)[:2]
            ax0 = x + (tile - (22 + 10 + aw)) / 2
            mark(ax0 + 11, ay, correct)
            draw_text(d, (ax0 + 32, ay - ah / 2 - 1), answer, fa)
        cw_, _ = draw_text(d, (gx + gw / 2, m + head + tile + 6 + ans + 4), compare, fc, (70, 70, 68), anchor="c")
        assert cw_ <= gw, (compare, cw_, gw)
    im.save(OUT / "fig3_compact.png", dpi=DPI)
    print("fig3_compact.png", im.size, f"tile {tile}", f"{im.size[1] / 300 * 25.4:.1f} mm tall")


if __name__ == "__main__":
    fig1(named=True)
    fig1(named=False)
    fig1_overview()
    fig2()
    fig3(wide=False)
    fig3(wide=True)
    fig3_compact()
