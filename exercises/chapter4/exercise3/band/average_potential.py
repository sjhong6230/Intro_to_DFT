#!/usr/bin/env python3
"""Print the mean potential in a Quantum ESPRESSO plotrho.x 2-D file.

Usage:
    python average_potential.py [potential.plot]

The optional filename defaults to ``potential.plot``.  The value is printed
in the same units as the input file (normally Ry for QE potentials).
"""

from __future__ import annotations

import argparse
from pathlib import Path


def read_plotrho_values(path: Path) -> list[float]:
    """Read the (nxi + 1) by (nyi + 1) data block of a plotrho.x file."""
    tokens = path.read_text(encoding="utf-8").split()
    if len(tokens) < 2:
        raise ValueError("missing grid dimensions")

    try:
        nxi, nyi = (int(tokens[0]), int(tokens[1]))
    except ValueError as exc:
        raise ValueError("the first two fields must be integer grid dimensions") from exc

    if nxi < 0 or nyi < 0:
        raise ValueError("grid dimensions must be non-negative")

    # Skip nxi+1 x-coordinates and nyi+1 y-coordinates.
    data_start = 2 + (nxi + 1) + (nyi + 1)
    nvalues = (nxi + 1) * (nyi + 1)
    data_end = data_start + nvalues
    if len(tokens) < data_end:
        raise ValueError(
            f"expected {nvalues} grid values after the coordinate arrays, "
            f"but found only {max(0, len(tokens) - data_start)}"
        )

    try:
        return [float(value.replace("D", "E").replace("d", "e"))
                for value in tokens[data_start:data_end]]
    except ValueError as exc:
        raise ValueError("encountered a non-numeric potential value") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="potential.plot", type=Path)
    args = parser.parse_args()

    try:
        values = read_plotrho_values(args.file)
    except (OSError, ValueError) as exc:
        parser.error(f"cannot read {args.file}: {exc}")

    print(f"{sum(values) / len(values) * 13.6:.12g}")


if __name__ == "__main__":
    main()
