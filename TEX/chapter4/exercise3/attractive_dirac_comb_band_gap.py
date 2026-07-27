import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import root_scalar

def scattering_func(z, a):
    # np.sinc(x) = sin(pi*x)/(pi*x), so use x=z/pi for sin(z)/z.
    # The minus sign is for an attractive delta potential and is consistent
    # with bound_func under the continuation z -> 1j*z.
    return np.cos(z) + a * np.sinc(z / np.pi)


def find_roots(func, z_min=0.0, z_max=50.0, samples=10001,
               value_tol=1e-10, root_tol=1e-9):
    """Find all roots, including roots very close to a band edge."""
    grid = np.linspace(z_min, z_max, samples)
    values = np.asarray(func(grid), dtype=float)
    roots = []

    for left, right, f_left, f_right in zip(
        grid[:-1], grid[1:], values[:-1], values[1:]
    ):
        if not (np.isfinite(f_left) and np.isfinite(f_right)):
            continue

        if abs(f_left) <= value_tol:
            candidate = left
        elif f_left * f_right < 0.0:
            candidate = root_scalar(
                func, bracket=(left, right), method="brentq", xtol=1e-12
            ).root
        else:
            continue

        if not roots or abs(candidate - roots[-1]) > root_tol:
            roots.append(candidate)

    if abs(values[-1]) <= value_tol:
        if not roots or abs(grid[-1] - roots[-1]) > root_tol:
            roots.append(grid[-1])

    return roots

a_values = np.array([0.5, 1.0, 2.0, 3.0])

fig, ax = plt.subplots(1, 4, figsize=(24, 5), sharex=True, constrained_layout=True)
    
for idx, a in enumerate(a_values):
    # Scattering states
    def equation_0(z):
        return scattering_func(z, a) - 1
        
    roots_0 = [root**2 for root in find_roots(equation_0)]
    band_gap_0 = np.diff(np.array(roots_0))

    def equation_1(z):
        return scattering_func(z, a) + 1
            
    roots_1 = [root**2 for root in find_roots(equation_1)]
    band_gap_1 = np.diff(np.array(roots_1))

    ax[idx].plot(np.arange(len(band_gap_0[1::2]))+1, band_gap_0[1::2], "ro", label=r"$k = 0$")
    ax[idx].plot(np.arange(len(band_gap_1[0::2]))+1, band_gap_1[0::2], "bx", label=r"$k = \pm \pi / a$")
    ax[idx].axhline(4*a, 0.0, 1.0, linestyle="dashed", color="black", linewidth=1)

ax[0].set_ylim(1.88, 2.02)
ax[0].set_yticks([1.9, 1.95, 2.0], [1.9, 1.95, 2.0], fontsize=20)
ax[0].text(1.0, 2.005, r"(a) Scattering state, $\frac{m\alpha a}{\hbar^2}=0.5$", fontsize=20)

ax[1].set_ylim(3.6, 4.08)
ax[1].set_yticks([3.6, 3.8, 4.0], [3.6, 3.8, 4.0], fontsize=20)
ax[1].text(1.0, 4.03, r"(b) Scattering state, $\frac{m\alpha a}{\hbar^2}=1.0$", fontsize=20)

ax[2].set_ylim(6.5, 8.25)
ax[2].set_yticks([6.5, 7.0, 7.5, 8.0], [6.5, 7.0, 7.5, 8.0], fontsize=20)
ax[2].text(1.0, 8.1, r"(c) Scattering state, $\frac{m\alpha a}{\hbar^2}=2.0$", fontsize=20)

ax[3].set_ylim(8.9, 12.5)
ax[3].set_yticks([9.0, 10.0, 11.0, 12.0], [9.0, 10.0, 11.0, 12.0], fontsize=20)
ax[3].text(1.0, 12.2, r"(d) Scattering state, $\frac{m\alpha a}{\hbar^2}=3.0$", fontsize=20)

ax[0].set_xticks([1, 3, 5, 7], [1, 3, 5, 7], fontsize=20)
ax[1].set_xticks([1, 3, 5, 7], [1, 3, 5, 7], fontsize=20)
ax[2].set_xticks([1, 3, 5, 7], [1, 3, 5, 7], fontsize=20)
ax[3].set_xticks([1, 3, 5, 7], [1, 3, 5, 7], fontsize=20)

fig.supxlabel("Band gap index", fontsize=25)
fig.supylabel(r"Band gap energy ($\hbar^2 / 2m a^2$)", fontsize=25)

# === Collect legend handles and labels from all axes ===
handles = []
labels = []

h, l = ax[0].get_legend_handles_labels()
handles.extend(h)
labels.extend(l)

# === Place a single legend centered below the entire figure ===
fig.legend(handles, labels,
           loc='center right',
           ncol=1,             # adjust how many columns you want
           bbox_to_anchor=(0.57, -0.15),  # vertical shift
           fontsize=25,
           frameon=True)

plt.savefig("attractive_dirac_comb_band_gap.pdf", bbox_inches="tight")
