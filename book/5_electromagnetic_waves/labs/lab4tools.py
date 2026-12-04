"""Given machinery for Lab 4: grids, sweeps, figure arguments and self-checks.

You are **not** expected to read or edit this file during the lab session. The
physics stays on the lab page, in the cells you fill in and in the short given
cells beside them. What lives here is the plumbing those cells would otherwise
carry: building grids, looping a sweep, passing a dozen arguments to a figure,
and formatting a table.

Every function here is driven by *your* functions. ``reflection_sweep`` takes
the ``fresnel`` you wrote, ``soil_table`` takes your two inversions, and so on,
so the pictures are still made by your code.

Requires: numpy, scipy, fwtools.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
from scipy.constants import c, mu_0, epsilon_0

import fwtools as fw

__all__ = [
    "reflection_sweep", "field_snapshot", "power_and_depth",
    "layer_sweeps", "lens_tuning",
    "cross_section", "line_report", "travelling_step", "soil_table",
    "exact_vs_series", "read_treads", "topp",
]


# ---------------------------------------------------------------------------
# Part 1 -- a single boundary
# ---------------------------------------------------------------------------

def reflection_sweep(fresnel, theta_c, n1, n2, k0):
    """Sweep your ``fresnel`` over every angle, draw |r| and its phase, check both.

    Returns a namespace with ``th, rH, rV, kx, kz2, thc, beyond`` for the cells
    that follow.
    """
    th = np.radians(np.linspace(0.0, 89.5, 400))
    rH, rV, kx, kz2 = fresnel(th)
    thc = theta_c(n1, n2)
    beyond = th > thc + np.radians(0.5)

    fw.show_records(np.degrees(th), {"|r| H polarization": np.abs(rH),
                                     "|r| V polarization": np.abs(rV)},
                    t_label="incidence angle [deg]", y_label="|r|", log_t=False,
                    title="Reflection from the slow side. "
                          f"Your critical angle: {np.degrees(thc):.2f} deg")
    fw.show_records(np.degrees(th), {"phase of r, H [deg]": np.degrees(np.angle(rH)),
                                     "phase of r, V [deg]": np.degrees(np.angle(rV))},
                    t_label="incidence angle [deg]", y_label="phase [deg]", log_t=False,
                    title="Past the critical angle the reflection keeps its size "
                          "and turns its phase")

    # the namespace is built first: a failed check below must not leave the
    # following cells with no `sweep` to work from
    out = SimpleNamespace(fresnel=fresnel, th=th, rH=rH, rV=rV, kx=kx, kz2=kz2,
                          thc=thc, beyond=beyond)
    if np.isnan(thc):
        print("  [--] no critical angle here: medium 2 is the faster one, so every "
              "angle transmits and nothing below is evanescent")
        return out
    try:
        fw.check_abs("k_z2 vanishes at your critical angle",
                     np.abs(fresnel(thc)[3])/k0, 1e-6)
        fw.check_abs("|r| = 1 beyond it, both polarizations",
                     np.concatenate([np.abs(rH[beyond]), np.abs(rV[beyond])]) - 1.0, 1e-9,
                     hint="if |r| < 1 past the critical angle, power is leaving through "
                          "a wave that cannot propagate")
    except AssertionError as err:
        print(f"  [FAIL] {err}")
    return out


def field_snapshot(sweep, kz, n1, lam0):
    """Re(E_y) either side of the boundary, with the incidence angle on a slider."""
    x = np.linspace(-1.5, 3.0, 120)*lam0                 # [m]
    z = np.linspace(-1.2, 0.9, 80)*lam0                  # [m], positive downward
    X, Z = np.meshgrid(x, z, indexing="ij")
    angles = np.concatenate([np.linspace(5.0, 30.0, 5),  # [deg], packed around
                             np.linspace(33.0, 40.0, 6), # the critical angle, which
                             np.linspace(48.0, 85.0, 5)])# is where the picture changes

    maps = []
    for a in angles:
        r_a, _, kx_a, kz2_a = sweep.fresnel(np.radians(a))
        kz1_a = kz(n1, kx_a)
        E1 = (np.exp(-1j*(kx_a*X + kz1_a*Z))             # incident, going down
              + r_a*np.exp(-1j*(kx_a*X - kz1_a*Z)))      # reflected, going up
        E2 = (1 + r_a)*np.exp(-1j*(kx_a*X + kz2_a*np.maximum(Z, 0.0)))
        maps.append(np.real(np.where(Z < 0, E1, E2)))

    fw.show_map(x, z, np.array(maps), angles, value_name="incidence angle", unit=" deg",
                value_fmt="{:.0f}", x_label="x [m]", y_label="z [m], downward",
                c_label="Re E_y", y_down=True, signed=True, equal_aspect=True, height=460,
                title="The field either side of the boundary. The sand is below z = 0")


def power_and_depth(sweep, Sz_mean, decay_depth, kz, n1, omega, f0, lam0):
    """Where the power goes, how far the evanescent field reaches, and two checks."""
    S_in = Sz_mean(1.0, kz(n1, sweep.kx), omega)         # the incident flux [W/m^2]
    R = np.abs(sweep.rH)**2
    T = Sz_mean(1 + sweep.rH, sweep.kz2, omega)/S_in
    fw.show_records(np.degrees(sweep.th),
                    {"reflected power R": R, "transmitted power T": T, "R + T": R + T},
                    t_label="incidence angle [deg]", y_label="fraction of incident power",
                    log_t=False, title="Where the power goes")

    if np.isnan(sweep.thc):              # fast side: nothing is evanescent anywhere
        print("  [--] every angle transmits, so there is no decay depth to plot")
        fw.check_close("R + T = 1 at every angle", R + T, 1.0, rtol=1e-6)
        return

    below = sweep.th < sweep.thc - np.radians(0.5)
    fw.show_records(np.degrees(sweep.th[sweep.beyond]),
                    {"decay depth [m]": decay_depth(sweep.kz2[sweep.beyond])},
                    t_label="incidence angle [deg]", y_label="1/e depth in the sand [m]",
                    log_t=False,
                    title=f"How far the field reaches into the sand at {f0/1e6:.0f} MHz")

    fw.values({"at the critical angle, |1 + r|": abs(1 + sweep.fresnel(sweep.thc)[0])})
    rows = []
    for a in (40.0, 45.0, 60.0):
        depth = decay_depth(sweep.fresnel(np.radians(a))[3])
        rows.append([a, depth, depth/lam0])
    fw.table(["angle [deg]", "1/e depth [m]", "in wavelengths"], rows)

    fw.check_close("below the critical angle, R + T = 1", R[below] + T[below], 1.0, rtol=1e-6)
    fw.check_abs("beyond it, no time-averaged power crosses the boundary",
                 T[sweep.beyond], 1e-12,
                 hint="T must be exactly zero, not merely small: Re(kz2) is zero there")


# ---------------------------------------------------------------------------
# Part 2 -- one layer
# ---------------------------------------------------------------------------

def layer_sweeps(R_layer, r_pair, er_a, er_b, er_c, f_gpr, lam_b):
    """Your R_layer swept in thickness and in frequency, with two checks."""
    d_grid = np.linspace(0.0, 1.0, 400)*lam_b                        # [m]
    third = [100.0, 25.0, 9.0, 1.5]                                  # epsilon_r of medium 3
    curves = []
    for e3 in third:
        curves.append(np.abs(R_layer(er_a, er_b, e3, d_grid, f_gpr)))
    fw.show_profiles(d_grid/lam_b, np.array(curves), third,
                     value_name="epsilon_r of medium 3", value_fmt="{:.4g}",
                     xlabel="layer thickness d / wavelength in the layer", ylabel="|R|",
                     title="One layer, swept in thickness", ylim=(0.0, 1.0))

    f_sweep = np.linspace(10e6, 600e6, 500)                          # [Hz]
    records = {}
    for dd in (0.10, 0.375, 0.90):
        records[f"d = {dd:.2f} m"] = np.abs(R_layer(er_a, er_b, er_c, dd, f_sweep))
    fw.show_records(f_sweep/1e6, records, t_label="frequency [MHz]", y_label="|R|",
                    log_t=False,
                    title="The same three crusts, seen by a radar that can change frequency")

    d_quarter = lam_b/4
    fw.values({"wavelength in the crust [m]": lam_b,
               "a quarter of it [m]":         d_quarter,
               "|R| with no crust":           abs(R_layer(er_a, er_b, er_c, 0.0, f_gpr)),
               "|R| at a quarter wave":       abs(R_layer(er_a, er_b, er_c, d_quarter, f_gpr)),
               "|R| at a half wave":          abs(R_layer(er_a, er_b, er_c, lam_b/2, f_gpr))})

    fw.check_scalar("no crust at all, against a single air-to-clay step",
                    abs(R_layer(er_a, er_b, er_c, 0.0, f_gpr)),
                    abs(r_pair(er_a, er_c)), rtol=1e-9)
    fw.check_scalar("a quarter-wave crust, against the quarter-wave transformer",
                    abs(R_layer(er_a, er_b, er_c, d_quarter, f_gpr)),
                    abs((np.sqrt(er_a*er_c) - er_b)/(np.sqrt(er_a*er_c) + er_b)), rtol=1e-6,
                    hint="a quarter wave turns the layer into an impedance eta_2**2/eta_3")


def lens_tuning(trace, ricker, R_layer, t_ax, nt, dt, f_gpr, e1, e2, e3, lam_lens):
    """Your bounce series swept in lens thickness, plus the tuning curve."""
    d_frames = np.linspace(0.01, 1.5, 40)                # [m]
    frames = []
    for d in d_frames:
        frames.append(trace(d))
    fw.show_profiles(t_ax*1e9, np.array(frames), d_frames,
                     value_name="lens thickness d", value_fmt="{:.3f}", unit=" m",
                     xlabel="time [ns]", ylabel="reflected amplitude",
                     title="Press play: the bottom echo walks away from the top one")

    d_fine = np.linspace(0.005, 1.5, 200)                # [m]
    swing = np.zeros_like(d_fine)
    for k, d in enumerate(d_fine):
        g = trace(d)
        swing[k] = g.max() - g.min()
    d_tuning = d_fine[swing.argmax()]
    fw.show_records(d_fine, {"peak-to-trough of the trace": swing},
                    t_label="lens thickness d [m]", y_label="amplitude", log_t=False,
                    peaks={"peak-to-trough of the trace": (d_tuning, swing.max())},
                    title="Tuning: the thickest echo comes from a lens only "
                          f"{d_tuning:.3f} m thick")

    fw.values({"wavelength in the lens [m]": lam_lens,
               "a quarter of it [m]":        lam_lens/4,
               "tuning thickness [m]":       d_tuning,
               "   the same, in wavelengths": d_tuning/lam_lens,
               "amplitude, thin lens":       swing[0],
               "amplitude, at tuning":       swing.max(),
               "amplitude, thick lens":      swing[-1]})

    t_pt = 3.898e-9                                      # the wavelet's peak-to-trough time [s]
    fw.check_scalar("the tuning thickness, against the wavelet's own peak-to-trough time",
                    d_tuning, t_pt*c/np.sqrt(e2)/2, rtol=0.03,
                    hint="the two echoes add when one round trip equals "
                         "the peak-to-trough time")
    G, W = np.fft.rfft(trace(0.30)), np.fft.rfft(ricker(t_ax, f_gpr))
    f = np.fft.rfftfreq(nt, dt)
    band = (f > 30e6) & (f < 250e6)
    fw.check_close("the trace you built against R_layer, frequency by frequency",
                   np.abs(G[band]/W[band]), np.abs(R_layer(e1, e2, e3, 0.30, f[band])),
                   rtol=1e-4,
                   hint="the bounce series in time and eq:lab4-Rlayer in frequency "
                        "are the same statement")


# ---------------------------------------------------------------------------
# Part 3 -- the two-conductor probe
# ---------------------------------------------------------------------------

def _e_shape(X, Y, dd, aa):
    """phi [-] and e = -grad(phi) [1/m] for two rods of radius aa, dd apart."""
    b = np.sqrt((dd/2)**2 - aa**2)             # the line charges sit inside the rods
    K = np.arccosh(dd/(2*aa))                  # fixes phi to +-1/2 on the two rods
    rp2 = (X - b)**2 + Y**2                    # squared distance to the charge at +b
    rm2 = (X + b)**2 + Y**2                    # squared distance to the charge at -b
    phi = np.log(rm2/rp2)/(4*K)
    ex = -((X + b)/rm2 - (X - b)/rp2)/(2*K)
    ey = -(Y/rm2 - Y/rp2)/(2*K)
    return phi, ex, ey


def _normalisation(dd, aa, nth=720):
    """int |e|^2 dS over the cross-section, as the flux leaving one rod.

    |e| is largest right at the rod surfaces, which a square grid cuts badly, so
    the area integral is taken in the form the divergence theorem gives it: the
    charge per unit length on one rod, which is C'/eps.
    """
    th = (np.arange(nth) + 0.5)*2*np.pi/nth
    _, ex, ey = _e_shape(dd/2 + aa*np.cos(th), aa*np.sin(th), dd, aa)
    return np.sum(ex*np.cos(th) + ey*np.sin(th))*aa*2*np.pi/nth


def cross_section(d_wire, a_wire, er_soil, G_geom):
    """The static cross-section of the rod pair, and Z_0 read off the field."""
    xg = np.linspace(-0.035, 0.035, 221)
    Xg, Yg = np.meshgrid(xg, xg, indexing="ij")
    seps = np.array([0.012, 0.020, 0.030, 0.060])         # rod separations d [m]

    phis, exs, eys, emags = [], [], [], []
    for dd in seps:
        phi, ex, ey = _e_shape(Xg, Yg, dd, a_wire)
        metal = (np.hypot(Xg - dd/2, Yg) < a_wire) | (np.hypot(Xg + dd/2, Yg) < a_wire)
        phis.append(np.where(metal, np.sign(Xg)*0.5, phi))   # each rod is an equipotential
        exs.append(np.where(metal, np.nan, ex))              # no arrows inside the metal
        eys.append(np.where(metal, np.nan, ey))
        emags.append(np.where(metal, 0.0, np.hypot(ex, ey))) # no field inside the metal

    fw.show_map(xg, xg, np.array(emags), seps*1e3, value_name="separation d", unit=" mm",
                value_fmt="{:.0f}", arrows=(np.array(exs), np.array(eys)), arrow_every=14,
                log_c=True, log_floor=3e-3, x_label="x [m]", y_label="y [m]",
                c_label="log10 |e|, scaled to its largest value",
                title="Where the probe is sensitive. Arrows along e, "
                      "the rods are the two dark discs")

    eta_soil = np.sqrt(mu_0/(er_soil*epsilon_0))
    rows = []
    for dd in seps:
        N = _normalisation(dd, a_wire)
        rows.append([dd*1e3, N, eta_soil/N, eta_soil*np.log(dd/a_wire)/np.pi])
    fw.table(["d [mm]", "int |e|^2 dS", "Z_0 from field", "Z_0 from ln(d/a)/pi"], rows)

    hx, hy = -eys[2], exs[2]            # h is e turned through 90 degrees
    fw.show_map(xg, xg, np.array([phis[2], phis[2]]),
                ["electric, across the gap", "magnetic, around the rods"],
                value_name="field", value_fmt=lambda s: s, arrow_every=14,
                arrows=(np.array([exs[2], hx]), np.array([eys[2], hy])),
                zmin=-0.12, zmax=0.12, x_label="x [m]", y_label="y [m]",
                c_label="potential phi [-], colour clipped at +-0.12",
                title="d = 30 mm. Each rod is an equipotential, "
                      "and h is e turned by 90 degrees")

    fw.check_scalar("Z_0 computed from the field, against sqrt(mu/eps) ln(d/a)/pi",
                    eta_soil/_normalisation(d_wire, a_wire), eta_soil*G_geom,
                    rtol=0.01, unit=" ohm")


def line_report(gamma, Z0, source_reflection, er_soil, sigma_soil, G_geom, L_probe):
    """Your three line parameters: swept over soils, drawn over frequency, checked."""
    rows = []
    for er in (4.0, 9.0, 16.0, 25.0):                     # dry sand to saturated clay
        rows.append([er, Z0(2*np.pi*1e9, er, sigma_soil).real,
                     source_reflection(er), 2*L_probe*np.sqrt(er)/c*1e9])
    fw.table(["epsilon_r", "Z_0 [ohm]", "r_s", "round trip [ns]"], rows)

    f = np.logspace(6, 9.6, 600)                          # 1 MHz to 4 GHz
    g, z0 = gamma(2*np.pi*f, er_soil, sigma_soil), Z0(2*np.pi*f, er_soil, sigma_soil)
    loads = {"short circuit, $r_L=-1$": z0*np.tanh(g*L_probe),
             "open circuit, $r_L=+1$":  z0/np.tanh(g*L_probe),
             "matched, $r_L=0$":        z0}
    fw.show_records(f/1e6, {k: np.log10(np.abs(v)) for k, v in loads.items()},
                    t_label="frequency [MHz]", y_label=r"$\log_{10}|Z_{in}|$  [ohm]",
                    log_t=True, title="The three loads a TDR is calibrated against")

    w = 2*np.pi*1e9
    fw.values({"Z_0 at 1 GHz [ohm]":   Z0(w, er_soil, sigma_soil).real,
               "wave speed [1e8 m/s]": w/gamma(w, er_soil, sigma_soil).imag/1e8,
               "r_s at the generator": source_reflection(er_soil),
               "one round trip [ns]":  2*L_probe*np.sqrt(er_soil)/c*1e9})
    fw.check_scalar("Z_0 at 1 GHz, against sqrt(mu/eps) x ln(d/a)/pi",
                    Z0(w, er_soil, sigma_soil).real,
                    np.sqrt(mu_0/(er_soil*epsilon_0))*G_geom, rtol=0.01, unit=" ohm")
    fw.check_scalar("the speed read off gamma at 1 GHz, against c/sqrt(er)",
                    w/gamma(w, er_soil, sigma_soil).imag, c/np.sqrt(er_soil),
                    rtol=0.01, unit=" m/s")
    z0_dc = np.sqrt(mu_0/(er_soil*epsilon_0))*G_geom
    fw.check_scalar("r_s at the generator, against (Z_s - Z_0)/(Z_s + Z_0)",
                    source_reflection(er_soil), (50.0 - z0_dc)/(50.0 + z0_dc), rtol=0.01)


def read_treads(t, v):
    """What an instrument picks off the trace: the time and size of each riser."""
    j = np.flatnonzero(np.abs(np.diff(v)) > 1e-9) + 1
    return t[j], v[j] - v[j - 1]


def topp(er):
    """Topp's 1980 calibration: volumetric water content from permittivity [-]."""
    return -5.3e-2 + 2.92e-2*er - 5.5e-4*er**2 + 4.3e-6*er**3


def travelling_step(source_reflection, er_soil, sigma_soil, G_geom, L_probe, Z_s):
    """The same bounce series, kept as V(z,t) and I(z,t) along the whole line."""
    alpha = 0.5*np.sqrt(mu_0/(er_soil*epsilon_0))*sigma_soil  # [1/m]
    Z0_line = np.sqrt(mu_0/(er_soil*epsilon_0))*G_geom        # the sigma -> 0 limit
    c_line = c/np.sqrt(er_soil)
    r_s, r_L = source_reflection(er_soil), 1.0                # open far end, so r_L = +1
    V0 = Z0_line/(Z0_line + Z_s)

    z_line = np.linspace(0, L_probe, 161)
    t_line = np.linspace(-1e-9, 28e-9, 120)
    Tg, Zl = np.meshgrid(t_line, z_line, indexing="ij")

    Vzt = np.zeros_like(Tg)
    Izt = np.zeros_like(Tg)
    for m in range(30):
        out = 2*m*L_probe + Zl                             # distance travelled, going out
        back = (2*m + 2)*L_probe - Zl                      # and the same bounce coming back
        Vp = V0*(r_s*r_L)**m*np.exp(-alpha*out)*np.where(Tg >= out/c_line, 1.0, 0.0)
        Vm = V0*r_L*(r_s*r_L)**m*np.exp(-alpha*back)*np.where(Tg >= back/c_line, 1.0, 0.0)
        Vzt = Vzt + Vp + Vm
        Izt = Izt + (Vp - Vm)/Z0_line

    fw.show_profiles(z_line, {"V(z,t)  [V]": Vzt, "Z0 I(z,t)  [V]": Izt*Z0_line},
                     t_line*1e9, value_name="t", unit=" ns", value_fmt="{:.1f}",
                     xlabel="distance along the probe z [m]", ylabel="[V]",
                     title="One step, bouncing between the generator and the open end. "
                           "Press play")
    fw.show_records(t_line*1e9, {"$z=0$, at the generator": Vzt[:, 0],
                                 "$z=L/2$": Vzt[:, len(z_line)//2],
                                 "$z=L$, the open end": Vzt[:, -1]},
                    t_label="time after the step [ns]", y_label="voltage [V]", log_t=False,
                    title="The same wave, recorded at three places along the line")
    fw.values({"first level at the generator [V]": V0,
               "peak at the open end [V]":         Vzt[:, -1].max(),
               "2 V_0 exp(-alpha L) [V]":          2*V0*np.exp(-alpha*L_probe),
               "largest current at the end [A]":   np.abs(Izt[:, -1]).max()})


def soil_table(staircase, permittivity_from_tread, conductivity_from_ratio,
               source_reflection, L_probe):
    """Four soils through your staircase, then your inversion run backwards on each."""
    t = np.linspace(-1e-9, 60e-9, 200001)
    soils = {"dry sand":       (4.0,  0.002),
             "moist loam":     (9.0,  0.005),
             "wet loam":       (16.0, 0.010),
             "saturated clay": (25.0, 0.020)}

    traces = {}
    for name, (er_t, sg_t) in soils.items():
        traces[name] = staircase(t, er_t, sg_t)
    fw.show_records(t*1e9, traces, t_label="time after the step [ns]", log_t=False,
                    y_label="voltage at the input [V]",
                    title="One step, four soils. Wider treads mean wetter ground")

    rows = []
    for name, (er_t, sg_t) in soils.items():
        t_jump, riser = read_treads(t, traces[name])
        tread = t_jump[1] - t_jump[0]
        er_read = permittivity_from_tread(tread, L_probe)
        sg_read = conductivity_from_ratio(riser[2]/riser[1], er_read, L_probe,
                                          source_reflection(er_read), 1.0)
        rows.append([name, tread*1e9, er_read, er_t, sg_read, sg_t, topp(er_read)])
    fw.table(["soil", "tread [ns]", "er read", "er true", "sigma read", "sigma true",
              "water [-]"], rows)

    tj, ri = read_treads(t, traces["wet loam"])
    er_read = permittivity_from_tread(tj[1] - tj[0], L_probe)
    fw.check_scalar("the permittivity you read back, against the soil that made the trace",
                    er_read, 16.0, rtol=0.01)
    fw.check_scalar("the conductivity you read back, against the soil that made the trace",
                    conductivity_from_ratio(ri[2]/ri[1], er_read, L_probe,
                                            source_reflection(er_read), 1.0),
                    0.010, rtol=0.01, unit=" S/m")


def exact_vs_series(Z_in_open, staircase, er_soil, G_geom, L_probe, Z_s):
    """Your Z_in_open driven by a step, against your staircase, at three conductivities."""
    def tdr_exact(er, sigma, nt=1 << 16, dt=2e-12, t0=2e-9):
        w = 2*np.pi*np.fft.rfftfreq(nt, dt)
        with np.errstate(divide="ignore", invalid="ignore"):
            Zin = Z_in_open(w, er, sigma)
        Zin[0] = G_geom/(sigma*L_probe)                    # at DC the line is a resistor
        tt = np.arange(nt)*dt
        step = 0.5*(1 + np.tanh((tt - t0)/(5*dt)))         # a step with a 10 ps edge
        dv = np.fft.irfft(np.fft.rfft(np.gradient(step, dt))*(Zin/(Zin + Z_s)), nt)
        return tt - t0, np.cumsum(dv)*dt

    for sigma_try in (0.002, 0.020, 0.100):
        t_e, v_e = tdr_exact(er_soil, sigma_try)
        m = (t_e >= -1e-9) & (t_e <= 40e-9)
        loss = sigma_try/(2*np.pi*500e6*er_soil*epsilon_0)
        fw.show_records(t_e[m]*1e9,
                        {"staircase of the series": staircase(t_e[m], er_soil, sigma_try),
                         "exact, $Z_0\\coth(\\gamma L)$": v_e[m]},
                        t_label="time after the step [ns]",
                        y_label="voltage at the input [V]", log_t=False,
                        title=f"$\\epsilon_r$ = {er_soil:g}, $\\sigma$ = {sigma_try:g} S/m."
                              f"  Loss tangent at 500 MHz: {loss:.3f}")
