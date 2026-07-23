import numpy as np
import matplotlib.pyplot as plt

cutoff = np.loadtxt("./cutoff_convergence.dat")
k_points = np.loadtxt("./kgrid_convergence.dat")
vacuum = np.loadtxt("./vacuum_convergence.dat")

fig, ax = plt.subplots(1, 3, figsize=(15, 5.5), sharey=True, constrained_layout=True)

ax[0].plot(cutoff[:,0], (cutoff[:,1] - cutoff[-1,1])*1000*13.6/2, "ko-")
ax[1].plot(k_points[:,0], (k_points[:,1] - k_points[-1,1])*1000*13.6/2, "ko-")
ax[2].plot(vacuum[:,0] * 4.65 * 0.529, (vacuum[:,1] - vacuum[-1,1])*1000*13.6/2, "ko-")

ax[0].set_xticks([40,80,120,160])
ax[0].set_xticklabels([40,80,120,160], fontsize=20)
ax[1].set_xticks([4,8,12,16,20])
ax[1].set_xticklabels([r"$4 \times 4 \times 1$",r"$8 \times 8 \times 1$",r"$12 \times 12 \times 1$",r"$16 \times 16 \times 1$", r"$20 \times 20 \times 1$"], fontsize=20, rotation=60)
ax[2].set_xticks([5,10,15,20,25])
ax[2].set_xticklabels([5,10,15,20,25], fontsize=20)

ax[0].set_ylim([-30,100])
ax[1].set_ylim([-30,100])
ax[2].set_ylim([-30,100])

ax[0].set_yticks([0,50,100])
ax[0].set_yticklabels([0,50,100], fontsize=20)

ax[0].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[1].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[2].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)

ax[0].set_xlabel("Cutoff (Ry)", fontsize=25)
ax[1].set_xlabel("$k$-grid", fontsize=25)
ax[2].set_xlabel(r"Vacuum (${\rm \AA}$)", fontsize=25)
ax[0].set_ylabel("Energy / atom (meV)", fontsize=25)

ax[0].set_title("(a) $k$-grid = $12 \\times 12 \\times 1$\n Vacuum = 24.6 ${\\rm \\AA}$", fontsize=25)
ax[1].set_title("(b) Cutoff = 80 Ry\n Vacuum = 24.6 ${\\rm \\AA}$", fontsize=25)
ax[2].set_title("(c) Cutoff = 80 Ry\n $k$-grid = $12 \\times 12 \\times 1$", fontsize=25)

plt.savefig("convergence_energy.pdf", bbox_inches="tight")