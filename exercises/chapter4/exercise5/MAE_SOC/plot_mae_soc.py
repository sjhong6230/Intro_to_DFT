#!/usr/bin/env python3
"""Plot bcc Fe magnetocrystalline anisotropy versus SOC scaling."""

from pathlib import Path
import re
import subprocess

import numpy as np
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
DIRECTIONS = ("001", "110", "111")
RY_TO_MEV = 13.605693122994 * 1000.0


def total_energy(output_file: Path) -> float:
    """Return the last total energy marked by '!' in a QE output, in Ry."""
    result = subprocess.run(
        ["grep", "!", str(output_file)],
        check=True,
        capture_output=True,
        text=True,
    )
    lines = [line for line in result.stdout.splitlines() if "total energy" in line]
    if not lines:
        raise ValueError(f"No total-energy line found in {output_file}")

    match = re.search(
        r"total energy\s*=\s*([-+]?\d+(?:\.\d*)?(?:[Ee][-+]?\d+)?)",
        lines[-1],
    )
    if match is None:
        raise ValueError(f"Could not parse energy from: {lines[-1]}")
    return float(match.group(1))


def main() -> None:
    # A folder number is ten times the SOC scaling value.
    folders = sorted(
        (path for path in ROOT.iterdir() if path.is_dir() and path.name.isdigit()),
        key=lambda path: int(path.name),
    )
    if not folders:
        raise FileNotFoundError(f"No numbered calculation folders found in {ROOT}")

    soc_scaling = []
    delta_110 = []
    delta_111 = []

    print(f"{'SOC scale':>10} {'E110-E001 (meV)':>18} {'E111-E001 (meV)':>18}")
    for folder in folders:
        energies = {
            direction: total_energy(folder / f"Fe.scf.{direction}.out")
            for direction in DIRECTIONS
        }
        scale = int(folder.name) / 10.0
        d110 = (energies["110"] - energies["001"]) * RY_TO_MEV
        d111 = (energies["111"] - energies["001"]) * RY_TO_MEV

        soc_scaling.append(scale)
        delta_110.append(d110)
        delta_111.append(d111)
        print(f"{scale:10.2f} {d110:18.8f} {d111:18.8f}")

    fig, ax = plt.subplots(figsize=(6.4, 5.0))
    ax.plot(soc_scaling, np.array(delta_110)*1000, "o-", label=r"$E_{110}-E_{001}$")
    ax.plot(soc_scaling, np.array(delta_111)*1000, "s-", label=r"$E_{111}-E_{001}$")
    ax.axhline(0.0, color="black", linestyle="--", linewidth=0.8)
    ax.set_xlabel("SOC scaling", fontsize=25)
    ax.set_ylabel(r"Energy difference ($\mu$eV)", fontsize=25)
    ax.set_xticks([0.0,0.2,0.4,0.6,0.8,1.0], ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=20)
    ax.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.5], ["0", "0.5", "1.0", "1.5", "2.0", "2.5"], fontsize=20)
    ax.legend(fontsize=25)
    fig.tight_layout()
    output = ROOT / "mae_vs_soc.pdf"
    fig.savefig(output, bbox_inches="tight")
    print(f"\nSaved plot to {output}")


if __name__ == "__main__":
    main()
