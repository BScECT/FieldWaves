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

    # a graph, not a ray: amplitude runs to the right, depth runs down
    zz = np.linspace(0, 2.2, 240)
    ax.plot([1.3, 1.3], [0, 2.3], color=GREY, lw=1.1)       # the zero of that graph
    ax.plot(1.3 + 1.6 * np.exp(-1.9 * zz), zz, color=RED, lw=2.0)
    ax.fill_betweenx(zz, 1.3, 1.3 + 1.6 * np.exp(-1.9 * zz), color=RED, alpha=0.12)
    ax.annotate("", (2.52, 0.14), (1.3, 0.14),
                arrowprops=dict(arrowstyle="<|-|>", color=RED, lw=1.1, shrinkA=0, shrinkB=0))
    ax.text(2.62, 0.21, "amplitude", color=RED, fontsize=9.5)
    ax.text(1.30, 2.52, "0", color=GREY, fontsize=9.5, ha="center")
    ax.text(1.14, 1.15, "depth $z$", color=GREY, fontsize=9.5,
            rotation=-90, ha="center", va="center")
    ax.text(1.72, 1.62, r"$|E|\propto e^{-\kappa z}$", color=RED, fontsize=12)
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
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    ax.add_patch(plt.Rectangle((-4.2, 0.0), 10.8, 3.1, fc=CLAY, ec="none"))
    ax.plot([-4.2, 6.6], [0, 0], color="k", lw=1.3)
    ax.text(6.5, 2.92, r"soil: $\epsilon$, $\sigma$, $\mu_0$", fontsize=11, ha="right")

    # generator and feed, above the ground
    ax.add_patch(plt.Rectangle((-4.1, -1.30), 1.0, 0.85, fc="white", ec="k", lw=1.2))
    ax.text(-3.6, -0.875, "step", fontsize=9.5, ha="center", va="center")
    ax.text(-3.6, -1.42, r"$Z_s$", fontsize=12, ha="center", va="bottom")
    ax.plot([-3.1, 0.0], [-1.05, -1.05], color="k", lw=3.0)
    ax.plot([-3.1, 0.0], [-0.65, -0.65], color="k", lw=3.0)
    ax.text(-2.9, -1.42, r"measure $V(z=0,t)$ here", fontsize=10, va="bottom")

    # the rods
    ax.plot([0.0, 0.2], [-1.05, 0.90], color="k", lw=1.4)
    ax.plot([0.0, 0.2], [-0.65, 2.10], color="k", lw=1.4)
    for z in (0.90, 2.10):
        ax.plot([0.2, 4.4], [z, z], color="#7a7f83", lw=5.5, solid_capstyle="round")
    ax.annotate("", (0.2, 0.52), (4.4, 0.52), arrowprops=dict(arrowstyle="<|-|>", color="k"))
    ax.text(2.3, 0.46, r"$L$", fontsize=12.5, ha="center", va="bottom")
    ax.annotate("", (0.95, 0.90), (0.95, 2.10), arrowprops=dict(arrowstyle="<|-|>", color=GREY))
    ax.text(0.80, 1.50, r"$d$", fontsize=12, color=GREY, va="center", ha="right")
    ax.annotate("", (3.3, 2.17), (3.3, 2.56), arrowprops=dict(arrowstyle="-|>", color=GREY))
    ax.text(3.42, 2.60, r"radius $a$", fontsize=10, color=GREY, va="center")
    ax.text(2.75, 1.50, r"$Z_0=\sqrt{\dfrac{j\omega\mu}{\sigma+j\omega\epsilon}}\;\dfrac{\ln(d/a)}{\pi}$",
            fontsize=11.5, ha="center", va="center")

    # the two ends that reflect
    ax.plot([0.2, 0.2], [0.55, 2.45], color=BLUE, lw=1.2, ls=(0, (4, 3)))
    ax.text(0.33, 2.62, r"$r_s$ at $z=0$", fontsize=11, color=BLUE, va="center")
    ax.plot([4.4, 4.4], [0.55, 2.45], color=RED, lw=1.2, ls=(0, (4, 3)))
    ax.text(4.58, 1.50, "open end" + "\n" + r"$r_L=+1$", fontsize=11, color=RED, va="center")
    _down(ax, (-4.2, 6.6), (-1.75, 3.1))
    fig.tight_layout(pad=0.2); fig.savefig("lab4_probe.svg"); plt.close(fig)


if __name__ == "__main__":
    critical(); layer(); probe()
    print("wrote lab4_critical.svg, lab4_layer.svg, lab4_probe.svg")
