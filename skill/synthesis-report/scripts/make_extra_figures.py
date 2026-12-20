#!/usr/bin/env python
"""추가 심화 분석용 고해상도 Plot 4종 생성 및 fig1_route.png 조건 주석 보강 스크립트.

Pillow(PIL)와 표준 라이브러리만 사용하므로 Linux/Windows/macOS 어디서나 동일하게 재현된다.
생성 파일:
  - fig1_route.png (화살표 위/아래 대표 조건·온도 표기 보강)
  - fig5_episuite_temp_window.png (EPI Suite MP~BP 액체 구간 대 예측 반응 온도)
  - fig6_mopac_pka_homo_lumo.png (MOPAC pKa 평형 비교 + HOMO-LUMO 에너지 준위도)
  - fig7_harness_tuning_comparison.png (SKILL v1->v2 튜닝 및 OpenCode vs Pi 정량 비교)
  - fig8_yield_model_disagreement.png (Yield-BERT vs DRFP+XGBoost 도메인 밖/내 괴리 비교)

사용: python skill/synthesis-report/scripts/make_extra_figures.py --dir results/aripiprazole --out report/figures
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT_REG = [
    r"C:\Windows\Fonts\malgun.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
]
FONT_BOLD = [
    r"C:\Windows\Fonts\malgunbd.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
]

NAVY = "#162B48"
TEAL = "#006D70"
TEAL_LIGHT = "#D9EBEB"
BLUE = "#2B6CB0"
BLUE_LIGHT = "#D6E8F8"
PURPLE = "#644D99"
PURPLE_LIGHT = "#E6E0F5"
RED = "#C53030"
RED_LIGHT = "#FADBD8"
ORANGE = "#C05621"
GRAY = "#52606D"
LIGHT_GRAY = "#CBD2D9"
BG_SOFT = "#F8FAFC"


def get_font(size: int, bold: bool = False):
    for p in (FONT_BOLD if bold else FONT_REG) + FONT_REG:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    raise SystemExit("한글 글꼴을 찾지 못했다.")


def draw_centered(d, cx, y, text, fnt, fill=NAVY):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def draw_right(d, rx, y, text, fnt, fill=NAVY):
    w = d.textlength(text, font=fnt)
    d.text((rx - w, y), text, font=fnt, fill=fill)


def draw_dashed_vline(d, x, y0, y1, color, width=3, dash=12, gap=8):
    y = y0
    while y < y1:
        d.line([(x, y), (x, min(y + dash, y1))], fill=color, width=width)
        y += dash + gap


def draw_dashed_hline(d, x0, x1, y, color, width=2, dash=8, gap=6):
    x = x0
    while x < x1:
        d.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


# ---------------------------------------------------------------------------
# 1. fig1_route.png 화살표 조건·온도 주석 추가
# ---------------------------------------------------------------------------
def annotate_fig1_route(out: Path):
    src = out / "fig1_route.png"
    backup = out / "fig1_route_plain.png"
    if not src.exists():
        return
    if not backup.exists():
        backup.write_bytes(src.read_bytes())
    img = Image.open(backup).convert("RGB")
    d = ImageDraw.Draw(img)
    w, h = img.size
    # 기존 make_figures.py 좌표 기준:
    # cw=340, plus_w=60, arrow_w=140, pad=20 -> arrow x: [760+20=780 .. 760+125=885], center=832
    # row_h = 50 + 230 + 160 = 440 -> step1 arrow y = 20+50+115 = 185, step2 arrow y = 460+50+115 = 625
    ax_c = 832
    f_cond = get_font(19, bold=True)
    f_temp = get_font(18, bold=False)

    # Step 1 above/below arrow (y=185)
    draw_centered(d, ax_c, 134, "에탄올, K2CO3", f_cond, TEAL)
    draw_centered(d, ax_c, 158, "38.07 °C", f_temp, GRAY)
    draw_centered(d, ax_c, 200, "AE 78.66%", f_temp, PURPLE)

    # Step 2 above/below arrow (y=625)
    draw_centered(d, ax_c, 574, "MeCN, K2CO3, NaI", f_cond, TEAL)
    draw_centered(d, ax_c, 598, "36.66 °C", f_temp, GRAY)
    draw_centered(d, ax_c, 640, "AE 84.71%", f_temp, PURPLE)

    img.save(src)


# ---------------------------------------------------------------------------
# 2. fig5_episuite_temp_window.png
# ---------------------------------------------------------------------------
def make_fig5_episuite(data_dir: Path, out: Path):
    epi = json.loads((data_dir / "extra" / "episuite.json").read_text(encoding="utf-8-sig"))
    entries = [e for e in epi["entries"] if e.get("mp_C") is not None and e.get("bp_C") is not None]

    W, H = 1800, 900
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, True)
    f_sub = get_font(22, False)
    f_label = get_font(24, True)
    f_small = get_font(20, False)
    f_val = get_font(21, True)

    d.text((70, 42), "EPI Suite 실험 물성 기반 액체 온도 구간(MP ~ BP)과 예측 반응 온도 비교", font=f_title, fill=NAVY)
    d.text((70, 92), "모든 조회 성분의 액체 온도 창(MP < T_rxn < BP) 내부에 ASKCOS 예측 반응 온도가 안전하게 위치함", font=f_sub, fill=GRAY)

    # Plot area
    x0, x1 = 440, 1710
    y0, y1 = 190, 740
    tmin, tmax = -175.0, 235.0

    def tx(val):
        return x0 + (val - tmin) / (tmax - tmin) * (x1 - x0)

    # Background grid & axes
    d.rectangle([x0, y0, x1, y1], fill=BG_SOFT, outline=LIGHT_GRAY, width=2)
    for t in range(-160, 221, 40):
        px = tx(t)
        d.line([(px, y0), (px, y1)], fill="#E2E8F0", width=2)
        draw_centered(d, px, y1 + 14, f"{t}°C", f_small, GRAY)
    draw_centered(d, (x0 + x1) / 2, y1 + 52, "온도 (°C)", f_label, NAVY)

    # Bars
    labels = [
        ("1,4-다이브로모뷰테인\n(1단계 반응물)", TEAL, TEAL_LIGHT),
        ("에탄올\n(1단계 1위 용매)", BLUE, BLUE_LIGHT),
        ("DMF\n(2단계 Parrot 1위 용매)", PURPLE, PURPLE_LIGHT),
    ]
    n = len(entries)
    step_y = (y1 - y0) / n
    bar_h = 74

    for idx, (ent, (lbl, col, fill_col)) in enumerate(zip(entries, labels)):
        cy = y0 + step_y * (idx + 0.5)
        lines = lbl.split("\n")
        draw_right(d, x0 - 22, cy - 28, lines[0], f_label, NAVY)
        draw_right(d, x0 - 22, cy + 4, lines[1], f_small, GRAY)

        mp, bp = ent["mp_C"], ent["bp_C"]
        bx0, bx1 = tx(mp), tx(bp)
        d.rounded_rectangle([bx0, cy - bar_h / 2, bx1, cy + bar_h / 2], radius=10, fill=fill_col, outline=col, width=4)
        # MP / BP dots
        d.ellipse([bx0 - 8, cy - 8, bx0 + 8, cy + 8], fill=col)
        d.ellipse([bx1 - 8, cy - 8, bx1 + 8, cy + 8], fill=col)
        draw_right(d, bx0 - 14, cy - 13, f"MP {mp:.1f}°C", f_small, col)
        d.text((bx1 + 14, cy - 13), f"BP {bp:.1f}°C", font=f_small, fill=col)
        # Place Liquid Phase label cleanly away from the ~38C line
        lbl_cx = tx(120.0) if idx in (0, 2) else tx(-38.0)
        draw_centered(d, lbl_cx, cy - 13, "액체 구간 (Liquid)", f_val, col)

    # Reaction temp vertical dashed lines
    t1, t2 = 38.07, 36.66
    px1, px2 = tx(t1), tx(t2)
    draw_dashed_vline(d, px1, y0 - 15, y1, RED, width=4)
    draw_dashed_vline(d, px2, y0 - 15, y1, ORANGE, width=3, dash=6, gap=6)

    # Callout box at top
    box_x = px1 + 18
    d.rounded_rectangle([box_x, y0 - 48, box_x + 560, y0 - 6], radius=8, fill=RED_LIGHT, outline=RED, width=2)
    d.text((box_x + 14, y0 - 39), "예측 반응 온도: 1단계 38.07°C / 2단계 36.66°C", font=f_val, fill=RED)

    # Footer note
    d.text((70, H - 56), "* 출처: EPI Suite Web Beta (MPBPWIN v1.44 실험값). 1·2단계 방향족/피페라진 출발물질 2종은 DB 미등록(HTTP 404)으로 상 상태 미확인.", font=f_small, fill=GRAY)

    img.save(out / "fig5_episuite_temp_window.png")


# ---------------------------------------------------------------------------
# 3. fig6_mopac_pka_homo_lumo.png
# ---------------------------------------------------------------------------
def make_fig6_mopac(data_dir: Path, out: Path):
    m = json.loads((data_dir / "extra" / "mopac_summary.json").read_text(encoding="utf-8-sig"))
    W, H = 1800, 920
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, True)
    f_sub = get_font(22, False)
    f_panel = get_font(26, True)
    f_label = get_font(22, True)
    f_small = get_font(20, False)
    f_big = get_font(26, True)

    d.text((70, 40), "MOPAC PM6 양자 계산 기반 1단계 기질의 pKa 평형 및 HOMO–LUMO 에너지 준위", font=f_title, fill=NAVY)
    d.text((70, 90), "대상 분자: 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온 (생성열 -76.29 kcal/mol, 이온화 전위 8.878 eV)", font=f_sub, fill=GRAY)

    # ---- Left Panel: pKa comparison ----
    lx0, ly0, lx1, ly1 = 70, 165, 860, 825
    d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=14, fill=BG_SOFT, outline=LIGHT_GRAY, width=2)
    draw_centered(d, (lx0 + lx1) / 2, ly0 + 22, "(A) 산-염기 평형 pKa 비교 (탈양성자화 타당성)", f_panel, NAVY)

    ax0, ay0, ax1, ay1 = lx0 + 110, ly0 + 95, lx1 - 50, ly1 - 125
    d.line([(ax0, ay0), (ax0, ay1), (ax1, ay1)], fill=NAVY, width=3)
    pka_max = 12.0

    def py_pka(v):
        return ay1 - (v / pka_max) * (ay1 - ay0)

    for v in [0, 2, 4, 6, 8, 10, 12]:
        yy = py_pka(v)
        d.line([(ax0, yy), (ax1, yy)], fill="#E2E8F0", width=2)
        draw_right(d, ax0 - 14, yy - 12, f"{v}", f_small, GRAY)
    draw_right(d, ax0 - 12, ay0 - 34, "pKa", f_label, NAVY)

    # Bar 1: Substrate O-H (8.860)
    b1x = ax0 + 115
    bw = 130
    y_sub = py_pka(m["calculated_pka_pm6"])
    d.rounded_rectangle([b1x, y_sub, b1x + bw, ay1], radius=8, fill=TEAL, outline=NAVY, width=2)
    draw_centered(d, b1x + bw / 2, y_sub - 36, f"{m['calculated_pka_pm6']:.3f}", f_big, TEAL)
    draw_centered(d, b1x + bw / 2, ay1 + 14, "기질 페놀 O–H", f_label, NAVY)
    draw_centered(d, b1x + bw / 2, ay1 + 44, "(MOPAC PM6)", f_small, GRAY)

    # Bar 2: HCO3- (10.3)
    b2x = ax0 + 365
    y_base = py_pka(m["conjugate_acid_pka_ref"])
    d.rounded_rectangle([b2x, y_base, b2x + bw, ay1], radius=8, fill=BLUE, outline=NAVY, width=2)
    draw_centered(d, b2x + bw / 2, y_base - 36, f"{m['conjugate_acid_pka_ref']:.1f}", f_big, BLUE)
    draw_centered(d, b2x + bw / 2, ay1 + 14, "K2CO3 짝산 (HCO3-)", f_label, NAVY)
    draw_centered(d, b2x + bw / 2, ay1 + 44, "(문헌 참고 pKa)", f_small, GRAY)

    # Delta pKa indicator
    draw_dashed_hline(d, b1x + bw, b2x, y_sub, RED, width=2)
    mid_x = (b1x + bw + b2x) / 2
    d.line([(mid_x, y_sub), (mid_x, y_base)], fill=RED, width=4)
    d.polygon([(mid_x, y_base), (mid_x - 8, y_base + 14), (mid_x + 8, y_base + 14)], fill=RED)
    draw_centered(d, mid_x, y_base - 38, "ΔpKa +1.44", f_label, RED)
    draw_centered(d, (lx0 + lx1) / 2, ly1 - 44, "짝산 pKa(10.3) > 기질 pKa(8.860) → 탈양성자화 평형 유리", f_small, TEAL)

    # ---- Right Panel: HOMO-LUMO Energy Level Diagram ----
    rx0, ry0, rx1, ry1 = 910, 165, 1730, 825
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, fill=BG_SOFT, outline=LIGHT_GRAY, width=2)
    draw_centered(d, (rx0 + rx1) / 2, ry0 + 22, "(B) 중성 기질의 프론티어 오비탈(HOMO–LUMO)", f_panel, NAVY)

    ex0, ey0, ex1, ey1 = rx0 + 130, ry0 + 95, rx1 - 60, ry1 - 125
    d.line([(ex0, ey0), (ex0, ey1)], fill=NAVY, width=3)
    emin, emax = -11.0, 1.5

    def py_ev(v):
        return ey1 - (v - emin) / (emax - emin) * (ey1 - ey0)

    for ev in [-10, -8, -6, -4, -2, 0]:
        yy = py_ev(ev)
        d.line([(ex0, yy), (ex1, yy)], fill="#E2E8F0", width=2)
        draw_right(d, ex0 - 14, yy - 12, f"{ev} eV", f_small, GRAY)
    draw_right(d, ex0 - 12, ey0 - 34, "에너지", f_label, NAVY)

    # Zero line
    y_zero = py_ev(0.0)
    draw_dashed_hline(d, ex0, ex1, y_zero, GRAY, width=2)

    y_homo = py_ev(m["homo_ev"])
    y_lumo = py_ev(m["lumo_ev"])
    lx_bar0, lx_bar1 = ex0 + 90, ex0 + 360

    # LUMO level
    d.line([(lx_bar0, y_lumo), (lx_bar1, y_lumo)], fill=PURPLE, width=8)
    d.text((lx_bar1 + 18, y_lumo + 4), f"LUMO: {m['lumo_ev']:.3f} eV", font=f_label, fill=PURPLE)

    # HOMO level
    d.line([(lx_bar0, y_homo), (lx_bar1, y_homo)], fill=TEAL, width=8)
    d.text((lx_bar1 + 18, y_homo - 18), f"HOMO: {m['homo_ev']:.3f} eV", font=f_label, fill=TEAL)

    # Electron pair arrows on HOMO
    cx_orb = (lx_bar0 + lx_bar1) / 2
    for dx, up in [(-18, True), (18, False)]:
        x = cx_orb + dx
        d.line([(x, y_homo - 22), (x, y_homo + 22)], fill=NAVY, width=3)
        if up:
            d.polygon([(x, y_homo - 26), (x - 7, y_homo - 12), (x + 7, y_homo - 12)], fill=NAVY)
        else:
            d.polygon([(x, y_homo + 26), (x - 7, y_homo + 12), (x + 7, y_homo + 12)], fill=NAVY)

    # Gap double arrow
    gx = cx_orb
    d.line([(gx, y_lumo + 10), (gx, y_homo - 32)], fill=RED, width=4)
    d.polygon([(gx, y_lumo + 6), (gx - 8, y_lumo + 22), (gx + 8, y_lumo + 22)], fill=RED)
    d.polygon([(gx, y_homo - 28), (gx - 8, y_homo - 44), (gx + 8, y_homo - 44)], fill=RED)

    gy_mid = (y_lumo + y_homo) / 2
    d.rounded_rectangle([gx + 26, gy_mid - 32, gx + 310, gy_mid + 34], radius=8, fill=RED_LIGHT, outline=RED, width=2)
    draw_centered(d, gx + 168, gy_mid - 20, f"ΔE = {m['homo_lumo_gap_ev']:.3f} eV", f_big, RED)

    draw_centered(d, (rx0 + rx1) / 2, ry1 - 76, "중성 기질은 낮은 HOMO(-8.878 eV)로 전자 주개 활성 낮음", f_small, NAVY)
    draw_centered(d, (rx0 + rx1) / 2, ry1 - 44, "→ 탈양성자화 시 HOMO 상승 예상 (음이온 추가 계산으로 정량 확인 필요)", f_small, GRAY)

    d.text((70, H - 52), "* 계산 조건: MOPAC 23.2.5, PM6 OPT PKA CHARGE=0 (CHARGES 점검 정상: NO CHARGES FOUND).", font=f_small, fill=GRAY)
    img.save(out / "fig6_mopac_pka_homo_lumo.png")


# ---------------------------------------------------------------------------
# 4. fig7_harness_tuning_comparison.png (v1->v2 튜닝 + OpenCode/Pi/Feynman 3종 비교)
# ---------------------------------------------------------------------------
def make_fig7_harness(out: Path):
    W, H = 1900, 900
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, True)
    f_sub = get_font(22, False)
    f_panel = get_font(25, True)
    f_label = get_font(20, True)
    f_small = get_font(18, False)
    f_big = get_font(23, True)

    d.text((70, 40), "SKILL 프롬프트 개선(v1 → v2) 및 에이전트 하네스 3종(OpenCode · Pi · Feynman) 정량 비교", font=f_title, fill=NAVY)
    d.text((70, 90), "동일 모델(Solar Pro 4)·동일 입력(아리피프라졸) 조건에서 수치 무결성, 인용 커버리지 및 보고서 분량 비교", font=f_sub, fill=GRAY)

    # Panel A: Ungrounded Numbers (Hallucination & format errors)
    lx0, ly0, lx1, ly1 = 70, 165, 910, 805
    d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=14, fill=BG_SOFT, outline=LIGHT_GRAY, width=2)
    draw_centered(d, (lx0 + lx1) / 2, ly0 + 22, "(A) check_numbers.py 실제 화학·모델 수치 오류 건수", f_panel, NAVY)

    ax0, ay0, ax1, ay1 = lx0 + 85, ly0 + 100, lx1 - 35, ly1 - 135
    d.line([(ax0, ay0), (ax0, ay1), (ax1, ay1)], fill=NAVY, width=3)
    ymax_a = 12
    for v in [0, 3, 6, 9, 12]:
        yy = ay1 - (v / ymax_a) * (ay1 - ay0)
        d.line([(ax0, yy), (ax1, yy)], fill="#E2E8F0", width=2)
        draw_right(d, ax0 - 12, yy - 12, f"{v}건", f_small, GRAY)

    cats_a = [
        ("OpenCode\n(SKILL v1)", 9, RED, "환각2·반올림2\n소제목5"),
        ("OpenCode\n(SKILL v2)", 0, TEAL, "0건 통과\n규칙 최상"),
        ("Pi 1.10.0\n(SKILL v2)", 0, BLUE, "실제 환각 0건*\n안정 생성"),
        ("Feynman\n(SKILL v2)", 0, PURPLE, "실제 환각 0건*\n표 10개"),
    ]
    bw = 115
    gap = 55
    sx = ax0 + 42
    for i, (lbl, val, col, note) in enumerate(cats_a):
        bx = sx + i * (bw + gap)
        by = ay1 - (val / ymax_a) * (ay1 - ay0)
        if val > 0:
            d.rounded_rectangle([bx, by, bx + bw, ay1], radius=8, fill=col, outline=NAVY, width=2)
        else:
            d.line([(bx, ay1 - 4), (bx + bw, ay1 - 4)], fill=col, width=8)
        draw_centered(d, bx + bw / 2, by - 34, f"{val}건", f_big, col)
        draw_centered(d, bx + bw / 2, ay1 + 12, lbl.split("\n")[0], f_label, NAVY)
        draw_centered(d, bx + bw / 2, ay1 + 38, lbl.split("\n")[1], f_small, GRAY)
        for k, nl in enumerate(note.split("\n")):
            draw_centered(d, bx + bw / 2, ay1 + 64 + k * 22, nl, f_small, col)

    # Panel B: Verified Numbers & Line Count
    rx0, ry0, rx1, ry1 = 955, 165, 1830, 805
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=14, fill=BG_SOFT, outline=LIGHT_GRAY, width=2)
    draw_centered(d, (rx0 + rx1) / 2, ry0 + 22, "(B) 검증된 인용 수치 수 및 보고서 분량(줄 수)", f_panel, NAVY)

    bx0, by0, bx1, by1 = rx0 + 85, ry0 + 100, rx1 - 35, ry1 - 135
    d.line([(bx0, by0), (bx0, by1), (bx1, by1)], fill=NAVY, width=3)
    ymax_b = 300
    for v in [0, 75, 150, 225, 300]:
        yy = by1 - (v / ymax_b) * (by1 - by0)
        d.line([(bx0, yy), (bx1, yy)], fill="#E2E8F0", width=2)
        draw_right(d, bx0 - 12, yy - 12, f"{v}", f_small, GRAY)

    # Legend
    d.rectangle([bx1 - 365, by0 - 38, bx1 - 345, by0 - 18], fill=TEAL)
    d.text((bx1 - 337, by0 - 40), "검증 수치 수(개)", font=f_small, fill=NAVY)
    d.rectangle([bx1 - 175, by0 - 38, bx1 - 155, by0 - 18], fill=PURPLE)
    d.text((bx1 - 147, by0 - 40), "보고서 줄 수", font=f_small, fill=NAVY)

    cats_b = [
        ("OpenCode\n(SKILL v1)", 98, 243),
        ("OpenCode\n(SKILL v2)", 89, 199),
        ("Pi 1.10.0\n(SKILL v2)", 121, 237),
        ("Feynman\n(SKILL v2)", 130, 264),
    ]
    w1 = 56
    inner_gap = 10
    gw = 2 * w1 + inner_gap
    ggap = 58
    sx2 = bx0 + 38
    for i, (lbl, n_num, n_line) in enumerate(cats_b):
        gx = sx2 + i * (gw + ggap)
        y_n = by1 - (n_num / ymax_b) * (by1 - by0)
        y_l = by1 - (n_line / ymax_b) * (by1 - by0)
        d.rounded_rectangle([gx, y_n, gx + w1, by1], radius=6, fill=TEAL, outline=NAVY, width=2)
        d.rounded_rectangle([gx + w1 + inner_gap, y_l, gx + gw, by1], radius=6, fill=PURPLE, outline=NAVY, width=2)
        draw_centered(d, gx + w1 / 2, y_n - 28, f"{n_num}", f_label, TEAL)
        draw_centered(d, gx + w1 + inner_gap + w1 / 2, y_l - 28, f"{n_line}", f_label, PURPLE)
        draw_centered(d, gx + gw / 2, by1 + 12, lbl.split("\n")[0], f_label, NAVY)
        draw_centered(d, gx + gw / 2, by1 + 38, lbl.split("\n")[1], f_small, GRAY)

    d.text((70, H - 52), "* Pi 1.10.0·Feynman의 원본 5건은 {width=80%} 표기 오탐이며 실제 수치 환각은 3종 모두 0건(화학 서술 정확성은 별도 검수, 각 1회 실행 사례).", font=f_small, fill=GRAY)
    img.save(out / "fig7_harness_tuning_comparison.png")


# ---------------------------------------------------------------------------
# 5. fig8_yield_model_disagreement.png (도메인 밖 vs 범위 내 수율 모델 괴리 비교)
# ---------------------------------------------------------------------------
def make_fig8_yield_disagreement(data_dir: Path, out: Path):
    s = json.loads((data_dir / "summary.json").read_text(encoding="utf-8-sig"))
    br = json.loads((data_dir / "extra" / "brexpiprazole_extension.json").read_text(encoding="utf-8-sig"))

    yb1 = s["yields"]["yieldbert"][0]["raw_model_output_percent"]
    yb2 = s["yields"]["yieldbert"][1]["raw_model_output_percent"]
    dr1 = s["yields"]["drfp"][0]["raw_model_output_percent"]
    dr2 = s["yields"]["drfp"][1]["raw_model_output_percent"]
    ybb = br["yieldbert_yield_percent"]
    drb = br["drfp_xgb_yield_percent"]

    W, H = 1800, 880
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, True)
    f_sub = get_font(22, False)
    f_label = get_font(23, True)
    f_small = get_font(20, False)
    f_val = get_font(23, True)

    d.text((70, 40), "적용 범위(Applicability Domain)에 따른 수율 모델 원시 출력 비교", font=f_title, fill=NAVY)
    d.text((70, 90), "학습 범위 밖(아리피프라졸 2단계)은 29.32 %p 차이를 보였으며, Buchwald–Hartwig 유형인 브렉스피프라졸 단일 사례는 7.08 %p 차이를 보임", font=f_sub, fill=GRAY)

    x0, y0, x1, y1 = 130, 190, 1690, 690
    d.rectangle([x0, y0, x1, y1], fill=BG_SOFT, outline=LIGHT_GRAY, width=2)

    # Highlight in-domain zone on right third
    in_x0 = x0 + int((x1 - x0) * 0.66)
    d.rectangle([in_x0, y0, x1, y1], fill="#EDF7F6", outline=TEAL, width=2)
    draw_centered(d, (x0 + in_x0) / 2, y0 + 16, "학습 범위 밖 (Out-of-Domain: 진단값 전용)", f_label, RED)
    draw_centered(d, (in_x0 + x1) / 2, y0 + 16, "반응 유형 범위 내 (단, 기질·조건 한계)", f_label, TEAL)

    for v in [0, 20, 40, 60, 80, 100]:
        yy = y1 - (v / 100.0) * (y1 - y0 - 50)
        d.line([(x0, yy), (x1, yy)], fill="#E2E8F0", width=2)
        draw_right(d, x0 - 16, yy - 12, f"{v}%", f_small, GRAY)

    # Legend
    d.rectangle([1200, 138, 1226, 162], fill=TEAL)
    d.text((1236, 136), "Yield-BERT 원시 출력(%)", font=f_small, fill=NAVY)
    d.rectangle([1480, 138, 1506, 162], fill=PURPLE)
    d.text((1516, 136), "DRFP + XGBoost 원시 출력(%)", font=f_small, fill=NAVY)

    groups = [
        ("아리피프라졸 1단계\n(윌리엄슨 에터 합성)", yb1, dr1, x0 + 250),
        ("아리피프라졸 2단계\n(아민 N-알킬화)", yb2, dr2, x0 + 760),
        ("브렉스피프라졸 확장\n(Buchwald–Hartwig)", ybb, drb, x0 + 1290),
    ]
    bw = 110
    for lbl, v1, v2, cx in groups:
        y_v1 = y1 - (v1 / 100.0) * (y1 - y0 - 50)
        y_v2 = y1 - (v2 / 100.0) * (y1 - y0 - 50)
        d.rounded_rectangle([cx - bw - 12, y_v1, cx - 12, y1], radius=8, fill=TEAL, outline=NAVY, width=2)
        d.rounded_rectangle([cx + 12, y_v2, cx + bw + 12, y1], radius=8, fill=PURPLE, outline=NAVY, width=2)
        draw_centered(d, cx - bw / 2 - 12, y_v1 - 34, f"{v1:.2f}%", f_val, TEAL)
        draw_centered(d, cx + bw / 2 + 12, y_v2 - 34, f"{v2:.2f}%", f_val, PURPLE)

        diff = abs(v1 - v2)
        y_top = min(y_v1, y_v2) - 82
        col_badge = RED if diff > 20 else (ORANGE if diff > 10 else TEAL)
        bg_badge = RED_LIGHT if diff > 20 else ("#FEEBC8" if diff > 10 else TEAL_LIGHT)
        d.rounded_rectangle([cx - 110, y_top, cx + 110, y_top + 40], radius=10, fill=bg_badge, outline=col_badge, width=2)
        draw_centered(d, cx, y_top + 7, f"모델 간 격차 {diff:.2f} %p", f_small, col_badge)

        l1, l2 = lbl.split("\n")
        draw_centered(d, cx, y1 + 18, l1, f_label, NAVY)
        draw_centered(d, cx, y1 + 48, l2, f_small, GRAY)

    d.text((70, H - 52), "* 세 반응 모두 조건 성분 미입력 진단값이며, 브렉스피프라졸 Yield-BERT(57.55%)는 대조군 B 실측값과 동일해 재추론 검증이 필요한 참고값임.", font=f_small, fill=GRAY)
    img.save(out / "fig8_yield_model_disagreement.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    annotate_fig1_route(args.out)
    make_fig5_episuite(args.dir, args.out)
    make_fig6_mopac(args.dir, args.out)
    make_fig7_harness(args.out)
    make_fig8_yield_disagreement(args.dir, args.out)
    print("추가 그림 생성 및 fig1_route.png 주석 보강 완료:", args.out)


if __name__ == "__main__":
    main()
