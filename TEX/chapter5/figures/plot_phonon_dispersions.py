"""Plot the analytic dispersion relations of the 1D phonon models.

Running this script creates

    monatomic_chain_dispersion.pdf
    diatomic_chain_dispersion.pdf

in the same directory as the script.  The horizontal coordinate is the
reduced wave vector qa/pi, so the plotted interval is the first Brillouin
zone, -pi/a <= q <= pi/a.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


OUTPUT_DIRECTORY = Path(__file__).resolve().parent

BLUE = "#1769aa"
RED = "#c43c39"

plt.rcParams.update(
    {
        "font.size": 25,
        "axes.labelsize": 20,
        "axes.linewidth": 0.8,
        "legend.frameon": False,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
    }
)


def format_brillouin_zone(ax: plt.Axes) -> None:
    """Apply formatting shared by both dispersion plots."""
    ax.axvline(-1.0, color="0.65", linewidth=0.8, linestyle="--")
    ax.axvline(1.0, color="0.65", linewidth=0.8, linestyle="--")
    ax.set_xlim(-1.05, 1.05)
    ax.set_xticks([-1.0, 0.0, 1.0])
    ax.set_xticklabels([r"$-\pi/a$", r"$0$", r"$\pi/a$"])
    ax.set_xlabel(r"Wave vector $q$")
    ax.grid(axis="y", color="0.9", linewidth=0.6)


def plot_monatomic_chain(q_reduced: np.ndarray) -> None:
    """Plot omega(q) for a monatomic chain.

    Frequencies are normalized by sqrt(K/M), giving

        omega / sqrt(K/M) = 2 |sin(qa/2)|.
    """
    qa = np.pi * q_reduced
    omega = 2.0 * np.abs(np.sin(qa / 2.0))

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(q_reduced, omega, color=BLUE, linewidth=2.2)
    format_brillouin_zone(ax)
    ax.set_ylim(0.0, 2.12)
    ax.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0])
    ax.set_ylabel(r"$\omega/\sqrt{K/M}$")

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIRECTORY / "monatomic_chain_dispersion.pdf",
        bbox_inches="tight",
    )
    plt.close(fig)


def plot_diatomic_chain(
    q_reduced: np.ndarray,
    mass_1: float = 1.0,
    mass_2: float = 2.0,
) -> None:
    """Plot the acoustic and optical branches of a diatomic chain.

    K is set to one and frequencies are normalized by sqrt(K/M1).  The
    default masses therefore reproduce the M2/M1 = 2 example in chapter 5.
    """
    if mass_1 <= 0.0 or mass_2 <= 0.0:
        raise ValueError("Atomic masses must be positive.")

    qa = np.pi * q_reduced
    inverse_mass_sum = 1.0 / mass_1 + 1.0 / mass_2
    discriminant = (
        inverse_mass_sum**2
        - 4.0
        / (mass_1 * mass_2)
        * np.sin(qa / 2.0) ** 2
    )

    # Clip roundoff-sized negative values before taking square roots.
    radical = np.sqrt(np.clip(discriminant, 0.0, None))
    omega_acoustic = np.sqrt(
        np.clip(inverse_mass_sum - radical, 0.0, None)
    )
    omega_optical = np.sqrt(inverse_mass_sum + radical)

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(
        q_reduced,
        omega_optical,
        color=RED,
        linewidth=2.2,
    )
    ax.plot(
        q_reduced,
        omega_acoustic,
        color=BLUE,
        linewidth=2.2,
    )
    format_brillouin_zone(ax)
    ax.set_ylim(0.0, 1.84)
    ax.set_ylabel(r"$\omega/\sqrt{K/M_1}$")
    ax.legend(loc="center", bbox_to_anchor=(0.50, 0.52))

    ax.text(
        0.03,
        0.95,
        rf"$M_2/M_1={mass_2 / mass_1:g}$",
        transform=ax.transAxes,
        horizontalalignment="left",
        verticalalignment="top",
    )

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIRECTORY / "diatomic_chain_dispersion.pdf",
        bbox_inches="tight",
    )
    plt.close(fig)


def main() -> None:
    """Generate both figures at publication-quality sampling."""
    q_reduced = np.linspace(-1.0, 1.0, 1001)
    plot_monatomic_chain(q_reduced)
    plot_diatomic_chain(q_reduced)


if __name__ == "__main__":
    main()
