"""Generate 2D synthesis tree and step-by-step reaction PNG images using RDKit and Pillow."""

import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw
from rdkit import Chem
from rdkit.Chem import AllChem, Draw


def canonicalize(smiles: str) -> str:
    mol = Chem.MolFromSmiles(smiles.strip())
    return Chem.MolToSmiles(mol) if mol else smiles.strip()


def draw_reaction(rxn_smiles: str, out_path: Path, size=(900, 300)) -> None:
    """Render a single reaction SMILES string to a PNG image."""
    rxn = AllChem.ReactionFromSmarts(rxn_smiles, useSmiles=True)
    img = Draw.ReactionToImage(rxn, subImgSize=(size[0] // 3, size[1]))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))


def build_tree_from_steps(steps: list[dict]) -> tuple[str, dict[str, tuple[int, list[str]]]]:
    """Build product -> (step_idx, reactants) adjacency map and find root target SMILES."""
    children: dict[str, tuple[int, list[str]]] = {}
    all_reactants: set[str] = set()
    all_products: list[str] = []

    for idx, step in enumerate(steps, start=1):
        rxn_smiles = step.get("reaction_smiles") or step.get("smiles") or ""
        if ">>" not in rxn_smiles:
            continue
        react_part, prod_part = rxn_smiles.split(">>", 1)
        reactants = [canonicalize(r) for r in react_part.split(".") if r.strip()]
        product = canonicalize(prod_part.split(".")[0])
        children[product] = (idx, reactants)
        all_reactants.update(reactants)
        all_products.append(product)

    if not all_products:
        return "", {}
    roots = [p for p in all_products if p not in all_reactants]
    root = roots[-1] if roots else all_products[-1]
    return root, children


def draw_synthesis_tree(steps: list[dict], out_path: Path) -> None:
    """Render the full synthesis route as a top-down molecular tree PNG."""
    root, children = build_tree_from_steps(steps)
    if not root:
        return

    node_w, node_h = 220, 170
    h_gap, v_gap = 40, 70

    def count_leaves(smi: str, visited: set[str]) -> int:
        if smi not in children or smi in visited:
            return 1
        _, recs = children[smi]
        return sum(count_leaves(r, visited | {smi}) for r in recs)

    def max_depth(smi: str, visited: set[str]) -> int:
        if smi not in children or smi in visited:
            return 1
        _, recs = children[smi]
        return 1 + max(max_depth(r, visited | {smi}) for r in recs)

    total_leaves = count_leaves(root, set())
    depth = max_depth(root, set())
    canvas_w = max(800, total_leaves * (node_w + h_gap) + 80)
    canvas_h = max(420, depth * (node_h + v_gap) + 80)

    canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
    draw = ImageDraw.Draw(canvas)

    def place_node(smi: str, x_left: int, x_right: int, level: int, role_label: str, visited: set[str]) -> tuple[int, int]:
        cx = (x_left + x_right) // 2
        cy = 40 + level * (node_h + v_gap) + node_h // 2
        x0, y0 = cx - node_w // 2, cy - node_h // 2
        x1, y1 = cx + node_w // 2, cy + node_h // 2

        mol = Chem.MolFromSmiles(smi)
        if mol is not None:
            mol_img = Draw.MolToImage(mol, size=(node_w - 16, node_h - 36))
            canvas.paste(mol_img, (x0 + 8, y0 + 8))

        border_color = "#1B4F72" if level == 0 else ("#2E86C1" if smi in children else "#5D6D7E")
        draw.rectangle([x0, y0, x1, y1], outline=border_color, width=3 if level == 0 else 2)
        draw.text((x0 + 10, y1 - 22), role_label, fill=border_color)

        if smi in children and smi not in visited:
            step_idx, recs = children[smi]
            total_sub = sum(count_leaves(r, visited | {smi}) for r in recs)
            cur_x = x_left
            for r in recs:
                sub_leaves = count_leaves(r, visited | {smi})
                span = int((x_right - x_left) * (sub_leaves / max(1, total_sub)))
                child_label = f"Intermediate (Step {children[r][0]})" if r in children else "Starting Material"
                ccx, ccy = place_node(r, cur_x, cur_x + span, level + 1, child_label, visited | {smi})
                # Arrow from reactant (child) up to product (parent) for synthesis direction
                draw.line([(ccx, ccy - node_h // 2), (cx, y1)], fill="#34495E", width=2)
                draw.polygon([(cx, y1), (cx - 5, y1 + 9), (cx + 5, y1 + 9)], fill="#34495E")
                cur_x += span
            draw.text((cx + 8, y1 + 12), f"Step {step_idx}", fill="#117864")

        return cx, cy

    place_node(root, 40, canvas_w - 40, 0, "Target Product", set())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out_path))


def main() -> None:
    parser = argparse.ArgumentParser(description="Render synthesis tree and step reaction images from route_reactions.json")
    parser.add_argument("--input", type=Path, default=Path("results/route_reactions.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("results/images"))
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    steps = data.get("steps", data) if isinstance(data, dict) else data

    draw_synthesis_tree(steps, args.out_dir / "synthesis_tree.png")
    for idx, step in enumerate(steps, start=1):
        rxn_smiles = step.get("reaction_smiles") or step.get("smiles")
        if rxn_smiles:
            draw_reaction(rxn_smiles, args.out_dir / f"step{idx}_reaction.png")


if __name__ == "__main__":
    main()
