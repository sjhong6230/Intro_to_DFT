"""Plot the Al band structure from Quantum ESPRESSO output files."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

SYMMETRY_X_RE = re.compile(
    r"high-symmetry\s+point:.*?x\s+coordinate\s+"
    r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?)",
    re.IGNORECASE,
)

FERMI_ENERGY_RE = re.compile(
    r"the\s+Fermi\s+energy\s+is\s+"
    r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?)\s*eV",
    re.IGNORECASE,
)


def read_bands(path: Path) -> list[np.ndarray]:
    """Read blank-line-separated bands from a bands.dat.gnu file."""
    bands: list[np.ndarray] = []
    current_band: list[tuple[float, float]] = []

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            if current_band:
                bands.append(np.asarray(current_band, dtype=float))
                current_band = []
            continue

        fields = line.split()
        if len(fields) >= 2:
            current_band.append((float(fields[0]), float(fields[1])))

    if current_band:
        bands.append(np.asarray(current_band, dtype=float))

    if not bands:
        raise ValueError(f"No band energies were found in {path}")
    return bands


def read_symmetry_x(path: Path) -> list[float]:
    """Read high-symmetry-point x coordinates from bands.x output."""
    text = path.read_text(encoding="utf-8", errors="replace")
    coordinates = [float(value) for value in SYMMETRY_X_RE.findall(text)]
    if not coordinates:
        raise ValueError(f"No high-symmetry x coordinates were found in {path}")
    return coordinates


def read_fermi_energy(path: Path) -> float:
    """Read the final Fermi energy, in eV, from a pw.x SCF output."""
    text = path.read_text(encoding="utf-8", errors="replace")
    energies = FERMI_ENERGY_RE.findall(text)
    if not energies:
        raise ValueError(f"No Fermi energy was found in {path}")
    return float(energies[-1])


def read_vacuum_level(path: Path) -> float:
    """Run average_potential.py and return its vacuum level in eV."""
    average_potential_script = Path(__file__).resolve().with_name(
        "average_potential.py"
    )
    result = subprocess.run(
        [sys.executable, str(average_potential_script), str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise ValueError(
            f"Could not parse the vacuum level from {average_potential_script}: "
            f"{result.stdout!r}"
        ) from exc


def read_k_labels(path: Path) -> list[str]:
    """Read labels following '!' in a K_POINTS crystal_b path."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()

    for index, line in enumerate(lines):
        if line.strip().lower().startswith("k_points") and "crystal_b" in line.lower():
            number_of_points = int(lines[index + 1].split()[0])
            path_lines = lines[index + 2 : index + 2 + number_of_points]
            labels = []
            for path_line in path_lines:
                if "!" not in path_line:
                    raise ValueError(
                        f"A k-point path entry in {path} has no label: {path_line}"
                    )
                label = path_line.split("!", maxsplit=1)[1].strip()
                labels.append(r"$\mathrm{\Gamma}$" if label.lower() in {"gamma", "g"} else rf"$\mathrm{{{label}}}$")
            return labels

    return []


def find_label_file(band_directory: Path, requested: Path | None) -> tuple[Path, list[str]]:
    """Use the requested input, falling back to the bands-path input."""
    candidates = (
        [requested]
        if requested is not None
        else [band_directory / "C.scf.in", band_directory / "C.nscf.in"]
    )

    for candidate in candidates:
        if candidate is not None and candidate.is_file():
            labels = read_k_labels(candidate)
            if labels:
                return candidate, labels

    checked = ", ".join(str(path) for path in candidates if path is not None)
    raise ValueError(f"No labeled K_POINTS crystal_b path was found in: {checked}")


def parse_arguments() -> argparse.Namespace:
    script_directory = Path(__file__).resolve().parent
    reference_directory = script_directory

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--energies",
        type=Path,
        default=reference_directory / "C.bands.dat.gnu",
        help="Quantum ESPRESSO bands.dat.gnu file",
    )
    parser.add_argument(
        "--bands-output",
        type=Path,
        default=reference_directory / "C.bands.out",
        help="Quantum ESPRESSO bands.x output",
    )
    parser.add_argument(
        "--scf-output",
        type=Path,
        default=reference_directory / "C.scf.out",
        help="Quantum ESPRESSO pw.x SCF output containing the Fermi energy",
    )
    parser.add_argument(
        "--potential",
        type=Path,
        default=reference_directory / "potential.plot",
        help="Quantum ESPRESSO plotrho.x potential file used to find the vacuum level",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Input containing a labeled K_POINTS crystal_b path",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=script_directory / "C_band_structure.pdf",
        help="Output figure",
    )
    parser.add_argument(
        "--ylim",
        type=float,
        nargs=2,
        metavar=("MIN", "MAX"),
        help="Optional energy-axis limits in eV",
    )
    parser.add_argument("--show", action="store_true", help="Display the plot")
    return parser.parse_args()


def main() -> None:
    args = parse_arguments()
    band_directory = Path(__file__).resolve().parent

    bands = read_bands(args.energies)
    symmetry_x = read_symmetry_x(args.bands_output)
    vacuum_level = read_vacuum_level(args.potential)
    fermi_energy = read_fermi_energy(args.scf_output) - vacuum_level
    label_file, labels = find_label_file(band_directory, args.input)

    if len(symmetry_x) != len(labels):
        raise ValueError(
            f"Found {len(symmetry_x)} symmetry coordinates in {args.bands_output}, "
            f"but {len(labels)} labels in {label_file}"
        )

    figure, axis = plt.subplots(figsize=(6.0, 4.0))
    for band in bands:
        axis.plot(
            band[:, 0],
            band[:, 1] - vacuum_level,
            color="black",
            linewidth=1.0,
        )

    for coordinate in symmetry_x:
        axis.axvline(coordinate, color="0.75", linestyle="--", linewidth=0.8, zorder=0)

    axis.axhline(
        fermi_energy,
        color="0.75",
        linestyle="--",
        linewidth=0.8
    )
    axis.set_xlim(symmetry_x[0], symmetry_x[-1])
    axis.set_xticks(symmetry_x, labels, fontsize=20)
    axis.set_ylabel(r"$E-E_{\mathrm{vac}}$ (eV)", fontsize=25)
    if args.ylim is not None:
        axis.set_ylim(*args.ylim)

    axis.set_yticks([-30,-20,-10,0,10], labels=["-30","-20","-10","0","10"], fontsize=20)

    axis.tick_params(direction="in", top=True, right=True)
    figure.tight_layout()
    figure.savefig(args.output, bbox_inches="tight")
    print(f"Vacuum level: {vacuum_level:.6f} eV")
    print(f"Fermi energy relative to vacuum: {fermi_energy:.6f} eV")
    print(f"Saved band structure to {args.output}")

    if args.show:
        plt.show()
    else:
        plt.close(figure)


if __name__ == "__main__":
    main()
