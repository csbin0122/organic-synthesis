#!/usr/bin/env python
"""Run AiZynthFinder retrosynthesis search for a target molecule and save raw outputs."""

import argparse
import json
from pathlib import Path
import onnxruntime  # preload before rdkit/aizynthfinder to avoid Windows DLL init conflict
from aizynthfinder.aizynthfinder import AiZynthFinder


def extract_forward_steps(route_dict: dict) -> list[dict]:
    """Traverse AiZynthFinder route dict post-order to produce forward synthesis steps."""
    steps = []

    def walk(node: dict):
        if node.get("type") != "mol":
            return
        for child in node.get("children", []):
            if child.get("type") == "reaction":
                reactant_nodes = [c for c in child.get("children", []) if c.get("type") == "mol"]
                for r in reactant_nodes:
                    walk(r)
                reactant_smiles = [r["smiles"] for r in reactant_nodes]
                product_smiles = node["smiles"]
                meta = child.get("metadata", {})
                steps.append({
                    "reaction_smiles": f"{'.'.join(reactant_smiles)}>>{product_smiles}",
                    "reactants": [{"smiles": r["smiles"], "in_stock": r.get("in_stock", False)} for r in reactant_nodes],
                    "products": [{"smiles": product_smiles}],
                    "policy_probability": meta.get("policy_probability"),
                    "template_code": meta.get("template_code"),
                    "classification": meta.get("classification", ""),
                })
                break

    walk(route_dict)
    for idx, st in enumerate(steps, start=1):
        st["forward_step"] = idx
        st["id"] = f"step{idx}"
    return steps


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--smiles", required=True)
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--raw-dir", required=True, type=Path)
    args = ap.parse_args()

    args.raw_dir.mkdir(parents=True, exist_ok=True)

    finder = AiZynthFinder(configfile=str(args.config))
    finder.expansion_policy.select("uspto")
    if "uspto" in finder.filter_policy.items:
        finder.filter_policy.select("uspto")
    finder.stock.select("zinc")

    finder.target_smiles = args.smiles
    target_in_stock = finder.target_mol in finder.stock

    finder.tree_search()
    finder.build_routes()
    stats = finder.extract_statistics()
    routes = finder.routes.dicts

    summary_payload = {
        "target_smiles": args.smiles,
        "target_in_original_stock": bool(target_in_stock),
        "statistics": stats,
        "route_count": len(routes),
        "solved_route_indices": [i for i, r in enumerate(routes) if r.get("scores", {}).get("state score", 0) > 0.9],
    }
    (args.raw_dir / "aizynth_plain_summary.json").write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (args.raw_dir / "aizynth_summary.json").write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (args.raw_dir / "aizynth_route.json").write_text(json.dumps(routes, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    selected_route = routes[0] if routes else {}
    forward_steps = extract_forward_steps(selected_route) if selected_route else []
    (args.raw_dir / "route_reactions.json").write_text(
        json.dumps({"target_smiles": args.smiles, "steps": forward_steps}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"AiZynthFinder 완료: 총 {len(routes)}개 경로, 선택 경로 {len(forward_steps)}단계, target_in_stock={target_in_stock}")


if __name__ == "__main__":
    main()
