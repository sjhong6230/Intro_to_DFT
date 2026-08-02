"""Plot graphene pi bands along Gamma -> M -> K -> Gamma.

The model contains one p_z orbital per carbon atom and nearest-neighbor
hopping only.  Distances are expressed in units of the C--C bond length.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def interpolate_path(
    points: list[np.ndarray], points_per_segment: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return k points, cumulative distances, and symmetry-point positions."""
    segments: list[np.ndarray] = []
    distances: list[np.ndarray] = []
    boundaries = [0.0]
    offset = 0.0

    for index, (start, end) in enumerate(zip(points[:-1], points[1:])):
        # Do not duplicate a joint shared by two consecutive segments.
        endpoint = index == len(points) - 2
        parameter = np.linspace(0.0, 1.0, points_per_segment, endpoint=endpoint)
        segment = start + parameter[:, None] * (end - start)
        segment_length = np.linalg.norm(end - start)

        segments.append(segment)
        distances.append(offset + parameter * segment_length)
        offset += segment_length
        boundaries.append(offset)

    return np.vstack(segments), np.concatenate(distances), np.asarray(boundaries)


def graphene_bands(
    k_points: np.ndarray, hopping: float, onsite: float
) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate the bonding and antibonding nearest-neighbor bands."""
    nearest_neighbors = np.array(
        [
            [0.0, 1.0],
            [np.sqrt(3.0) / 2.0, -0.5],
            [-np.sqrt(3.0) / 2.0, -0.5],
        ]
    )
    phase = np.exp(1j * k_points @ nearest_neighbors.T)
    splitting = abs(hopping) * np.abs(phase.sum(axis=1))
    return onsite - splitting, onsite + splitting


def plot_bands(
    output_stem: Path,
    points_per_segment: int = 300,
    hopping: float = 2.7,
    onsite: float = 0.0,
    show: bool = False,
) -> None:
    """Create a PDF band-structure plot."""
    # Reciprocal vectors for nearest-neighbor distance a_CC = 1.
    b1 = np.array([2.0 * np.pi / np.sqrt(3.0), 2.0 * np.pi / 3.0])
    b2 = np.array([0.0, 4.0 * np.pi / 3.0])

    gamma = np.zeros(2)
    m_point = b2 / 2.0
    k_point = (b1 + b2) / 3.0
    labels = [r"$\mathrm{\Gamma}$", r"$\mathrm{M}$", r"$\mathrm{K}$", r"$\mathrm{\Gamma}$"]

    path, distance, boundaries = interpolate_path(
        [gamma, m_point, k_point, gamma], points_per_segment
    )
    valence, conduction = graphene_bands(path, hopping, onsite)

    fig, ax = plt.subplots(figsize=(6.2, 4.4), constrained_layout=True)
    ax.plot(distance, conduction, color="black", linewidth=1.6)
    ax.plot(distance, valence, color="black", linewidth=1.6)

    for boundary in boundaries[1:-1]:
        ax.axvline(boundary, color="0.72", linewidth=0.8)
    reference_lines = [
        (onsite + 3.0 * abs(hopping), r"$E_0+3|t|$"),
        (onsite, r"$E_0$"),
        (onsite - 3.0 * abs(hopping), r"$E_0-3|t|$"),
    ]
    for energy, label in reference_lines:
        ax.axhline(energy, color="0.72", linewidth=0.8, linestyle="--")
        ax.annotate(
            label,
            xy=(0.0, energy),
            xycoords=("axes fraction", "data"),
            xytext=(-8, 0),
            textcoords="offset points",
            ha="right",
            va="center",
            fontsize=20,
            annotation_clip=False,
        )

    ax.set_xlim(boundaries[0], boundaries[-1])
    ax.set_xticks(boundaries, labels, fontsize=20)
    ax.set_yticks([])
    ax.set_title(r"Graphene $p_z$ bands", fontsize=25)
    ax.tick_params(axis="x", direction="in", top=True, labelsize=20)

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hopping", type=float, default=2.7, help="|t| in eV")
    parser.add_argument("--onsite", type=float, default=0.0, help="E0 in eV")
    parser.add_argument("--points", type=int, default=300, help="points per segment")
    parser.add_argument("--show", action="store_true", help="display the plot")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("graphene_band"),
        help="output path without an extension",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.points < 2:
        raise ValueError("--points must be at least 2")
    plot_bands(args.output, args.points, args.hopping, args.onsite, args.show)


if __name__ == "__main__":
    main()
