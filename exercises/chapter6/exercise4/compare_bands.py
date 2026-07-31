#!/usr/bin/env python3
"""Compare FD and DFPT Phonopy band.yaml files point by point."""

import argparse
import math
from pathlib import Path

import yaml


def frequencies(path):
    data = yaml.safe_load(Path(path).read_text())
    return [
        sorted(branch["frequency"] for branch in point["band"])
        for point in data["phonon"]
    ]


parser = argparse.ArgumentParser()
parser.add_argument("fd", nargs="?", default="FD/band.yaml")
parser.add_argument("dfpt", nargs="?", default="PH/band.yaml")
args = parser.parse_args()

fd = frequencies(args.fd)
dfpt = frequencies(args.dfpt)
if len(fd) != len(dfpt) or any(len(a) != len(b) for a, b in zip(fd, dfpt)):
    raise ValueError("The two files do not contain the same q path and branches.")

differences = [
    abs(a - b)
    for fd_point, dfpt_point in zip(fd, dfpt)
    for a, b in zip(fd_point, dfpt_point)
]
mae = sum(differences) / len(differences)
rms = math.sqrt(sum(value * value for value in differences) / len(differences))

print(f"FD:   {args.fd}")
print(f"DFPT: {args.dfpt}")
print(f"Number of frequencies: {len(differences)}")
print(f"MAE: {mae:.6f} THz")
print(f"RMS: {rms:.6f} THz")
print(f"MAX: {max(differences):.6f} THz")
