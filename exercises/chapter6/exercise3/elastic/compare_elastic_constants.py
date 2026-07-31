#!/usr/bin/env python3
"""Compare cubic elastic constants from stress-strain and acoustic phonons.

Expected inputs
---------------
stress_strain/stress_strain.dat
    kind strain sxx sxy sxz syx syy syz szx szy szz
    Stress components are Quantum ESPRESSO values in Ry/bohr^3.

acoustic_phonon/Fe.100.freq and Fe.110.freq
    ``matdyn.x`` frequency files. Frequencies are in cm^-1 and q coordinates
    are in units of 2*pi/a.

For a cubic crystal, the long-wavelength Christoffel relations are

  [100] LA: rho*v^2 = C11
  [100] TA: rho*v^2 = C44
  [110] TA1: rho*v^2 = (C11-C12)/2 = C'
  [110] TA2: rho*v^2 = C44
  [110] LA: rho*v^2 = (C11+C12+2*C44)/2.
"""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path

BOHR_M = 5.29177210903e-11
AMU_KG = 1.66053906660e-27
LIGHT_CM_S = 2.99792458e10
RY_BOHR3_TO_GPA = 1.0e-9 * 2.1798723611035e-18 / BOHR_M**3


@dataclass
class Fit:
    slope: float
    intercept: float
    r2: float


def linear_fit(x: list[float], y: list[float]) -> Fit:
    """Ordinary least-squares fit y = intercept + slope*x."""
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("A linear fit requires at least two paired values.")
    xbar = sum(x) / len(x)
    ybar = sum(y) / len(y)
    denominator = sum((value - xbar) ** 2 for value in x)
    if denominator == 0.0:
        raise ValueError("All independent-variable values are identical.")
    slope = sum((a - xbar) * (b - ybar) for a, b in zip(x, y)) / denominator
    intercept = ybar - slope * xbar
    residual = sum(
        (b - (intercept + slope * a)) ** 2 for a, b in zip(x, y)
    )
    total = sum((b - ybar) ** 2 for b in y)
    r2 = 1.0 - residual / total if total > 0.0 else 1.0
    return Fit(slope, intercept, r2)


def read_stress_strain(path: Path) -> dict[str, list[tuple[float, list[float]]]]:
    records: dict[str, list[tuple[float, list[float]]]] = {
        "uniaxial": [],
        "shear": [],
    }
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) != 11:
            raise ValueError(
                f"{path}:{line_number}: expected 11 columns, got {len(fields)}"
            )
        kind = fields[0]
        if kind not in records:
            raise ValueError(f"{path}:{line_number}: unknown strain type {kind!r}")
        records[kind].append((float(fields[1]), [float(x) for x in fields[2:]]))
    for kind, values in records.items():
        values.sort(key=lambda row: row[0])
        if len(values) < 3:
            raise ValueError(f"Need at least three {kind} points in {path}")
    return records


def stress_elastic_constants(path: Path) -> tuple[dict[str, float], dict[str, Fit]]:
    records = read_stress_strain(path)
    uniaxial = records["uniaxial"]
    shear = records["shear"]

    eu = [row[0] for row in uniaxial]
    # QE stress is compression-positive. Negate it for tensile-positive stress.
    sxx = [-row[1][0] * RY_BOHR3_TO_GPA for row in uniaxial]
    syy = [-row[1][4] * RY_BOHR3_TO_GPA for row in uniaxial]
    gamma = [row[0] for row in shear]
    sxy = [-0.5 * (row[1][1] + row[1][3]) * RY_BOHR3_TO_GPA for row in shear]

    fits = {
        "C11": linear_fit(eu, sxx),
        "C12": linear_fit(eu, syy),
        "C44": linear_fit(gamma, sxy),
    }
    constants = {name: fit.slope for name, fit in fits.items()}
    constants["Cprime"] = 0.5 * (constants["C11"] - constants["C12"])
    return constants, fits


def read_matdyn_freq(path: Path) -> list[tuple[float, list[float]]]:
    """Read q norm and three frequencies from a matdyn.x .freq file."""
    lines = [line.strip() for line in path.read_text().splitlines() if line.strip()]
    if not lines or "&plot" not in lines[0]:
        raise ValueError(f"{path} is not a recognized matdyn.x frequency file")

    points: list[tuple[float, list[float]]] = []
    body = lines[1:]
    if len(body) % 2:
        raise ValueError(f"{path}: expected alternating q and frequency lines")
    for index in range(0, len(body), 2):
        q_values = [float(x) for x in body[index].split()]
        frequencies = [float(x) for x in body[index + 1].split()]
        if len(q_values) < 4 or len(frequencies) != 3:
            raise ValueError(f"{path}: malformed point near data line {index + 2}")
        points.append((q_values[3], sorted(frequencies)))
    return points


def phonon_branch_fits(
    path: Path, nfit: int
) -> tuple[list[Fit], list[float], list[tuple[float, list[float]]]]:
    points = read_matdyn_freq(path)
    if len(points) < nfit + 1:
        raise ValueError(f"{path}: need Gamma plus {nfit} nonzero q points")
    gamma_frequencies = points[0][1]
    selected = points[1 : nfit + 1]
    q_squared = [point[0] ** 2 for point in selected]
    fits = [
        linear_fit(
            q_squared,
            [point[1][branch] ** 2 for point in selected],
        )
        for branch in range(3)
    ]
    return fits, gamma_frequencies, selected


def modulus_gpa(density: float, velocity: float) -> float:
    return density * velocity**2 / 1.0e9


def phonon_elastic_constants(
    path_100: Path,
    path_110: Path,
    nfit: int,
    lattice_bohr: float,
    mass_amu: float,
) -> tuple[dict[str, float], dict[str, Fit], dict[str, list[float]], float]:
    fits_100, gamma_100, _ = phonon_branch_fits(path_100, nfit)
    fits_110, gamma_110, _ = phonon_branch_fits(path_110, nfit)

    lattice_m = lattice_bohr * BOHR_M
    primitive_volume = 0.5 * lattice_m**3
    density = mass_amu * AMU_KG / primitive_volume

    # The fitted slope is d(nubar^2)/d(q^2), with units
    # (cm^-1)^2/q^2. Its square root is d(nubar)/dq in the acoustic
    # limit. Since omega=2*pi*c*nubar and |k|=2*pi*q/a,
    # v=a*c*sqrt[d(nubar^2)/d(q^2)].
    if any(fit.slope <= 0.0 for fit in fits_100 + fits_110):
        raise ValueError("A fitted phonon omega^2 slope is non-positive.")
    velocities_100 = [
        lattice_m * LIGHT_CM_S * math.sqrt(fit.slope) for fit in fits_100
    ]
    velocities_110 = [
        lattice_m * LIGHT_CM_S * math.sqrt(fit.slope) for fit in fits_110
    ]

    c44_100 = modulus_gpa(
        density, 0.5 * (velocities_100[0] + velocities_100[1])
    )
    c11 = modulus_gpa(density, velocities_100[2])
    cprime = modulus_gpa(density, velocities_110[0])
    c44_110 = modulus_gpa(density, velocities_110[1])
    longitudinal_110 = modulus_gpa(density, velocities_110[2])
    c12_from_ta = c11 - 2.0 * cprime
    c12_from_la = 2.0 * longitudinal_110 - c11 - 2.0 * c44_100

    constants = {
        "C11": c11,
        "C12_TA110": c12_from_ta,
        "C12_LA110": c12_from_la,
        "C44_TA100": c44_100,
        "C44_TA110": c44_110,
        "Cprime": cprime,
        "M_L110": longitudinal_110,
    }
    fits = {
        "100_TA1": fits_100[0],
        "100_TA2": fits_100[1],
        "100_LA": fits_100[2],
        "110_TA1": fits_110[0],
        "110_TA2": fits_110[1],
        "110_LA": fits_110[2],
    }
    gamma = {"100": gamma_100, "110": gamma_110}
    return constants, fits, gamma, density


def relative_difference(phonon: float, stress: float) -> float:
    return 100.0 * (phonon - stress) / stress


def print_report(
    stress: dict[str, float],
    stress_fits: dict[str, Fit],
    phonon: dict[str, float],
    phonon_fits: dict[str, Fit],
    gamma: dict[str, list[float]],
    density: float,
    nfit: int,
) -> None:
    print(f"Density: {density:.2f} kg/m^3")
    print(
        f"Phonon fit: omega^2 = intercept + slope*q^2, "
        f"first {nfit} nonzero q points"
    )
    print(
        "Gamma frequencies (cm^-1): "
        f"[100] {gamma['100']}, [110] {gamma['110']}"
    )
    print()
    print("Stress-strain fits")
    for name in ("C11", "C12", "C44"):
        fit = stress_fits[name]
        print(
            f"  {name:4s} = {stress[name]:9.3f} GPa"
            f"   intercept={fit.intercept:9.4f} GPa   R^2={fit.r2:.7f}"
        )
    print(f"  C'   = {stress['Cprime']:9.3f} GPa")
    print()
    print("Acoustic-slope fits")
    for name, fit in phonon_fits.items():
        print(
            f"  {name:7s}: slope={fit.slope:12.3f} (cm^-1)^2/q^2"
            f"   sqrt(intercept)={math.sqrt(max(fit.intercept, 0.0)):7.4f}"
            f" cm^-1   R^2={fit.r2:.7f}"
        )
    print()
    rows = [
        ("C11", stress["C11"], phonon["C11"]),
        ("C12 from [110] TA", stress["C12"], phonon["C12_TA110"]),
        ("C12 from [110] LA", stress["C12"], phonon["C12_LA110"]),
        ("C44 from [100] TA", stress["C44"], phonon["C44_TA100"]),
        ("C44 from [110] TA", stress["C44"], phonon["C44_TA110"]),
        ("C'", stress["Cprime"], phonon["Cprime"]),
    ]
    print("Comparison")
    print(f"  {'quantity':21s} {'stress (GPa)':>13s} {'phonon (GPa)':>14s} {'difference':>12s}")
    for label, stress_value, phonon_value in rows:
        difference = relative_difference(phonon_value, stress_value)
        print(
            f"  {label:21s} {stress_value:13.3f}"
            f" {phonon_value:14.3f} {difference:11.2f}%"
        )


def write_csv(
    path: Path, stress: dict[str, float], phonon: dict[str, float]
) -> None:
    rows = [
        ("C11", stress["C11"], phonon["C11"]),
        ("C12_TA110", stress["C12"], phonon["C12_TA110"]),
        ("C12_LA110", stress["C12"], phonon["C12_LA110"]),
        ("C44_TA100", stress["C44"], phonon["C44_TA100"]),
        ("C44_TA110", stress["C44"], phonon["C44_TA110"]),
        ("Cprime", stress["Cprime"], phonon["Cprime"]),
    ]
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            ["quantity", "stress_GPa", "phonon_GPa", "relative_difference_percent"]
        )
        for label, stress_value, phonon_value in rows:
            writer.writerow(
                [
                    label,
                    f"{stress_value:.8f}",
                    f"{phonon_value:.8f}",
                    f"{relative_difference(phonon_value, stress_value):.8f}",
                ]
            )


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stress",
        type=Path,
        default=script_dir
        / "stress_strain"
        / "reference_results"
        / "stress_strain.dat",
    )
    parser.add_argument(
        "--freq-100",
        type=Path,
        default=script_dir
        / "acoustic_phonon"
        / "reference_results"
        / "Fe.100.freq",
    )
    parser.add_argument(
        "--freq-110",
        type=Path,
        default=script_dir
        / "acoustic_phonon"
        / "reference_results"
        / "Fe.110.freq",
    )
    parser.add_argument(
        "--nfit",
        type=int,
        default=5,
        help="number of nonzero q points closest to Gamma (default: 5)",
    )
    parser.add_argument("--lattice-bohr", type=float, default=5.42)
    parser.add_argument("--mass-amu", type=float, default=55.845)
    parser.add_argument(
        "--csv",
        type=Path,
        help="optional path for a machine-readable comparison table",
    )
    args = parser.parse_args()

    stress, stress_fits = stress_elastic_constants(args.stress)
    phonon, phonon_fits, gamma, density = phonon_elastic_constants(
        args.freq_100,
        args.freq_110,
        args.nfit,
        args.lattice_bohr,
        args.mass_amu,
    )
    print_report(
        stress, stress_fits, phonon, phonon_fits, gamma, density, args.nfit
    )
    if args.csv:
        write_csv(args.csv, stress, phonon)
        print(f"\nWrote {args.csv}")

    max_gamma = max(abs(value) for values in gamma.values() for value in values)
    if max_gamma > 1.0:
        print(
            "\nWARNING: Gamma acoustic frequencies are not close to zero "
            f"(maximum {max_gamma:.4f} cm^-1). Add asr='simple' to the "
            "matdyn.x inputs and regenerate the .freq files before treating "
            "the comparison as a converged long-wavelength limit."
        )


if __name__ == "__main__":
    main()
