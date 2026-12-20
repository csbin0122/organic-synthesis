#!/usr/bin/env python
"""RDKit ETKDG + MMFF94 다중 컨포머로 반응 중심의 3차원 입체 접근성을 정량 분석한다.

접근 지점: 반응 중심 원자에서 이탈기(예: Cl, Br, O) 결합의 반대 방향 3.0 A 위치.
측정 지표: 접근 지점 반경 3.5 A 이내 주변 원자 수(직접 결합 원자 제외) 및 최단 거리(A).

사용 예:
  python scripts/analyze_3d_sterics.py --smiles "O=C1CCc2ccc(OCCCCCl)cc2N1" --leaving-symbol Cl --out results/aripiprazole/extra/sterics_3d.json
"""
import argparse
import json
import math
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem


def dist(a, b):
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2)


def find_center_and_leaving(mol, leaving_symbol: str):
    """Find (center_idx, leaving_idx) for the first atom matching leaving_symbol bonded to carbon."""
    for atom in mol.GetAtoms():
        if atom.GetSymbol() == leaving_symbol:
            for nbr in atom.GetNeighbors():
                if nbr.GetSymbol() == "C":
                    return nbr.GetIdx(), atom.GetIdx()
    raise SystemExit(f"이탈기({leaving_symbol})에 결합한 탄소를 찾지 못했다.")


def analyze_conformers(smiles: str, leaving_symbol: str, num_confs: int = 15, approach_dist: float = 3.0, radius: float = 3.5):
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    center_idx, leaving_idx = find_center_and_leaving(mol, leaving_symbol)

    params = AllChem.ETKDGv3()
    params.randomSeed = 20261106
    cids = list(AllChem.EmbedMultipleConfs(mol, numConfs=num_confs, params=params))
    AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=0)

    direct_nbrs = {center_idx} | {n.GetIdx() for n in mol.GetAtomWithIdx(center_idx).GetNeighbors()}
    counts = []
    min_dists = []

    for cid in cids:
        conf = mol.GetConformer(cid)
        p_c = conf.GetAtomPosition(center_idx)
        p_l = conf.GetAtomPosition(leaving_idx)
        vx, vy, vz = p_c.x - p_l.x, p_c.y - p_l.y, p_c.z - p_l.z
        norm = math.sqrt(vx * vx + vy * vy + vz * vz)
        ax = p_c.x + (vx / norm) * approach_dist
        ay = p_c.y + (vy / norm) * approach_dist
        az = p_c.z + (vz / norm) * approach_dist

        near_count = 0
        closest = 999.0
        for atom in mol.GetAtoms():
            idx = atom.GetIdx()
            if idx in direct_nbrs:
                continue
            p = conf.GetAtomPosition(idx)
            d = math.sqrt((p.x - ax) ** 2 + (p.y - ay) ** 2 + (p.z - az) ** 2)
            if d < closest:
                closest = d
            if d <= radius:
                near_count += 1
        counts.append(near_count)
        min_dists.append(round(closest, 2))

    return {
        "smiles": smiles,
        "center_atom_idx": center_idx,
        "leaving_atom_idx": leaving_idx,
        "leaving_symbol": leaving_symbol,
        "num_conformers": len(cids),
        "approach_distance_A": approach_dist,
        "probe_radius_A": radius,
        "mean_crowding_atoms": round(sum(counts) / len(counts), 2),
        "min_crowding_atoms": min(counts),
        "max_crowding_atoms": max(counts),
        "mean_closest_atom_A": round(sum(min_dists) / len(min_dists), 2),
        "min_closest_atom_A": min(min_dists),
        "accessibility": "열려 있음" if (sum(counts) / len(counts)) < 2.0 else "부분 가려짐",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--smiles", required=True)
    ap.add_argument("--leaving-symbol", default="Cl")
    ap.add_argument("--num-confs", type=int, default=15)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    result = analyze_conformers(args.smiles, args.leaving_symbol, args.num_confs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("3D 입체 접근성 분석 저장:", args.out)


if __name__ == "__main__":
    main()
