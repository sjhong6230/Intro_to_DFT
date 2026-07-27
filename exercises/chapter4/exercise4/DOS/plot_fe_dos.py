from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

dos_file = Path("Fe.dos")

# Read Fermi energy directly from the DOS-file header.
header = dos_file.read_text().splitlines()[0]
fermi_energy = float(header.split("EFermi =")[1].split()[0])

# Columns: energy (eV), spin-up DOS, spin-down DOS, integrated DOS
data = np.loadtxt(dos_file, comments="#")
energy = data[:, 0] - fermi_energy
dos_up = data[:, 1]
dos_down = -data[:, 2]  # negative: plot spin-down below the horizontal axis

occupied = energy <= 0.0

fig, ax = plt.subplots(figsize=(7.2, 4.6), constrained_layout=True)

ax.plot(energy, dos_up, color="red", lw=1.25, label="Spin up")
ax.plot(energy, dos_down, color="blue", lw=1.25, label="Spin down")

# Fill occupied states only (E - EF <= 0).
ax.fill_between(energy, 0, dos_up, where=occupied, color="red", alpha=0.25)
ax.fill_between(energy, 0, dos_down, where=occupied, color="blue", alpha=0.25)

ax.axvline(0, color="black", ls="--", lw=1)
ax.axhline(0, color="black", lw=0.8)

ax.set_xlabel(r"$E - E_{\rm F}$ (eV)", fontsize=25)
ax.set_ylabel("DOS (states/eV)", fontsize=25)
ax.legend(frameon=False, fontsize=25)
ax.set_xticks([-10,-5,0,5,10,15,20,25], ["-10", "-5", "0", "5", "10", "15", "20", "25"], fontsize=20)
ax.set_yticks([-3,-2,-1,0,1,2,3], ["3", "2", "1", "0", "1", "2", "3"], fontsize=20)
ax.grid(axis="y", alpha=0.25)

fig.savefig("Fe_dos.pdf", bbox_inches="tight")