#!/usr/bin/env python
"""Render a 3D CPK (van der Waals sphere) image from an SDF file using matplotlib + RDKit."""

import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
from rdkit import Chem

VDW_RADII = {"H": 1.20, "C": 1.70, "N": 1.55, "O": 1.52, "Br": 1.85, "Cl": 1.75}
CPK_COLORS = {"H": "#E5E7EB", "C": "#4B5563", "N": "#2563EB", "O": "#DC2626", "Br": "#991B1B", "Cl": "#16A34A"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sdf", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    mol = Chem.MolFromMolFile(str(args.sdf), removeHs=False)
    conf = mol.GetConformer()

    # Find reactive C bonded to Br
    center_idx, leaving_idx = None, None
    for atom in mol.GetAtoms():
        if atom.GetSymbol() == "Br":
            for nbr in atom.GetNeighbors():
                if nbr.GetSymbol() == "C":
                    center_idx, leaving_idx = nbr.GetIdx(), atom.GetIdx()
                    break

    fig = plt.figure(figsize=(7.2, 5.2), dpi=200)
    ax = fig.add_subplot(111, projection="3d")

    coords = np.array([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z] for i in range(mol.GetNumAtoms())])
    u = np.linspace(0, 2 * np.pi, 22)
    v = np.linspace(0, np.pi, 14)

    for i, atom in enumerate(mol.GetAtoms()):
        sym = atom.GetSymbol()
        r = VDW_RADII.get(sym, 1.6) * 0.65
        col = "#F59E0B" if i == center_idx else CPK_COLORS.get(sym, "#9CA3AF")
        x = coords[i, 0] + r * np.outer(np.cos(u), np.sin(v))
        y = coords[i, 1] + r * np.outer(np.sin(u), np.sin(v))
        z = coords[i, 2] + r * np.outer(np.ones_like(u), np.cos(v))
        ax.plot_surface(x, y, z, color=col, shade=True, linewidth=0, antialiased=True, alpha=0.96)

    if center_idx is not None and leaving_idx is not None:
        vec = coords[center_idx] - coords[leaving_idx]
        vec = vec / np.linalg.norm(vec)
        elev = np.degrees(np.arcsin(vec[2]))
        azim = np.degrees(np.arctan2(vec[1], vec[0]))
        ax.view_init(elev=elev, azim=azim)
        p_start = coords[center_idx] + vec * 3.2
        p_end = coords[center_idx] + vec * 1.1
        ax.quiver(p_start[0], p_start[1], p_start[2], p_end[0] - p_start[0], p_end[1] - p_start[1], p_end[2] - p_start[2],
                  color="#0D9488", linewidth=2.5, arrow_length_ratio=0.35)

    ax.set_box_aspect([1, 1, 1])
    max_range = np.ptp(coords, axis=0).max() / 1.8
    mid = coords.mean(axis=0)
    ax.set_xlim(mid[0] - max_range, mid[0] + max_range)
    ax.set_ylim(mid[1] - max_range, mid[1] + max_range)
    ax.set_zlim(mid[2] - max_range, mid[2] + max_range)
    ax.set_axis_off()
    plt.rcParams["font.family"] = "Malgun Gothic"
    ax.set_title("2단계 중간체(O=C1CCc2ccc(OCCCCBr)cc2N1) 접근 방향 3D CPK 모형\n(주황: 반응 중심 C-Br 탄소, 청록 화살표: 피페라진 친핵체 접근 방향)", fontsize=10)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(args.out, dpi=200)
    plt.close(fig)
    print("3D CPK 이미지 저장:", args.out)


if __name__ == "__main__":
    main()
