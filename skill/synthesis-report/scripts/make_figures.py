#!/usr/bin/env python
"""summary.json 으로 보고서 그림(합성 트리 포함)을 만든다. RDKit, Pillow, matplotlib 이 필요하다.

  fig1_route_tree.png   합성 경로 트리(Tree): 목표 생성물(루트) ← 중간체 ← 출발물질 계층 구조
  fig1_route.png        정방향 합성 경로: 단계마다 출발물질 → 생성물 구조와 이름, 재고 표기
  fig2_conditions.png   단계별 1위 조건 후보(ASKCOS, Parrot)의 성분 구조
  fig3_yieldbert.png    Yield-BERT의 학습 범위 안 대조 건: 실측 대 예측 수율

사용: python make_figures.py --dir results/propranolol --out report/figures
"""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from rdkit import Chem
from rdkit.Chem import Draw

FONT_CANDIDATES = [r"C:\Windows\Fonts\malgun.ttf", "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
                   "/System/Library/Fonts/AppleSDGothicNeo.ttc"]
FONT_BOLD_CANDIDATES = [r"C:\Windows\Fonts\malgunbd.ttf", "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"]
TEAL, NAVY, GRAY, PURPLE, RED = "#006D70", "#162B48", "#47596B", "#644D99", "#B3261E"


def font(size, bold=False):
    for path in (FONT_BOLD_CANDIDATES if bold else []) + FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def canonicalize(smiles):
    mol = Chem.MolFromSmiles(smiles.strip())
    return Chem.MolToSmiles(mol) if mol else smiles.strip()


def mol_image(smiles, size):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise SystemExit("SMILES를 읽지 못했다: %s" % smiles)
    return Draw.MolToImage(mol, size=size).convert("RGB")


def wrap(draw, text, fnt, max_w):
    """줄바꿈: 공백이 없으면 문자 단위로 max_w에 맞게 나눈다."""
    lines, cur = [], ""
    for ch in text:
        trial = cur + ch
        if cur and draw.textlength(trial, font=fnt) > max_w:
            lines.append(cur)
            cur = ch.lstrip()
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines or [""]


def centered_lines(draw, cx, y, text, fnt, fill, max_w, gap=4):
    """가운데 정렬로 여러 줄을 쓰고 다음 y 를 돌려준다."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((cx - draw.textlength(line, font=fnt) / 2, y), line, font=fnt, fill=fill)
        y += fnt.size + gap
    return y


def arrow(draw, x0, x1, y, color=NAVY):
    draw.line([(x0, y), (x1, y)], fill=color, width=4)
    draw.polygon([(x1, y), (x1 - 16, y - 9), (x1 - 16, y + 9)], fill=color)


# ---------------------------------------------------------------------------------------------
def fig_route_tree(summary, out):
    """전체 합성 경로를 목표 생성물(루트)에서 출발물질(말단)로 이어지는 트리 이미지로 그린다."""
    steps = summary["route"]["steps"]
    if not steps:
        return

    children = {}
    info_map = {}
    all_reactants = set()
    all_products = []

    for st in steps:
        prod = st["products"][0]
        p_smi = canonicalize(prod["smiles"])
        info_map[p_smi] = {
            "name": prod.get("name_ko") or prod["smiles"],
            "stock": prod.get("stock", ""),
        }
        recs = []
        for r in st["reactants"]:
            r_smi = canonicalize(r["smiles"])
            info_map[r_smi] = {
                "name": r.get("name_ko") or r["smiles"],
                "stock": r.get("stock", ""),
            }
            recs.append(r_smi)
            all_reactants.add(r_smi)
        children[p_smi] = (st["forward_step"], st.get("reaction_class_ko", ""), recs)
        all_products.append(p_smi)

    roots = [p for p in all_products if p not in all_reactants]
    root = roots[-1] if roots else all_products[-1]

    f_name, f_small, f_badge = font(20, True), font(17), font(18, True)
    node_w, node_h = 300, 240
    h_gap, v_gap = 50, 88

    def count_leaves(smi, visited):
        if smi not in children or smi in visited:
            return 1
        return sum(count_leaves(r, visited | {smi}) for r in children[smi][2])

    def max_depth(smi, visited):
        if smi not in children or smi in visited:
            return 1
        return 1 + max(max_depth(r, visited | {smi}) for r in children[smi][2])

    total_leaves = count_leaves(root, set())
    depth = max_depth(root, set())
    canvas_w = max(900, total_leaves * (node_w + h_gap) + 80)
    canvas_h = max(480, depth * (node_h + v_gap) + 80)

    img = Image.new("RGB", (canvas_w, canvas_h), "white")
    d = ImageDraw.Draw(img)

    def place_node(smi, x_left, x_right, level, visited):
        cx = (x_left + x_right) // 2
        cy = 40 + level * (node_h + v_gap) + node_h // 2
        x0, y0 = cx - node_w // 2, cy - node_h // 2
        x1, y1 = cx + node_w // 2, cy + node_h // 2

        img.paste(mol_image(smi, (node_w - 20, 140)), (x0 + 10, y0 + 8))
        border = PURPLE if level == 0 else (TEAL if smi in children else NAVY)
        d.rectangle([x0, y0, x1, y1], outline=border, width=3 if level == 0 else 2)

        meta = info_map.get(smi, {"name": smi, "stock": ""})
        y_txt = centered_lines(d, cx, y0 + 150, meta["name"], f_name, border, node_w - 16, gap=2)
        sub = "목표 생성물" if level == 0 else (meta["stock"] or ("중간체" if smi in children else "출발물질"))
        centered_lines(d, cx, min(y_txt, y1 - 24), sub, f_small, GRAY, node_w - 16, gap=2)

        if smi in children and smi not in visited:
            step_no, rxn_cls, recs = children[smi]
            total_sub = sum(count_leaves(r, visited | {smi}) for r in recs)
            cur_x = x_left
            for r in recs:
                sub_l = count_leaves(r, visited | {smi})
                span = int((x_right - x_left) * (sub_l / max(1, total_sub)))
                ccx, ccy = place_node(r, cur_x, cur_x + span, level + 1, visited | {smi})
                # 정방향 합성(출발물질 -> 생성물) 화살표
                d.line([(ccx, ccy - node_h // 2), (cx, y1)], fill=NAVY, width=3)
                d.polygon([(cx, y1), (cx - 7, y1 + 12), (cx + 7, y1 + 12)], fill=NAVY)
                cur_x += span
            label = f"{step_no}단계" + (f" ({rxn_cls})" if rxn_cls else "")
            d.text((cx + 12, y1 + 18), label, font=f_badge, fill=TEAL)

        return cx, cy

    place_node(root, 40, canvas_w - 40, 0, set())
    img.save(out / "fig1_route_tree.png")


def fig_route(summary, out):
    steps = summary["route"]["steps"]
    f_name, f_small, f_head, f_big = font(28), font(22), font(28, True), font(40, True)
    cw, ch, plus_w, arrow_w, pad = 340, 230, 60, 140, 20
    head_h, cap_h = 50, 160
    row_h = head_h + ch + cap_h
    width = 2 * pad + 3 * cw + plus_w + arrow_w
    img = Image.new("RGB", (width, row_h * len(steps) + pad), "white")
    d = ImageDraw.Draw(img)
    for i, st in enumerate(steps):
        y0 = pad + i * row_h
        d.text((pad, y0), "%d단계" % st["forward_step"], font=f_head, fill=TEAL)
        d.text((pad + 110, y0 + 4), "AiZynthFinder 정책 확률 %.4f" % st["policy_probability"], font=f_small, fill=GRAY)
        ym = y0 + head_h
        x = pad
        for j, comp in enumerate(st["reactants"]):
            img.paste(mol_image(comp["smiles"], (cw, ch)), (x, ym))
            y = centered_lines(d, x + cw / 2, ym + ch + 2, comp["name_ko"] or comp["smiles"], f_name, NAVY, cw - 10)
            centered_lines(d, x + cw / 2, y + 2, comp["stock"], f_small, GRAY, cw - 10, gap=2)
            x += cw
            if j < len(st["reactants"]) - 1:
                d.text((x + plus_w / 2 - 12, ym + ch / 2 - 24), "+", font=f_big, fill=NAVY)
                x += plus_w
        arrow(d, x + 20, x + arrow_w - 15, ym + ch // 2)
        x += arrow_w
        prod = st["products"][0]
        img.paste(mol_image(prod["smiles"], (cw, ch)), (x, ym))
        y = centered_lines(d, x + cw / 2, ym + ch + 2, prod["name_ko"] or prod["smiles"], f_name, PURPLE, cw - 10)
        centered_lines(d, x + cw / 2, y + 2, st["reaction_class_ko"], f_small, GRAY, cw - 10, gap=2)
    img.save(out / "fig1_route.png")


def fig_conditions(summary, out):
    steps = summary["route"]["steps"]
    f_name, f_small, f_head, f_group = font(22), font(20), font(28, True), font(26, True)
    cell_w, cell_h = 200, 140
    ask_cols, par_cols, gap, pad = 3, 2, 70, 20
    width = 2 * pad + (ask_cols + par_cols) * cell_w + gap
    step_h = 430
    img = Image.new("RGB", (width, pad + step_h * len(steps)), "white")
    d = ImageDraw.Draw(img)
    for i, st in enumerate(steps):
        y0 = pad + i * step_h
        c = summary["conditions"][st["id"]]
        names = " + ".join(r["name_ko"] for r in st["reactants"]) + " → " + st["products"][0]["name_ko"]
        d.text((pad, y0), "%d단계  %s" % (st["forward_step"], names), font=f_head, fill=TEAL)
        a, p = c["askcos"][0], c["parrot"][0]
        groups = [
            (pad, "ASKCOS 1위", [(x["smiles"], x["name_ko"], "") for x in a["components"]],
             ["%.2f K (%.2f °C)" % (a["temperature_K"], a["temperature_C"]), "점수 %.5f" % a["score"]], a["review_flags"]),
            (pad + ask_cols * cell_w + gap, "Parrot 1위", [(v["smiles"], v["name_ko"], k) for k, v in p["slots"].items()],
             ["온도 예측 없음", "점수 %g" % p["score"]], []),
        ]
        for gx, title, comps, notes, flags in groups:
            d.text((gx, y0 + 52), title, font=f_group, fill=NAVY)
            for k, (smi, name, slot) in enumerate(comps):
                x = gx + k * cell_w
                img.paste(mol_image(smi, (cell_w, cell_h)), (x, y0 + 92))
                y = centered_lines(d, x + cell_w / 2, y0 + 92 + cell_h + 2, name, f_name, NAVY, cell_w - 8, gap=2)
                if slot:
                    centered_lines(d, x + cell_w / 2, y, slot, f_small, GRAY, cell_w - 8, gap=2)
            ny = y0 + 92 + cell_h + 80
            for line in notes:
                d.text((gx, ny), line, font=f_small, fill=GRAY)
                ny += 26
            if flags:
                d.text((gx, ny), "충돌: 물 + 수소화나트륨", font=f_small, fill=RED)
    img.save(out / "fig2_conditions.png")


def fig_yieldbert(summary, out):
    plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False
    ctr = summary.get("yields", {}).get("checks", {}).get("yieldbert", {}).get("in_domain_controls", [])
    if not ctr:
        return
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=200)
    xs = range(len(ctr))
    ax.bar([x - 0.19 for x in xs], [c["true_percent"] for c in ctr], 0.36, color="#9BB0C1", label="실측 수율")
    ax.bar([x + 0.19 for x in xs], [c["predicted_percent"] for c in ctr], 0.36, color=TEAL, label="Yield-BERT 예측")
    for x, c in zip(xs, ctr):
        ax.text(x - 0.19, c["true_percent"] + 1.5, "%.2f" % c["true_percent"], ha="center", fontsize=9, color=NAVY)
        ax.text(x + 0.19, c["predicted_percent"] + 1.5, "%.2f" % c["predicted_percent"], ha="center", fontsize=9, color=NAVY)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(["조합 %s\n절대 오차 %.2f %%p" % (c["label"], c["abs_error_pp"]) for c in ctr])
    for tick, c in zip(ax.get_xticklabels(), ctr):
        tick.set_color(RED if c["abs_error_pp"] > 20 else NAVY)
    ax.set_ylim(0, 100)
    ax.set_ylabel("수율 (%)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig3_yieldbert.png")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    summary = json.loads((args.dir / "summary.json").read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    fig_route_tree(summary, args.out)
    fig_route(summary, args.out)
    fig_conditions(summary, args.out)
    fig_yieldbert(summary, args.out)
    print("그림 저장 완료:", args.out)


if __name__ == "__main__":
    main()
