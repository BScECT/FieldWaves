"""Teaching animation for the Transmission line chapter: how a two-wire line works.

Run from this folder:  python make_tline_video.py
Writes ../labs/figures/transmission_line.mp4 (H.264, 1280x720, 25 fps).

Four scenes, in the order a student needs them.

  1. The cross-section. The electric field crosses the gap, the magnetic field
     loops around each rod, and both are strongest between the conductors. The
     shape of the pattern is the same at every z; only its amplitude changes,
     and that amplitude is V and I.
  2. The side view. A step launched at z = 0 travels to the right, V and I
     moving together with the fixed ratio Z_0.
  3. The far end. At an open end the current must vanish, so a backward wave is
     launched that cancels I and doubles V. At a short circuit the same
     argument cancels V and doubles I.
  4. The generator. Each returning echo adds one tread to the staircase
     V(z=0,t). The tread width carries epsilon, the riser ratio carries sigma.

The physics is the chapter's own numerical example (Z_s = 50 ohm, open far end,
eps = 6 eps_0, sigma = 2e-3 S/m, mu = mu_0, L = 0.3 m, d = 0.03 m, a = 1 mm),
so Z_0 = 166.5 ohm, 2L/c = 4.90 ns, first level 0.769 V, r_s = -0.538, riser
ratio -0.491 and a limit of 0.986 V. The travelling step is the bounce series
of eq:em-tline-transient written as V(z,t) and I(z,t), as in
labs/lab4tools.py travelling_step; the staircase at the input is the series of
scripts/plot_tline_tdr.py; the static cross-section comes from the same
``_e_shape`` used in labs/lab4tools.py. The only change here is a finite rise
time on the step, which keeps the fronts from aliasing on screen.

Needs imageio-ffmpeg for the H.264 writer:  pip install imageio-ffmpeg
"""
from __future__ import annotations

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from scipy.constants import c, epsilon_0, mu_0

import imageio_ffmpeg

matplotlib.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()

BLUE, ORANGE, GREY = "#00A6D6", "#EC6842", "#5a6a72"
CLAY, SAND = "#c9b79c", "#ead9b7"

FPS = 25
OUT = "../labs/figures/transmission_line.mp4"

plt.rcParams.update({
    "font.size": 15,
    "axes.labelsize": 15,
    "axes.titlesize": 16,
    "axes.labelcolor": "#20292e",
    "text.color": "#20292e",
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,
    "lines.linewidth": 2.8,
    "axes.linewidth": 1.4,
    "xtick.major.width": 1.4,
    "ytick.major.width": 1.4,
    "legend.fontsize": 14,
    "figure.facecolor": "white",
})

# ---------------------------------------------------------------------------
# The chapter's numerical example
# ---------------------------------------------------------------------------
Zs, er, sigma, L, d, a = 50.0, 6.0, 2e-3, 0.3, 0.03, 1e-3
eps = er*epsilon_0
eta = np.sqrt(mu_0/eps)                      # intrinsic impedance of the soil
G = np.log(d/a)/np.pi                        # geometry factor of the wire pair
Z0 = eta*G                                   # eq:em-tline-z0-wires, high frequency
c_line = c/np.sqrt(er)
alpha = 0.5*eta*sigma                        # eq:em-tline-gamma-approx [1/m]
T_rt = 2*L/c_line                            # one round trip
decay = np.exp(-eta*sigma*L)                 # one round trip of attenuation
rs = (Zs - Z0)/(Zs + Z0)
V0 = Z0/(Z0 + Zs)                            # the first level at the generator
V_limit = V0*(1 + (1 + rs)*decay/(1 - rs*decay))
TAU = 0.12e-9                                # rise time of the step [s]


def smooth(x):
    """A unit step with a finite rise time, so the fronts do not alias."""
    return 0.5*(1 + np.tanh(x/TAU))


def VI(z, t, r_L=1.0, nmax=40, forward_only=False):
    """V(z,t) and I(z,t) of the bouncing step, as in lab4tools.travelling_step."""
    z = np.asarray(z, dtype=float)
    V = np.zeros_like(z)
    I = np.zeros_like(z)
    for m in range(1 if forward_only else nmax):
        out = 2*m*L + z                               # distance travelled, going out
        back = (2*m + 2)*L - z                        # the same bounce, coming back
        Vp = V0*(rs*r_L)**m*np.exp(-alpha*out)*smooth(t - out/c_line)
        Vm = 0.0 if forward_only else \
            V0*r_L*(rs*r_L)**m*np.exp(-alpha*back)*smooth(t - back/c_line)
        V = V + Vp + Vm
        I = I + (Vp - Vm)/Z0
    return V, I


def staircase(t, nmax=60):
    """V(z=0,t) of eq:em-tline-transient for a unit step, r_L = +1."""
    v = smooth(t)
    for m in range(nmax):
        v = v + (1 + rs)*rs**m*decay**(m + 1)*smooth(t - (m + 1)*T_rt)
    return V0*v


def _e_shape(X, Y, dd, aa):
    """phi [-] and e = -grad(phi) [1/m] for two rods of radius aa, dd apart.

    The same function as ``_e_shape`` in labs/lab4tools.py.
    """
    b = np.sqrt((dd/2)**2 - aa**2)             # the line charges sit inside the rods
    K = np.arccosh(dd/(2*aa))                  # fixes phi to +-1/2 on the two rods
    rp2 = (X - b)**2 + Y**2                    # squared distance to the charge at +b
    rm2 = (X + b)**2 + Y**2                    # squared distance to the charge at -b
    phi = np.log(rm2/rp2)/(4*K)
    ex = -((X + b)/rm2 - (X - b)/rp2)/(2*K)
    ey = -(Y/rm2 - Y/rp2)/(2*K)
    return phi, ex, ey


# ---------------------------------------------------------------------------
# Shared drawing helpers
# ---------------------------------------------------------------------------
CMAP_E = LinearSegmentedColormap.from_list(
    "e", ["white", "#e2f4fa", "#b2e2f3", "#6ecae8", "#1f93bd"])
CMAP_H = LinearSegmentedColormap.from_list(
    "h", ["white", "#fdefe9", "#fbd5c4", "#f6ab8c", "#dd6a43"])

Y_ROD, H_ROD = 0.62, 0.17        # side view: centre and half-thickness of a rod
I_REF = 2*V0/Z0                  # current scale: twice the launched current
I_LEN = 0.0120                   # half-length of a full-size current arrow [m]
TOP = 0.80                       # top of the axes area, under the two title lines


def heading(fig, title, subtitle=""):
    """The title line, and a second line that the scene updates."""
    fig.text(0.5, 0.962, title, ha="center", va="center", fontsize=23, color="#20292e")
    return fig.text(0.5, 0.928, subtitle, ha="center", va="top", fontsize=16.5,
                    color=GREY, linespacing=1.4)


def side_view(ax, end_label, title=None, xlabel=True):
    """Two rods seen from the side, in soil, with the load end marked."""
    ax.set_facecolor(SAND)
    ax.set_xlim(-0.025, 0.345)
    ax.set_ylim(-1.3, 1.3)
    ax.set_yticks([])
    if xlabel:
        ax.set_xlabel("distance along the line  z  [m]")
    else:
        ax.set_xticklabels([])
    if title:
        ax.set_title(title, fontsize=14.5, pad=7)
    for sign in (+1, -1):
        ax.add_patch(Rectangle((0.0, sign*Y_ROD - H_ROD), L, 2*H_ROD,
                               facecolor="#8a9096", edgecolor="#3c4348", lw=1.6,
                               zorder=4))
    ax.plot([0, 0], [-Y_ROD, Y_ROD], color="#3c4348", lw=3.0, zorder=3)
    ax.text(-0.004, 0.0, "generator", rotation=90, ha="right", va="center",
            fontsize=13.5, color=GREY)
    ax.axvline(L, color=GREY, lw=2.0, ls=(0, (4, 3)), zorder=3)
    ax.text(L, 1.24, end_label, ha="right", va="top", fontsize=14.5, color=GREY,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=GREY, lw=1.2))
    ax.text(0.341, -1.25, "soil", ha="right", va="bottom", fontsize=13,
            color="#8a7a5c")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)


def field_arrows(ax, zq):
    """The vertical E arrows in the gap and the horizontal I arrows on the rods."""
    zeros = np.zeros_like(zq)
    kw = dict(angles="xy", scale_units="xy", scale=1.0, pivot="middle",
              headwidth=3.6, headlength=3.6, headaxislength=3.1)
    qE = ax.quiver(zq, zeros, zeros, zeros, color=BLUE, zorder=5, width=0.005, **kw)
    qIt = ax.quiver(zq, np.full_like(zq, Y_ROD), zeros, zeros, color=ORANGE,
                    zorder=6, width=0.0040, **kw)
    qIb = ax.quiver(zq, np.full_like(zq, -Y_ROD), zeros, zeros, color=ORANGE,
                    zorder=6, width=0.0040, **kw)
    return qE, qIt, qIb


def _hide_small(u, ref):
    """Drop arrows shorter than a few per cent, so no dots are left behind."""
    return np.where(np.abs(u) < 0.03*ref, np.nan, u)


def set_field_arrows(q, zq, t, r_L, forward_only=False):
    """Scale the arrow set with V(z,t) and I(z,t) at this instant."""
    qE, qIt, qIb = q
    Vq, Iq = VI(zq, t, r_L=r_L, forward_only=forward_only)
    e = _hide_small(0.40*Vq/(2*V0), 0.40)
    i = _hide_small(I_LEN*Iq/I_REF, I_LEN)
    qE.set_UVC(np.zeros_like(zq), e)
    qIt.set_UVC(i, np.zeros_like(zq))
    qIb.set_UVC(-i, np.zeros_like(zq))


def profile_axes(ax, ymin, ymax, xlabel=True):
    """The V(z) and Z_0 I(z) curves under the rods, both in volts."""
    ax.set_xlim(-0.025, 0.345)
    ax.set_ylim(ymin, ymax)
    if xlabel:
        ax.set_xlabel("distance along the line  z  [m]")
    ax.set_ylabel("[V]")
    ax.axhline(0.0, color="#c3cbd0", lw=1.2, zorder=1)
    ax.axvline(L, color=GREY, lw=2.0, ls=(0, (4, 3)), zorder=1)
    ax.text(L + 0.004, ymax, "$z=L$", ha="left", va="top", fontsize=13.5, color=GREY)
    ax.spines[["top", "right"]].set_visible(False)
    zz = np.linspace(0, L, 601)
    lI, = ax.plot(zz, 0*zz, color=ORANGE, lw=5.6, zorder=3,
                  label=r"$Z_0\,I(z,t)$")
    lV, = ax.plot(zz, 0*zz, color=BLUE, lw=3.0, zorder=4, label=r"$V(z,t)$")
    mV, = ax.plot([L], [0], "o", color=BLUE, ms=9, zorder=5)
    mI, = ax.plot([L], [0], "o", color=ORANGE, ms=9, zorder=5)
    ax.legend(loc="upper left", frameon=False, ncols=2, handlelength=1.5,
              borderaxespad=0.1)
    return zz, lV, lI, mV, mI


# ---------------------------------------------------------------------------
# Scene 1 -- the cross-section
# ---------------------------------------------------------------------------
def scene_cross_section(fig, seconds=14.0):
    nf = int(round(seconds*FPS))
    sub = heading(fig, "1.  Where the wave is",
                  "The fields live in the space between the conductors, "
                  "not in the metal.")

    gs = fig.add_gridspec(1, 2, left=0.055, right=0.975, top=TOP, bottom=0.37,
                          wspace=0.12)
    axE = fig.add_subplot(gs[0, 0])
    axH = fig.add_subplot(gs[0, 1])

    xg = np.linspace(-0.035, 0.035, 221)
    X, Y = np.meshgrid(xg, xg, indexing="ij")
    _, ex, ey = _e_shape(X, Y, d, a)
    metal = (np.hypot(X - d/2, Y) < a) | (np.hypot(X + d/2, Y) < a)
    emag = np.hypot(ex, ey)
    emag[metal] = np.nan
    e_gap = np.hypot(*_e_shape(np.array(0.0), np.array(0.0), d, a)[1:])
    logmag = np.log10(emag/e_gap)              # 0 at the centre of the gap

    k = 16                                     # one arrow every k grid points
    Xs, Ys = X[::k, ::k], Y[::k, ::k]
    exs, eys, mags = ex[::k, ::k], ey[::k, ::k], emag[::k, ::k]
    near = np.hypot(Xs - d/2, Ys) < 1.8*a
    near |= np.hypot(Xs + d/2, Ys) < 1.8*a
    shape = np.where(near, np.nan, (mags/np.nanmax(mags))**0.30)
    ux, uy = exs*shape/mags, eys*shape/mags     # direction of e, length compressed
    hx, hy = -uy, ux                            # h is e turned through 90 degrees

    quivers = []
    for ax, cmap, (vx, vy), col, name in (
            (axE, CMAP_E, (ux, uy), "#00536b", "electric field, across the gap"),
            (axH, CMAP_H, (hx, hy), "#8c3418", "magnetic field, around each rod")):
        ax.contourf(X, Y, logmag, levels=np.linspace(-2.0, 0.5, 25), cmap=cmap,
                    extend="both", zorder=1)
        for sign in (+1, -1):
            ax.add_patch(plt.Circle((sign*d/2, 0.0), a, facecolor="#8a9096",
                                    edgecolor="#3c4348", lw=1.6, zorder=4))
        q = ax.quiver(Xs, Ys, 0*vx, 0*vy, angles="xy", scale_units="xy", scale=1.0,
                      color=col, width=0.0045, pivot="middle", zorder=5,
                      headwidth=3.4, headlength=3.8, headaxislength=3.2)
        quivers.append((q, vx, vy))
        ax.set_xlim(-0.033, 0.033)
        ax.set_ylim(-0.026, 0.026)
        ax.set_aspect("equal")
        ax.set_xlabel("x [m]")
        ax.set_title(name, pad=8)
        ax.tick_params(labelsize=12)
    axE.set_ylabel("y [m]")
    axH.set_yticklabels([])

    bb = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85)
    sgn = [axE.text(sign*d/2, 0.0085, "", ha="center", va="bottom", fontsize=21,
                    color="#20292e", zorder=6, bbox=bb) for sign in (+1, -1)]
    axE.text(0.0, -0.0238, "colour: field strength, largest in the gap",
             ha="center", va="bottom", fontsize=12.5, color="#44525a")

    fig.text(0.055, 0.285,
             "The shape of this pattern is the same at every $z$.\n"
             "Only its amplitude changes along the line and in time.\n"
             "That amplitude is what we call $V$ and $I$.",
             ha="left", va="top", fontsize=17, linespacing=1.6)

    axV = fig.add_axes([0.715, 0.085, 0.255, 0.155])
    tt = np.linspace(0.0, 1.0, 400)
    period = 4.0                                  # seconds per cycle on screen
    axV.set_xlim(0, 1)
    axV.set_ylim(-1.4, 1.4)
    axV.set_xticks([])
    axV.set_yticks([-1, 0, 1])
    axV.set_yticklabels(["$-V$", "0", "$+V$"])
    axV.axhline(0.0, color="#c3cbd0", lw=1.2)
    axV.spines[["top", "right", "bottom"]].set_visible(False)
    axV.set_title("amplitude of the pattern", fontsize=14.5, pad=6)
    lineV, = axV.plot([], [], color=BLUE, lw=3.0)
    dotV, = axV.plot([], [], "o", color=BLUE, ms=10)

    def update(i):
        frac = i/(nf - 1)
        A = np.cos(2*np.pi*seconds*frac/period)
        for q, vx, vy in quivers:
            q.set_UVC(0.0075*A*vx, 0.0075*A*vy)
        sgn[0].set_text("$+$" if A >= 0 else "$-$")
        sgn[1].set_text("$-$" if A >= 0 else "$+$")
        m = tt <= frac
        lineV.set_data(tt[m], np.cos(2*np.pi*seconds*tt[m]/period))
        dotV.set_data([frac], [A])
        if frac > 0.5:
            sub.set_text("The pattern keeps its shape. Only the amplitude, "
                         "$V$ and $I$, changes.")

    return nf, update


# ---------------------------------------------------------------------------
# Scene 2 -- the step travelling
# ---------------------------------------------------------------------------
def scene_travel(fig, seconds=14.0):
    nf = int(round(seconds*FPS))
    sub = heading(fig, "2.  The wave travelling",
                  "A step launched at the generator runs along the line at "
                  r"$c/\sqrt{\epsilon_r}$.")

    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.25], left=0.085, right=0.975,
                          top=TOP, bottom=0.095, hspace=0.30)
    axL = fig.add_subplot(gs[0])
    axP = fig.add_subplot(gs[1])
    side_view(axL, "open end", xlabel=False)
    zq = np.linspace(0.014, L - 0.014, 14)
    q = field_arrows(axL, zq)
    zz, lV, lI, mV, mI = profile_axes(axP, -0.12, 1.15)
    mV.set_visible(False)
    mI.set_visible(False)

    clock = axL.text(0.004, 1.24, "", ha="left", va="top", fontsize=16, color=GREY)
    axL.text(0.168, -1.25, "blue: E across the gap.   orange: I along the rods.",
             ha="center", va="bottom", fontsize=13.5, color="#44525a")
    axP.text(0.342, 1.10, "$V$ and $I$ travel together.\n"
                          "Their ratio is fixed:\n"
                          r"$V/I = Z_0 = 166.5\ \Omega$",
             ha="right", va="top", fontsize=16.5, linespacing=1.5,
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=BLUE, lw=1.8))
    front = axP.axvline(0.0, color=GREY, lw=1.6, ls=":")

    t_end = 2.3e-9

    def update(i):
        t = t_end*i/(nf - 1)
        Vz, Iz = VI(zz, t, forward_only=True)
        lV.set_ydata(Vz)
        lI.set_ydata(Z0*Iz)
        set_field_arrows(q, zq, t, 1.0, forward_only=True)
        zf = min(c_line*t, L)
        front.set_xdata([zf, zf])
        clock.set_text(f"$t$ = {t*1e9:.2f} ns")
        if t > 1.0e-9:
            sub.set_text("The step moves 12 cm in one nanosecond. "
                         "Behind the front, $V$ and $I$ are constant.")

    return nf, update


# ---------------------------------------------------------------------------
# Scene 3 -- the far end
# ---------------------------------------------------------------------------
def scene_end(fig, r_L, seconds, end_label, lines):
    nf = int(round(seconds*FPS))
    sub = heading(fig, "3.  What the end does", lines[0])

    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.25], left=0.085, right=0.975,
                          top=TOP, bottom=0.095, hspace=0.30)
    axL = fig.add_subplot(gs[0])
    axP = fig.add_subplot(gs[1])
    side_view(axL, end_label, xlabel=False)
    zq = np.linspace(0.014, L - 0.014, 14)
    q = field_arrows(axL, zq)
    ymin, ymax = (-0.25, 2.05) if r_L < 0 else (-0.45, 1.80)
    zz, lV, lI, mV, mI = profile_axes(axP, ymin, ymax)

    clock = axL.text(0.004, 1.24, "", ha="left", va="top", fontsize=16, color=GREY)
    noteV = axP.text(L - 0.010, 0.0, "", ha="right", va="bottom", fontsize=15.5,
                     color=BLUE)
    noteI = axP.text(L - 0.010, 0.0, "", ha="right", va="top", fontsize=15.5,
                     color=ORANGE)

    t0, t1 = 1.8e-9, 6.6e-9

    def update(i):
        t = t0 + (t1 - t0)*i/(nf - 1)
        Vz, Iz = VI(zz, t, r_L=r_L)
        lV.set_ydata(Vz)
        lI.set_ydata(Z0*Iz)
        mV.set_data([L], [Vz[-1]])
        mI.set_data([L], [Z0*Iz[-1]])
        set_field_arrows(q, zq, t, r_L)
        clock.set_text(f"$t$ = {t*1e9:.2f} ns")
        if t > 2.9e-9:
            sub.set_text(lines[1])
            noteV.set_text(lines[2])
            noteV.set_position((L - 0.010, Vz[-1] + 0.06))
            noteI.set_text(lines[3])
            noteI.set_position((L - 0.010, Z0*Iz[-1] - 0.06))

    return nf, update


OPEN_LINES = [
    "The step reaches the open far end. No current can flow past it.",
    "The line launches a backward wave that cancels the current at the end.\n"
    "That same wave adds its voltage to the one already there, so $V$ doubles.",
    "$V$ doubled  ",
    "$I = 0$ at the end  ",
]

SHORT_LINES = [
    "The same line, now short circuited at the far end. No voltage can stand there.",
    "The backward wave now cancels the voltage at the end.\n"
    "Its current adds to the one already there, so $I$ doubles.",
    "$V = 0$ at the end  ",
    "$I$ doubled  ",
]


# ---------------------------------------------------------------------------
# Scene 4 -- the staircase at the generator
# ---------------------------------------------------------------------------
def scene_staircase(fig, seconds=18.0):
    nf = int(round(seconds*FPS))
    sub = heading(fig, "4.  Why this measures soil",
                  "Each echo that returns to the generator adds one tread "
                  "to the trace.")

    gs = fig.add_gridspec(2, 2, width_ratios=[1.1, 1.0], height_ratios=[1.0, 1.15],
                          left=0.065, right=0.975, top=TOP, bottom=0.095,
                          wspace=0.24, hspace=0.30)
    axL = fig.add_subplot(gs[0, 0])
    axP = fig.add_subplot(gs[1, 0])
    axS = fig.add_subplot(gs[:, 1])

    side_view(axL, "open end", xlabel=False)
    zq = np.linspace(0.012, L - 0.012, 16)
    q = field_arrows(axL, zq)
    zz, lV, lI, mV, mI = profile_axes(axP, -0.45, 1.70)
    mV.set_visible(False)
    mI.set_visible(False)
    clock = axL.text(0.004, 1.24, "", ha="left", va="top", fontsize=16, color=GREY)

    t_end = 26.0e-9
    ts = np.linspace(-0.6e-9, t_end, 4000)
    vs = staircase(ts)
    axS.set_xlim(-0.6, t_end*1e9)
    axS.set_ylim(0.70, 1.22)
    axS.set_xlabel("time after the step  [ns]")
    axS.set_ylabel(r"$V(z=0,t)$  [V]")
    axS.set_title("the trace the instrument records at the generator",
                  fontsize=14.5, pad=8)
    axS.spines[["top", "right"]].set_visible(False)
    axS.axhline(V_limit, color=CLAY, lw=2.2, ls=(0, (5, 3)), zorder=1)
    axS.text(t_end*1e9 - 0.2, 1.215, f"settles at {V_limit:.3f} V", ha="right",
             va="top", fontsize=14, color="#8a7a5c")
    lS, = axS.plot([], [], color=BLUE, lw=3.4, zorder=4)
    dS, = axS.plot([], [], "o", color=BLUE, ms=10, zorder=5)
    axS.text(0.6, V0 - 0.010, f"$Z_0/(Z_0+Z_s) = {V0:.3f}$ V", ha="left", va="top",
             fontsize=14.5, color=GREY)

    # the two measurements, revealed as the trace reaches them
    tread = [
        axS.annotate("", (T_rt*1e9, 1.170), (2*T_rt*1e9, 1.170),
                     arrowprops=dict(arrowstyle="<|-|>", color=GREY, lw=2.0)),
        axS.text(1.5*T_rt*1e9, 1.178, f"tread $2L/c = {T_rt*1e9:.2f}$ ns",
                 ha="center", va="bottom", fontsize=14.5, color=GREY),
        axS.text(1.5*T_rt*1e9, 1.162, r"set by $\epsilon$, so by water",
                 ha="center", va="top", fontsize=14.5, color=GREY),
    ]
    riser = [
        axS.annotate("", (T_rt*1e9, V0), (T_rt*1e9, V0 + 0.324),
                     arrowprops=dict(arrowstyle="<|-|>", color=ORANGE, lw=2.0)),
        axS.annotate("", (2*T_rt*1e9, 1.093), (2*T_rt*1e9, 1.093 - 0.159),
                     arrowprops=dict(arrowstyle="<|-|>", color=ORANGE, lw=2.0)),
        axS.text(T_rt*1e9 - 0.5, V0 + 0.17, "$+0.324$", ha="right", va="center",
                 fontsize=14.5, color=ORANGE),
        axS.text(2*T_rt*1e9 + 0.5, 1.093 - 0.08, "$-0.159$", ha="left", va="center",
                 fontsize=14.5, color=ORANGE),
        axS.text(t_end*1e9, 0.712, "riser ratio $-0.491$\nset by $\\sigma$, so by salt",
                 ha="right", va="bottom", fontsize=14.5, color=ORANGE,
                 linespacing=1.4),
    ]
    for art in tread + riser:
        art.set_visible(False)

    def update(i):
        t = -0.6e-9 + (t_end + 0.6e-9)*i/(nf - 1)
        Vz, Iz = VI(zz, t)
        lV.set_ydata(Vz)
        lI.set_ydata(Z0*Iz)
        set_field_arrows(q, zq, t, 1.0)
        clock.set_text(f"$t$ = {t*1e9:.1f} ns")
        m = ts <= t
        lS.set_data(ts[m]*1e9, vs[m])
        dS.set_data([t*1e9], [staircase(np.array([t]))[0]])
        if t > 2.3*T_rt:
            for art in tread:
                art.set_visible(True)
        if t > 3.3*T_rt:
            for art in riser:
                art.set_visible(True)
            sub.set_text("Tread width gives the permittivity. "
                         "Riser ratio gives the conductivity.")

    return nf, update


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------
def scene_list():
    """The scenes, as (name, builder) pairs. Each builder returns (nframes, update)."""
    return [
        ("cross-section", lambda fig: scene_cross_section(fig, 14.0)),
        ("travelling step", lambda fig: scene_travel(fig, 14.0)),
        ("open end", lambda fig: scene_end(fig, +1.0, 11.0, "open end", OPEN_LINES)),
        ("short circuit", lambda fig: scene_end(fig, -1.0, 7.0, "short circuit",
                                                SHORT_LINES)),
        ("staircase", lambda fig: scene_staircase(fig, 18.0)),
    ]


def report():
    """Print the numbers that have to agree with the chapter."""
    print(f"Z0        = {Z0:.1f} ohm      (chapter 166.5)")
    print(f"r_s       = {rs:.3f}         (chapter -0.538)")
    print(f"2L/c      = {T_rt*1e9:.2f} ns       (chapter 4.90)")
    print(f"V0        = {V0:.3f} V        (chapter 0.769)")
    print(f"riser rat = {rs*decay:.3f}         (chapter -0.491)")
    print(f"limit     = {V_limit:.3f} V        (chapter 0.986)")
    lv = [staircase(np.array([(k + 0.5)*T_rt]))[0] for k in range(4)]
    print("levels    =", np.round(lv, 3), " (chapter 0.769, 1.093, 0.934)")
    assert abs(Z0 - 166.5) < 0.1 and abs(rs + 0.538) < 0.001
    assert abs(T_rt*1e9 - 4.90) < 0.01 and abs(V0 - 0.769) < 0.001
    assert abs(rs*decay + 0.491) < 0.001 and abs(V_limit - 0.986) < 0.001


def main():
    report()
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    writer = FFMpegWriter(fps=FPS, codec="libx264", metadata=dict(
        title="How a two-wire transmission line works", artist="ECTB2140"),
        extra_args=["-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow",
                    "-movflags", "+faststart"])
    total = 0
    with writer.saving(fig, OUT, dpi=100):
        for name, build in scene_list():
            fig.clf()
            nf, update = build(fig)
            for i in range(nf):
                update(i)
                writer.grab_frame()
            total += nf
            print(f"  {name}: {nf} frames, {nf/FPS:.1f} s")
    plt.close(fig)
    print(f"wrote {OUT}: {total} frames, {total/FPS:.1f} s at {FPS} fps")


if __name__ == "__main__":
    main()
