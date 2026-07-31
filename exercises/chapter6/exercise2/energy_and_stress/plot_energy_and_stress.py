"""Plot Diamond energy and stress as functions of primitive-cell volume.

The first input column is the Quantum ESPRESSO ``celldm(1)`` lattice
constant in bohr.  With ``ibrav = 2`` this is the conventional fcc cubic
lattice constant, while the two-atom Diamond primitive-cell volume is a^3/4.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


RY_TO_MEV = 13_605.693122994
BOHR_TO_ANGSTROM = 0.529_177_210_903
# -dE/dV in Ry/bohr^3 converted to the kbar used by Quantum ESPRESSO.
RY_PER_BOHR3_TO_KBAR = 147_105.080_892
N_ATOMS = 2


def input_file() -> Path:
    """Return the lattice-constant data file placed beside this script."""
    directory = Path(__file__).resolve().parent
    for name in ("lattice_constants.dat", "lattice_constant.dat"):
        candidate = directory / name
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"Could not find lattice_constant(s).dat in {directory}.")


def stress_root(volume: np.ndarray, stress_kbar: np.ndarray) -> float:
    """Find the interior zero of the Hellmann--Feynman stress curve."""
    crossings = np.flatnonzero(stress_kbar[:-1] * stress_kbar[1:] < 0.0)
    if len(crossings) != 1:
        raise ValueError(f"Expected one stress sign change; found {len(crossings)}.")

    index = crossings[0]
    volume_left, volume_right = volume[index : index + 2]
    stress_left, stress_right = stress_kbar[index : index + 2]
    return volume_left - stress_left * (volume_right - volume_left) / (stress_right - stress_left)


def main() -> None:
    data = np.loadtxt(input_file())
    if data.ndim != 2 or data.shape[1] < 3:
        raise ValueError("Input must contain lattice constant (bohr), energy (Ry), and stress (kbar).")

    lattice_constant_bohr = data[:, 0]
    total_energy_ry = data[:, 1]
    hf_stress_kbar = data[:, -1]

    # The fcc primitive cell contains one quarter of the conventional cube.
    volume_bohr3 = lattice_constant_bohr**3 / 4.0
    volume_angstrom3 = volume_bohr3 * BOHR_TO_ANGSTROM**3
    energy_mev_per_atom = (total_energy_ry - total_energy_ry.min()) * RY_TO_MEV / N_ATOMS

    # Hydrostatic pressure/stress is P = -dE/dV.  The energy and volume are
    # retained in atomic units until converting to kbar.
    numerical_stress_kbar = -np.gradient(total_energy_ry, volume_bohr3, edge_order=2) * RY_PER_BOHR3_TO_KBAR
    equilibrium_volume_angstrom3 = stress_root(volume_angstrom3, hf_stress_kbar)

    fig, (energy_ax, stress_ax) = plt.subplots(1, 2, figsize=(13, 6.5), constrained_layout=True)

    energy_ax.plot(volume_angstrom3, energy_mev_per_atom, "o-", color="k")
    energy_ax.axvline(equilibrium_volume_angstrom3, color="k", linestyle="--", linewidth=1.5)
    energy_ax.set_xlabel(r"Primitive-cell volume ($\AA^3$)", fontsize=25)
    energy_ax.set_ylabel("Energy (meV/atom)", fontsize=25)
    energy_ax.set_xticks([10.5, 11.0, 11.5, 12.0, 12.5], [r"$10.5$", r"$11.0$", r"$11.5$", r"$12.0$", r"$12.5$"], fontsize=20)
    energy_ax.set_yticks([0, 20, 40, 60, 80, 100], [0, 20, 40, 60, 80, 100], fontsize=20)

    stress_ax.plot(volume_angstrom3, hf_stress_kbar, "o:", color="r", label="Hellmann--Feynman stress")
    stress_ax.plot(volume_angstrom3, numerical_stress_kbar, "x--", color="b", label=r"$-dE/dV$ (numerical)")
    stress_ax.axhline(0.0, color="0.5", linewidth=0.8)
    stress_ax.axvline(
        equilibrium_volume_angstrom3,
        color="k",
        linestyle="--",
        linewidth=1.5,
        label=fr"Stress root: $a = {(4*equilibrium_volume_angstrom3)**(1/3):.3f}\,\AA$",
    )
    stress_ax.set_xlabel(r"Primitive-cell volume ($\AA^3$)", fontsize=25)
    stress_ax.set_ylabel("Hydrostatic stress (kbar)", fontsize=25)
    stress_ax.set_xticks([10.5, 11.0, 11.5, 12.0, 12.5], [r"$10.5$", r"$11.0$", r"$11.5$", r"$12.0$", r"$12.5$"], fontsize=20)
    stress_ax.set_yticks([-400, -200, 0, 200, 400, 600], [-400, -200, 0, 200, 400, 600], fontsize=20)
    stress_ax.legend(loc="lower center", bbox_to_anchor=(0.5,-0.675), fontsize=25)

    output = Path(__file__).resolve().parent / "energy_and_stress.pdf"
    fig.savefig(output, bbox_inches="tight")
    print(f"Stress root: a = {(4*equilibrium_volume_angstrom3)**(1/3):.8f} A per primitive cell")
    print(f"Saved figure to {output}")
    plt.show()


if __name__ == "__main__":
    main()
