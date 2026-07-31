import numpy as np
import matplotlib.pyplot as plt

cutoff = np.loadtxt("./cutoff_convergence.dat")
k_points = np.loadtxt("./kgrid_convergence.dat")

fig, ax = plt.subplots(2, 2, figsize=(10, 9.5), constrained_layout=True)

ax[0,0].plot(cutoff[:,0], (cutoff[:,1] - cutoff[-1,1])*1000*13.6/2, "ko-")
ax[0,1].plot(k_points[:,0], (k_points[:,1] - k_points[-1,1])*1000*13.6/2, "ko-")
ax[1,0].plot(cutoff[:,0], cutoff[:,2], "ko-")
ax[1,1].plot(k_points[:,0], k_points[:,2], "ko-")

ax[1,0].set_xticks([40,80,120,160])
ax[1,0].set_xticklabels(["","","",""], fontsize=20)
ax[1,0].set_xticks([40,80,120,160])
ax[1,0].set_xticklabels([40,80,120,160], fontsize=20)
ax[0,1].set_xticks([4,8,12,16])
ax[0,1].set_xticklabels(["","","",""], fontsize=20, rotation=60)
ax[1,1].set_xticks([4,8,12,16])
ax[1,1].set_xticklabels([r"$4 \times 4 \times 4$", r"$8 \times 8 \times 8$", r"$12 \times 12 \times 12$", r"$16 \times 16 \times 16$"], fontsize=20, rotation=60)

ax[0,0].set_ylim([-10,100])
ax[0,1].set_ylim([-10,100])
ax[1,0].set_ylim([0,40])
ax[1,1].set_ylim([0,40])

ax[0,0].set_yticks([0,50,100])
ax[0,0].set_yticklabels([0,50,100], fontsize=20)
ax[0,1].set_yticks([0,50,100])
ax[0,1].set_yticklabels(["","",""], fontsize=20)
ax[1,0].set_yticks([0,20,40])
ax[1,0].set_yticklabels([0,20,40], fontsize=20)
ax[1,1].set_yticks([0,20,40])
ax[1,1].set_yticklabels(["","",""], fontsize=20)


ax[0,0].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[0,1].axhline(0.0, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[1,0].axhline(cutoff[-1,2], 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)
ax[1,1].axhline(k_points[-1,2], 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)

ax[1,0].set_xlabel("Cutoff (Ry)", fontsize=25)
ax[1,1].set_xlabel("$k$-grid", fontsize=25)
ax[0,0].set_ylabel("Energy / atom (meV)", fontsize=25)
ax[1,0].set_ylabel("Stress (kbar)", fontsize=25)

ax[0,0].set_title(r"(a) $k$-grid = $12 \times 12 \times 12$", fontsize=25)
ax[0,1].set_title("(b) Cutoff = 100 Ry", fontsize=25)

plt.savefig("convergence_energy_stress.pdf", bbox_inches="tight")