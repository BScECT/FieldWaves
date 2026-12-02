"""Figure for the Transmission line chapter: the TDR staircase of FWch7.

Run from this folder:  python plot_tline_tdr.py

Reproduces Evert's numerical example (Zs = 50 ohm, r_L = 1, eps = 6 eps0,
sigma = 2e-3 S/m, L = 0.3 m, d = 0.03 m, a = 1 mm, unit step) from the
transient series of the chapter,

    V(0,t) = Z0/(Z0+Zs) [ u(t) + (1+r_s) r_L sum_m (r_s r_L)^m
                          exp(-sqrt(mu/eps) sigma (m+1) L) u(t - 2(m+1)L/c) ].

The dashed curve is the exact frequency-domain response of the same line,
Z_in = Z0 coth(gamma L) with no high-frequency approximation, computed by
convolving the step derivative and integrating, so the two can be compared.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.constants import epsilon_0, mu_0, c

BLUE, RED, GREY = "#00A6D6", "#EC6842", "#5a6a72"

Zs, er, sigma, L, d, a = 50.0, 6.0, 2e-3, 0.3, 0.03, 1e-3
eps = er*epsilon_0
G = np.log(d/a)/np.pi                       # geometry factor of the wire pair
Z0 = np.sqrt(mu_0/eps)*G                    # high-frequency limit of eq:em-tline-z0-wires
c_line = c/np.sqrt(er)
rL, rs = 1.0, (Zs - Z0)/(Zs + Z0)
T = 2*L/c_line                              # one round trip
decay = np.exp(-np.sqrt(mu_0/eps)*sigma*L)  # one one-way trip of attenuation


def staircase(t, nmax=60):
    """The transient series of the chapter, for a unit step at t = 0."""
    v = np.where(t >= 0, 1.0, 0.0)
    for m in range(nmax):
        v += (1 + rs)*rL*(rs*rL)**m*decay**(m + 1)*np.where(t >= (m + 1)*T, 1.0, 0.0)
    return Z0/(Z0 + Zs)*v


def exact(nt=1 << 20, dt=1e-12, t0=2e-9):
    """Z_in = Z0 coth(gamma L) with no approximation, driven by a step."""
    f = np.fft.rfftfreq(nt, dt); w = 2*np.pi*f
    gam = np.sqrt(1j*w*mu_0*(sigma + 1j*w*eps) + 0j)
    gam = np.where(gam.real < 0, -gam, gam)
    Zp = np.sqrt(1j*w*mu_0/(sigma + 1j*w*eps) + 0j)*G
    with np.errstate(divide="ignore", invalid="ignore"):
        Zin = Zp/np.tanh(gam*L)
    Zin[0] = G/(sigma*L)                    # DC: the filled line is a resistor
    H = Zin/(Zin + Zs)
    t = np.arange(nt)*dt
    step = 0.5*(1 + np.tanh((t - t0)/4e-12))
    v = np.cumsum(np.fft.irfft(np.fft.rfft(np.gradient(step, dt))*H, nt))*dt
    return (t - t0)*1e9, v


def main():
    t = np.linspace(-1e-9, 40e-9, 40001)
    v = staircase(t)
    te, ve = exact()
    m = (te >= -1) & (te <= 40)

    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    ax.plot(te[m], ve[m], color=GREY, lw=1.2, ls=(0, (5, 3)), zorder=2,
            label=r"exact, $Z_{\rm in}=Z_0\coth(\gamma L)$")
    ax.plot(t*1e9, v, color=BLUE, lw=2.2, zorder=3, label="transient series")
    ax.axhline(staircase(np.array([1e-6]))[0], color=RED, lw=1.0, ls=":", zorder=1)
    ax.text(39.6, 0.9885, "0.986 V", color=RED, fontsize=9, ha="right", va="bottom")

    # the first level, and one round trip measured on the third tread
    ax.text(0.35, 0.7565, r"$\dfrac{Z_0}{Z_0+Z_s}=0.769$ V", color=GREY, fontsize=9.5, va="top")
    ax.annotate("", (2*T*1e9, 0.905), (3*T*1e9, 0.905),
                arrowprops=dict(arrowstyle="<|-|>", color=GREY, lw=1.1))
    ax.text(2.5*T*1e9, 0.898, r"$2L/c=4.90$ ns", color=GREY, fontsize=9.5,
            ha="center", va="top")

    # the first two risers, and the ratio between them
    for x, y0, y1 in [(T*1e9, 0.769, 1.093), (2*T*1e9, 1.093, 0.934)]:
        ax.annotate("", (x, y0), (x, y1),
                    arrowprops=dict(arrowstyle="<|-|>", color=RED, lw=1.1))
    ax.text(T*1e9 - 0.45, 0.931, r"$+0.324$", color=RED, fontsize=9.5,
            ha="right", va="center")
    ax.text(2*T*1e9 + 0.45, 1.0135, r"$-0.159$", color=RED, fontsize=9.5, va="center")
    ax.text(21.0, 1.108, r"riser ratio $\;r_sr_L\,e^{-\sqrt{\mu/\epsilon}\,\sigma L}=-0.491$",
            color=RED, fontsize=9.5, va="top")

    ax.set_xlabel("time after the step [ns]")
    ax.set_ylabel(r"$V(z=0,t)$  [V]")
    ax.set_xlim(-1, 40); ax.set_ylim(0.695, 1.145)
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(pad=0.3)
    fig.savefig("../figures/tline_tdr_response.svg")
    plt.close(fig)

    print(f"Z0 = {Z0:.2f} ohm,  r_s = {rs:.4f},  2L/c = {T*1e9:.3f} ns")
    print(f"per-trip decay = {decay:.5f},  riser ratio = {rs*rL*decay:.4f}")
    print("series levels :", np.round([staircase(np.array([(k + 0.5)*T]))[0] for k in range(6)], 4))
    print("exact levels  :", np.round([ve[np.argmin(np.abs(te - (k + 0.5)*T*1e9))] for k in range(6)], 4))
    print(f"series limit = {staircase(np.array([1e-6]))[0]:.4f} V, "
          f"exact DC = {(G/(sigma*L))/((G/(sigma*L)) + Zs):.4f} V")
    print("wrote ../figures/tline_tdr_response.svg")


if __name__ == "__main__":
    main()
