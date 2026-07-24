import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import root_scalar

def bound_func(z, a):
    return np.cosh(z) - a * np.sinh(z)/z


def find_roots(func, z_min=0.0, z_max=10.0, samples=10001,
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

a_values = np.array([3.0, 5.0, 7.0])
k_values = np.linspace(-np.pi, np.pi, 101)

fig, ax = plt.subplots(1, 3, figsize=(19.5, 4), sharex=True, constrained_layout=True)

for idx, a in enumerate(a_values):
    n=0
    # Bound states
    for k in k_values:
        def equation(z):
            return bound_func(z, a) - np.cos(k)

        # Find roots in the range [0, 10]
        roots = []
        for i in range(1, 10):
            try:
                sol = root_scalar(equation, bracket=[i-1, i], method='bisect')
                if sol.converged:
                    roots.append(-sol.root**2)
            except ValueError:
                continue
        
        if roots:
            if n == 0:
                ax[idx].plot([k]*len(roots), roots, 'r.', label="Numerical")
                n += 1
            else:
                ax[idx].plot([k]*len(roots), roots, 'r.')

onsite_energy = -a_values**2 - 4*a_values**2 * np.exp(-2*a_values) / (1-np.exp(-2*a_values))
hopping_values = -a_values**2 * (1+a_values) * np.exp(-a_values) - 2 * a_values**2 * (1+np.exp(-2*a_values)) / (1-np.exp(-2*a_values)) * np.exp(-a_values)
overlap_values = (1+a_values) * np.exp(-a_values)

for idx, a in enumerate(a_values):
    ax[idx].plot(k_values, (onsite_energy[idx] + 2*hopping_values[idx] * np.cos(k_values))/(1+2*overlap_values[idx] * np.cos(k_values)), 'b-', label="Tight-binding")

ax[0].set_xlim(-np.pi, np.pi)
ax[1].set_xlim(-np.pi, np.pi)
ax[2].set_xlim(-np.pi, np.pi)

ax[0].set_ylim(-11,-5)
ax[1].set_ylim(-26,-23.8)
ax[2].set_ylim(-49.2,-48.7)

ax[0].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])
ax[1].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])
ax[2].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])

ax[0].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)
ax[1].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)
ax[2].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)

ax[0].set_yticks([-10,-8,-6], [-10,-8,-6], fontsize=20)
ax[1].set_yticks([-26,-25,-24], [-26,-25,-24], fontsize=20)
ax[2].set_yticks([-49.2,-49.0,-48.8], [-49.2,-49.0,-48.8], fontsize=20)

fig.supxlabel(r"     Crystal momentum $(1/a)$", fontsize=25)
fig.supylabel(r"Energy $(\hbar^2 / 2 m a^2)$", fontsize=25)

ax[0].text(-np.pi+0.1, -5.8, r"(a) Bound state, $\frac{m\alpha a}{\hbar^2}=3.0$", fontsize=25)
ax[1].text(-np.pi+0.1, -24.1, r"(b) Bound state, $\frac{m\alpha a}{\hbar^2}=5.0$", fontsize=25)
ax[2].text(-np.pi+0.1, -48.775, r"(c) Bound state, $\frac{m\alpha a}{\hbar^2}=7.0$", fontsize=25)

ax[1].legend(loc="lower center", bbox_to_anchor=(0.5, -0.92), fontsize=25)

plt.savefig("attractive_dirac_comb_TB.pdf", bbox_inches="tight")