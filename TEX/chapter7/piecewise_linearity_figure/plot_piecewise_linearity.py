from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def exact_energy(q: np.ndarray) -> np.ndarray:
    return np.where(q <= 1.0, 1.00 - 0.70 * q, 0.30 + 0.52 * (q - 1.0))


def main() -> None:
    q = np.linspace(0.0, 2.0, 801)
    eta = np.where(q <= 1.0, q, q - 1.0)
    e_exact = exact_energy(q)
    curvature = eta * (1.0 - eta)
    e_semilocal = e_exact - 0.5 * curvature

    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    ax.plot(q, e_exact, "k-", label="Exact (piecewise linear)")
    ax.plot(q, e_semilocal, "r--", label="Semilocal DFT")

    ax.set_xlim(-0.05, 2.05)
    ax.set_ylim(0.15, 1.08)
    ax.set_xticks([0.0, 1.0, 2.0], [r"$N-1$", r"$N$", r"$N+1$"], fontsize=20)
    ax.set_yticks([])
    ax.set_xlabel("Electron number", fontsize=25)
    ax.set_ylabel("Total energy", fontsize=25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=25)

    fig.subplots_adjust(left=0.10, right=0.70, bottom=0.20, top=0.96)
    output = Path(__file__).with_name("piecewise_linearity.pdf")
    fig.savefig(output, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
