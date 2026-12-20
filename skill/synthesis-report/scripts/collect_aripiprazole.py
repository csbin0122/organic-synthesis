#!/usr/bin/env python
"""Collect raw outputs in results/aripiprazole/raw into summary.json and tables/*.csv."""

import argparse
import csv
import json
from pathlib import Path

K0 = 273.15


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path: Path, header: list[str], rows: list[list]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    default_dir = Path(__file__).resolve().parents[3] / "results" / "aripiprazole"
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", type=Path, default=default_dir, help="결과 폴더 경로 (기본: results/aripiprazole)")
    args = ap.parse_args()
    base = args.dir.resolve()
    raw = base / "raw"
    names_data = read_json(base / "names.json")
    compounds = names_data["compounds"]
    rxn_classes = names_data["reaction_classes"]

    def ko_name(smi: str) -> str:
        entry = compounds.get(smi)
        return entry["ko"] if isinstance(entry, dict) else (entry or smi)

    aiz_sum = read_json(raw / "aizynth_summary.json")
    route_rxns = read_json(raw / "route_reactions.json")
    askcos_raw = read_json(raw / "askcos_raw.json")
    yieldbert_raw = read_json(raw / "yieldbert_route_results.json")
    drfp_raw = read_json(raw / "drfp_route_results.json")
    versions = read_json(raw / "model_versions.json")

    # Parrot CSV parsing
    parrot_rows = list(csv.reader((raw / "parrot_raw.csv").open(encoding="utf-8", newline="")))
    p_header, p_body = parrot_rows[0], parrot_rows[1:]
    parrot_by_rxn = {}
    cur_rxn = None
    for r in p_body:
        if r[0]:
            cur_rxn = r[0]
            parrot_by_rxn[cur_rxn] = []
        parrot_by_rxn[cur_rxn].append(dict(zip(p_header, r)))

    steps_out = []
    step_classes = {
        "step1": ("williamson_ether_synthesis", rxn_classes["williamson_ether_synthesis"]),
        "step2": ("amine_n_alkylation", rxn_classes["amine_n_alkylation"]),
    }

    all_products_smi = {st["products"][0]["smiles"] for st in route_rxns["steps"]}
    for st in route_rxns["steps"]:
        sid = st["id"]
        rc_en, rc_ko = step_classes[sid]
        recs = []
        for r in st["reactants"]:
            stock_txt = "ZINC" if r.get("in_stock") else ("앞 단계 생성물" if r["smiles"] in all_products_smi else "재고 없음")
            recs.append({"smiles": r["smiles"], "name_ko": ko_name(r["smiles"]), "stock": stock_txt})
        prods = [{"smiles": st["products"][0]["smiles"], "name_ko": ko_name(st["products"][0]["smiles"])}]
        steps_out.append({
            "forward_step": st["forward_step"],
            "id": sid,
            "reaction_smiles": st["reaction_smiles"],
            "reaction_class": rc_en,
            "reaction_class_ko": rc_ko,
            "reactants": recs,
            "products": prods,
            "policy_name": "uspto",
            "policy_probability": round(float(st["policy_probability"]), 4),
            "template_label": st.get("classification", ""),
        })

    # Conditions section
    conditions_out = {}
    cond_table_rows = []
    parrot_keys = list(parrot_by_rxn.keys())

    for idx, st in enumerate(steps_out):
        sid = st["id"]
        reactant_smis = {r["smiles"] for r in st["reactants"]}

        ask_cands = []
        for rank, cand in enumerate(askcos_raw[sid][:3], start=1):
            comps = []
            for ag in cand["agents"]:
                if ag.get("role") == "REACTANT" or ag["smi_or_name"] in reactant_smis:
                    continue
                comps.append({"smiles": ag["smi_or_name"], "name_ko": ko_name(ag["smi_or_name"])})
            t_k = round(float(cand["temperature"]), 2)
            t_c = round(t_k - K0, 2)
            sc = round(float(cand["score"]), 5)
            flags = []
            comp_smis = {c["smiles"] for c in comps}
            if "O" in comp_smis and ("[NaH]" in comp_smis or "[Li][AlH4]" in comp_smis):
                flags.append("수소화물-물 반응 충돌")
            ask_cands.append({
                "rank": rank,
                "components": comps,
                "temperature_K": t_k,
                "temperature_C": t_c,
                "score": sc,
                "review_flags": flags,
            })

        par_cands = []
        p_key = parrot_keys[idx]
        for rank, row in enumerate(parrot_by_rxn[p_key][:3], start=1):
            slots = {}
            for slot_name in ("catalyst1", "solvent1", "solvent2", "reagent1", "reagent2"):
                val = row.get(slot_name, "").strip()
                if val:
                    slots[slot_name] = {"smiles": val, "name_ko": ko_name(val)}
            par_cands.append({
                "rank": rank,
                "slots": slots,
                "score": round(float(row["scores"]), 4),
            })

        conditions_out[sid] = {"askcos": ask_cands, "parrot": par_cands}

        for r_idx in range(3):
            a = ask_cands[r_idx]
            p = par_cands[r_idx]
            a_str = " + ".join(c["name_ko"] for c in a["components"]) or "없음"
            p_sol = " + ".join(v["name_ko"] for k, v in p["slots"].items() if "solvent" in k) or "없음"
            p_rea = " + ".join(v["name_ko"] for k, v in p["slots"].items() if "solvent" not in k) or "없음"
            cond_table_rows.append([
                st["forward_step"], r_idx + 1, a_str, a["temperature_C"], a["score"],
                p_sol, p_rea, p["score"], ", ".join(a["review_flags"]) or "충돌 없음"
            ])

    # Yields section
    yb_map = {r["step_id"]: r for r in yieldbert_raw["results"]}
    dr_map = {r["step_id"]: r for r in drfp_raw["results"]}
    yield_rows = []
    for st in steps_out:
        sid = st["id"]
        yb = yb_map[sid]
        dr = dr_map[sid]
        yield_rows.append([
            st["forward_step"],
            yb["raw_model_output_percent"],
            dr["raw_model_output_percent"],
            "예" if yb["applicable_as_yield_prediction"] else "아니오",
            "예" if dr["applicable_as_yield_prediction"] else "아니오",
            yb["reason"],
        ])

    summary = {
        "target": read_json(base / "input.json"),
        "route": {
            "target_smiles": aiz_sum["target_smiles"],
            "target_in_original_stock": aiz_sum["target_in_original_stock"],
            "statistics": aiz_sum["statistics"],
            "route_count": aiz_sum["route_count"],
            "steps": steps_out,
        },
        "conditions": conditions_out,
        "yields": {
            "yieldbert": yieldbert_raw["results"],
            "drfp": drfp_raw["results"],
            "checks": {"yieldbert": {"in_domain_controls": yieldbert_raw.get("in_domain_controls", [])}},
        },
        "models": versions["models"],
    }

    (base / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    write_csv(
        base / "tables" / "route_steps.csv",
        ["단계", "반응 SMILES", "반응 유형", "정책 확률", "출발물질 재고"],
        [[s["forward_step"], s["reaction_smiles"], s["reaction_class_ko"], s["policy_probability"],
          ", ".join(f"{r['name_ko']}({r['stock']})" for r in s["reactants"])] for s in steps_out],
    )
    write_csv(
        base / "tables" / "conditions_top3.csv",
        ["단계", "순위", "ASKCOS 성분", "ASKCOS 온도(°C)", "ASKCOS 점수", "Parrot 용매", "Parrot 시약/촉매", "Parrot 점수", "화학적 검토"],
        cond_table_rows,
    )
    write_csv(
        base / "tables" / "yields.csv",
        ["단계", "Yield-BERT 출력", "DRFP 출력(%)", "Yield-BERT 적용 가능", "DRFP 적용 가능", "판정 사유"],
        yield_rows,
    )
    write_csv(
        base / "tables" / "model_checks.csv",
        ["모델", "역할", "실행 여부", "저장소", "비고"],
        [[m["name"], m["role"], "실행 완료" if m["executed"] else "미실행", m["repo"], m["notes"]] for m in versions["models"]],
    )
    print("aripiprazole summary.json 및 tables/*.csv 생성 완료")


if __name__ == "__main__":
    main()
