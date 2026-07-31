import numpy as np
import matplotlib.pyplot as plt

cutoff = np.loadtxt("./cutoff_convergence.dat")
k_points = np.loadtxt("./kgrid_convergence.dat")

fig, ax = plt.subplots(1, 2, figsize=(10, 5.5), sharey=True, constrained_layout=True)

ax[0].plot(cutoff[:,0], (cutoff[:,1] - cutoff[-1,1])*1000*13.6/2, "ko-")
ax[1].plot(k_points[:,0], (k_points[:,1] - k_points[-1,1])*1000*13.6/2, "ko-")

ax[0].set_xticks([20,40,60,80,100,120])
ax[0].set_xticklabels([20,40,60,80,100,120], fontsize=20)
ax[1].set_xticks([2,4,6,8,10,12])
ax[1].set_xticklabels([r"$2 \times 2 \times 2$",r"$4 \times 4 \times 4$",r"$6 \times 6 \times 6$",r"$8 \times 8 \times 8$",r"$10 \times 10 \times 10$",r"$12 \times 12 \times 12$"], fontsize=20, rotation=60)

ax[0].set_ylim([-10,100])
ax[1].set_ylim([-10,100])

ax[0].set_yticks([0,50,100])
ax[0].set_yticklabels([0,50,100], fontsize=20)

ax[0].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[1].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)

ax[0].set_xlabel("Cutoff (Ry)", fontsize=25)
ax[1].set_xlabel("$k$-grid", fontsize=25)
ax[0].set_ylabel("Energy / atom (meV)", fontsize=25)

ax[0].set_title(r"(a) $k$-grid = $6 \times 6 \times 6$", fontsize=25)
ax[1].set_title("(b) Cutoff = 80 Ry", fontsize=25)

plt.savefig("convergence_energy.pdf", bbox_inches="tight")
