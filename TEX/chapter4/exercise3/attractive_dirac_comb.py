import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import root_scalar

def bound_func(z, a):
    return np.cosh(z) - a * np.sinh(z)/z

def scattering_func(z, a):
    # np.sinc(x) = sin(pi*x)/(pi*x), so use x=z/pi for sin(z)/z.
    # The minus sign is for an attractive delta potential and is consistent
    # with bound_func under the continuation z -> 1j*z.
    return np.cos(z) + a * np.sinc(z / np.pi)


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

a_values = [0.5, 1.0, 2.0, 3.0]
k_values = np.linspace(-np.pi, np.pi, 1001)

fig, ax = plt.subplots(2, 4, figsize=(26, 13), sharex=True, constrained_layout=True)

for idx, a in enumerate(a_values):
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
            ax[0, idx].plot([k]*len(roots), roots, 'r.')

    # Scattering states
    for k in k_values:
        def equation(z):
            return scattering_func(z, a) - np.cos(k)
        
        roots = [root**2 for root in find_roots(equation)]
        
        if roots:
            ax[1, idx].plot([k]*len(roots), roots, 'b.')

ax[1,0].set_xlim(-np.pi, np.pi)
ax[1,1].set_xlim(-np.pi, np.pi)
ax[1,2].set_xlim(-np.pi, np.pi)
ax[1,3].set_xlim(-np.pi, np.pi)

ax[0,0].set_ylim(-11, 0.5)
ax[0,1].set_ylim(-11, 0.5)
ax[0,2].set_ylim(-11, 0.5)
ax[0,3].set_ylim(-11, 0.5)

ax[1,0].set_ylim(0, 100)
ax[1,1].set_ylim(0, 100)
ax[1,2].set_ylim(0, 100)
ax[1,3].set_ylim(0, 100)

ax[1,0].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])
ax[1,1].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])
ax[1,2].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])
ax[1,3].set_xticks([-np.pi, -np.pi/2, 0, np.pi/2, np.pi])

ax[1,0].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)
ax[1,1].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)
ax[1,2].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)
ax[1,3].set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"], fontsize=20)

ax[0,0].set_yticks([-10,-8,-6,-4,-2,0])
ax[0,1].set_yticks([-10,-8,-6,-4,-2,0])
ax[0,2].set_yticks([-10,-8,-6,-4,-2,0])
ax[0,3].set_yticks([-10,-8,-6,-4,-2,0])

ax[0,0].set_yticklabels([-10,-8,-6,-4,-2,0], fontsize=20)
ax[0,1].set_yticklabels(["","","","","",""], fontsize=20)
ax[0,2].set_yticklabels(["","","","","",""], fontsize=20)
ax[0,3].set_yticklabels(["","","","","",""], fontsize=20)

ax[1,0].set_yticks([0,20,40,60,80])
ax[1,1].set_yticks([0,20,40,60,80])
ax[1,2].set_yticks([0,20,40,60,80])
ax[1,3].set_yticks([0,20,40,60,80])

ax[1,0].set_yticklabels([0,20,40,60,80], fontsize=20)
ax[1,1].set_yticklabels(["","","","",""], fontsize=20)
ax[1,2].set_yticklabels(["","","","",""], fontsize=20)
ax[1,3].set_yticklabels(["","","","",""], fontsize=20)

fig.supxlabel(r"     Crystal momentum $(1/a)$", fontsize=25)
fig.supylabel(r"Energy $(\hbar^2 / 2 m a^2)$", fontsize=25)

ax[0,0].text(-np.pi+0.1, -0.3, r"(a) Bound state, $\frac{m\alpha a}{\hbar^2}=0.5$", fontsize=25)
ax[0,1].text(-np.pi+0.1, -0.3, r"(b) Bound state, $\frac{m\alpha a}{\hbar^2}=1.0$", fontsize=25)
ax[0,2].text(-np.pi+0.1, -0.3, r"(c) Bound state, $\frac{m\alpha a}{\hbar^2}=2.0$", fontsize=25)
ax[0,3].text(-np.pi+0.1, -0.3, r"(d) Bound state, $\frac{m\alpha a}{\hbar^2}=3.0$", fontsize=25)
ax[1,0].text(-np.pi+0.1, 93, r"(e) Scattering state, $\frac{m\alpha a}{\hbar^2}=0.5$", fontsize=25)
ax[1,1].text(-np.pi+0.1, 93, r"(f) Scattering state, $\frac{m\alpha a}{\hbar^2}=1.0$", fontsize=25)
ax[1,2].text(-np.pi+0.1, 93, r"(g) Scattering state, $\frac{m\alpha a}{\hbar^2}=2.0$", fontsize=25)
ax[1,3].text(-np.pi+0.1, 93, r"(h) Scattering state, $\frac{m\alpha a}{\hbar^2}=3.0$", fontsize=25)

plt.savefig("attractive_dirac_comb.pdf", bbox_inches="tight")