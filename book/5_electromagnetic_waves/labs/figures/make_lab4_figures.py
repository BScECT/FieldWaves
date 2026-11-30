"""Setup sketches for Lab 4. Run from this folder:  python make_lab4_figures.py

Every panel draws depth downward, the convention the book uses at an interface.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Arc

CLAY, SAND = "#c9b79c", "#ead9b7"
BLUE, RED, GREY = "#00A6D6", "#EC6842", "#5a6a72"


def _down(ax, xlim, zlim):
    """Depth increases downward; no axes, equal aspect."""
    ax.set_xlim(*xlim); ax.set_ylim(zlim[1], zlim[0])
    ax.set_aspect("equal"); ax.axis("off")


def ray(ax, p0, p1, color=BLUE, lw=2.0, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=13,
                                 color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0))


def critical():
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.add_patch(plt.Rectangle((-5, -2.6), 10, 2.6, fc=CLAY, ec="none"))   # z < 0
    ax.add_patch(plt.Rectangle((-5, 0.0), 10, 2.4, fc=SAND, ec="none"))    # z > 0
    ax.plot([-5, 5], [0, 0], color="k", lw=1.4)

    th = np.radians(50)
    d = np.array([np.sin(th), np.cos(th)])                 # downward, to the right
    ray(ax, -2.7 * d, -0.05 * d)                           # incident, in the clay
    ray(ax, np.array([0.05, -0.05]) * np.array([1, 1]),
        2.7 * np.array([np.sin(th), -np.cos(th)]))         # reflected, back up
    ax.text(1.75, -2.05, "reflected", color=BLUE, fontsize=10)
    ax.text(-3.4, -1.55, "incident", color=BLUE, fontsize=10)
    ax.plot([0, 0], [-2.6, 2.4], color=GREY, lw=0.9, ls=(0, (4, 3)))
    ax.add_patch(Arc((0, 0), 2.0, 2.0, theta1=180, theta2=180 + 40, color=GREY, lw=1.0))
    ax.text(-1.05, -0.62, r"$\theta_i$", fontsize=12, color=GREY)

    zz = np.linspace(0, 2.2, 240)                          # the evanescent tail
    ax.plot([1.3, 1.3], [0, 2.2], color=GREY, lw=0.8, alpha=0.5)
    ax.plot(1.3 + 1.6 * np.exp(-1.9 * zz), zz, color=RED, lw=2.0)
    ax.fill_betweenx(zz, 1.3, 1.3 + 1.6 * np.exp(-1.9 * zz), color=RED, alpha=0.12)
    ax.text(2.35, 0.75, r"$|E|\propto e^{-\kappa z}$", color=RED, fontsize=12)
    ray(ax, (-3.2, 0.42), (-1.4, 0.42), color=RED, lw=1.6)
    ax.text(-3.2, 0.86, "power runs along the\nboundary, not across it",
            color=RED, fontsize=9.5)

    ax.text(-4.8, -2.3, r"medium 1: wet clay, $\epsilon_r=9$", fontsize=11)
    ax.text(-4.8, 2.15, r"medium 2: dry sand, $\epsilon_r=3$", fontsize=11)
    ax.annotate("", (-4.4, 1.5), (-4.4, 0.4), arrowprops=dict(arrowstyle="-|>", color=GREY))
    ax.text(-4.3, 1.1, r"$+z$", fontsize=11, color=GREY)
    _down(ax, (-5, 5), (-2.6, 2.4))
    fig.tight_layout(pad=0.2); fig.savefig("lab4_critical.svg"); plt.close(fig)


def layer():
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    ax.add_patch(plt.Rectangle((-5, -2.0), 10, 2.0, fc=CLAY, ec="none"))
    ax.add_patch(plt.Rectangle((-5, 0.0), 10, 1.1, fc=SAND, ec="none"))
    ax.add_patch(plt.Rectangle((-5, 1.1), 10, 1.9, fc=CLAY, ec="none"))
    for z in (0.0, 1.1):
        ax.plot([-5, 5], [z, z], color="k", lw=1.3)

    ray(ax, (-3.4, -1.8), (-1.6, -0.05))
    ray(ax, (-1.5, -0.05), (0.3, -1.8))
    ax.text(-0.1, -1.45, "top", color=BLUE, fontsize=10)
    ray(ax, (-1.5, 0.05), (-0.75, 1.05), color=RED)
    ray(ax, (-0.72, 1.05), (0.05, 0.05), color=RED)
    ray(ax, (0.08, -0.05), (1.9, -1.8), color=RED)
    ax.text(1.5, -1.45, "bottom", color=RED, fontsize=10)
    ray(ax, (0.1, 0.05), (0.85, 1.05), color=GREY, lw=1.3, ls=(0, (3, 2)))
    ray(ax, (0.88, 1.05), (1.65, 0.05), color=GREY, lw=1.3, ls=(0, (3, 2)))
    ray(ax, (1.68, -0.05), (3.5, -1.8), color=GREY, lw=1.3, ls=(0, (3, 2)))
    ax.text(2.95, -1.45, "multiple", color=GREY, fontsize=10)

    ax.annotate("", (-4.55, 0.0), (-4.55, 1.1), arrowprops=dict(arrowstyle="<|-|>", color="k"))
    ax.text(-4.45, 0.72, r"$d$", fontsize=12)
    ax.text(-4.8, -1.7, r"1: wet clay, $\epsilon_r=25$", fontsize=10)
    ax.text(-3.9, 0.72, r"2: dry sand, $\epsilon_r=4$", fontsize=10)
    ax.text(-4.8, 2.6, r"3: wet clay, $\epsilon_r=25$", fontsize=10)
    _down(ax, (-5, 5), (-2.0, 3.0))
    fig.tight_layout(pad=0.2); fig.savefig("lab4_layer.svg"); plt.close(fig)


def probe():
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    ax.add_patch(plt.Rectangle((-1.0, 0.0), 7.2, 2.6, fc=CLAY, ec="none"))
    ax.plot([-1.0, 6.2], [0, 0], color="k", lw=1.3)
    ax.text(5.9, 2.35, "soil", fontsize=11, ha="right")

    ax.plot([-4.6, 0.0], [-0.9, -0.9], color="k", lw=3.2)
    ax.plot([-4.6, 0.0], [-0.45, -0.45], color="k", lw=3.2)
    ax.text(-3.5, -1.15, r"50 $\Omega$ cable", fontsize=10)
    ax.add_patch(plt.Rectangle((-5.4, -1.1), 0.8, 0.8, fc="white", ec="k", lw=1.2))
    ax.text(-5.0, -0.7, "step", fontsize=9, ha="center", va="center")
    ax.text(0.15, -1.15, "junction", fontsize=10)

    for z in (0.55, 1.75):
        ax.plot([0.2, 4.4], [z, z], color="#7a7f83", lw=5, solid_capstyle="round")
    ax.plot([0.0, 0.2], [-0.9, 0.55], color="k", lw=1.4)
    ax.plot([0.0, 0.2], [-0.45, 1.75], color="k", lw=1.4)
    ax.annotate("", (0.2, 2.3), (4.4, 2.3), arrowprops=dict(arrowstyle="<|-|>", color="k"))
    ax.text(2.2, 2.25, r"$L$", fontsize=12, ha="center")
    ax.text(4.6, 1.15, "open\nend", fontsize=10, va="center")
    ax.text(2.3, 1.2, r"$Z_p=Z_{0,\mathrm{air}}/\sqrt{\epsilon_r}$", fontsize=11, ha="center")
    _down(ax, (-5.6, 6.2), (-1.4, 2.6))
    fig.tight_layout(pad=0.2); fig.savefig("lab4_probe.svg"); plt.close(fig)


if __name__ == "__main__":
    critical(); layer(); probe()
    print("wrote lab4_critical.svg, lab4_layer.svg, lab4_probe.svg")
