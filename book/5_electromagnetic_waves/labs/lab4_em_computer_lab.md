---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
    format_version: 0.13
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
mystnb:
  # Workbook page: the task cells contain `___` blanks by design, so it must
  # not be executed at build time. Readers run it themselves with Live Code.
  execution_mode: 'off'
---

# Lab 4: Evanescent waves, thin layers and the two-conductor soil probe

:::{admonition} Computer lab
:class: note

Five tasks in plain NumPy. `fwtools` only draws, and every slider runs in the browser.
:::

## Learning objectives

- When a boundary stops transmitting, and what is left on the far side of it.
- Why a thin layer can be invisible, or brighter than a thick one.
- How two wires pushed into the ground measure its water and its salt.

---

## Part 0 — Setup

Run this once. It contains no physics: it fetches the packages the browser lacks and locates `fwtools`.

```{code-cell} ipython3
import sys, pathlib

import numpy as np
import matplotlib.pyplot as plt
from scipy.constants import c, mu_0, epsilon_0

# --- Live Code housekeeping, not part of the physics -----------------------
try:
    import plotly.io as pio
except ModuleNotFoundError:
    print("Fetching plotly. A few seconds, and only the first time...")
    import micropip
    await micropip.install("plotly")
    import plotly.io as pio

try:
    import nbformat                                    # noqa: F401
except ModuleNotFoundError:
    import micropip, types
    try:
        await micropip.install("nbformat")
    except Exception:
        _nb = types.ModuleType("nbformat")
        _nb.__version__ = "5.10.4"
        sys.modules["nbformat"] = _nb

for _p in (".", "book/5_electromagnetic_waves/labs"):
    if (pathlib.Path(_p) / "fwtools.py").exists():
        sys.path.insert(0, _p)
        break
try:
    import fwtools as fw
except ModuleNotFoundError:
    from pyodide.http import pyfetch
    _r = await pyfetch("fwtools.py")
    pathlib.Path("fwtools.py").write_bytes(await _r.bytes())
    import fwtools as fw

pio.renderers.default = "plotly_mimetype+notebook"
eta0 = np.sqrt(mu_0 / epsilon_0)        # 376.73 ohm, the impedance of free space
# ---------------------------------------------------------------------------
print("ready")
```

---

## Part 1 — Past the critical angle

A ground-penetrating radar works inside a wet clay ($\epsilon_r=9$) that rests on dry sand ($\epsilon_r=3$). The wave meets the boundary from the slow side, and phase matching along the boundary fixes the horizontal wavenumber in both media,

$$ k_x = n_1k_0\sin\theta_i = n_2k_0\sin\theta_t , \qquad n_m=\sqrt{\epsilon_{r,m}} , $$

which is Snell's law as {doc}`../05_03_oblique_incidence` derives it. The vertical wavenumber then follows from $k_x^2+k_z^2=k^2$ in each medium separately. Nothing in that statement requires $k_z$ to be real.

```{figure} figures/lab4_critical.svg
:name: fig-lab4-critical
:width: 92%

The model of this part. A plane wave inside the clay meets the sand beneath it. Above the critical angle the field in the sand no longer propagates downward: it decays.
```

Explore it before you compute it. Move the angle, change the pair of media, and watch what happens to $k_{z2}$ and to the field below the boundary. Then build the same calculation yourself in the cells that follow.

```{raw} html
:file: ../interactives/evanescent_embed.html
```

### Task 1 — the vertical wavenumber, and which square root is physical

Both roots of $k_z^2=k^2-k_x^2$ solve the wave equation. Only one of them is a field. With the book's $e^{+j\omega t}$ and a depth factor $e^{-jk_zz}$, write down which sign of $\operatorname{Im}k_z$ makes the field grow without limit as $z$ increases, and reject it.

**Predict** before running. Sweep the angle from zero. The quantity under the root in medium 2 is $(n_2k_0)^2-(n_1k_0\sin\theta_i)^2$. At what angle does it reach zero? Past that angle, what has happened to the transmitted wave, and what must $|r|$ therefore be?

```{code-cell} ipython3
er1, er2 = 9.0, 3.0                      # wet clay over dry sand
f0 = 100e6                               # GPR centre frequency [Hz]
n1, n2 = np.sqrt(er1), np.sqrt(er2)
k0, lam0, omega = 2*np.pi*f0/c, c/f0, 2*np.pi*f0
eta1, eta2 = eta0/n1, eta0/n2            # wave impedances [ohm]

# Task 1 -- two blanks.
def kz(n, kx):
    """Vertical wavenumber in a medium of index n, for horizontal wavenumber kx.
    Both roots of kz**2 = (n*k0)**2 - kx**2 are returned by np.sqrt up to a sign.
    The field carries exp(-1j*kz*z), so one of them grows as z increases."""
    root = np.sqrt(np.asarray((n*k0)**2 - kx**2, dtype=complex))
    grows = ___                          # True where this root would grow with depth
    return np.where(grows, -root, root)

def theta_c(n1, n2):
    """The angle at which kz in medium 2 reaches zero [rad].
    Phase matching keeps kx the same on both sides, kx = n1*k0*sin(theta_i)."""
    return ___

# --- given: the Fresnel coefficients of 05_04, written with kz so that they
# --- keep working once kz turns imaginary. cos(theta) = kz/(n*k0) -----------
def fresnel(th_i):
    kx = n1*k0*np.sin(th_i)
    cos1, cos2 = kz(n1, kx)/(n1*k0), kz(n2, kx)/(n2*k0)
    rH = (eta2*cos1 - eta1*cos2)/(eta2*cos1 + eta1*cos2)      # 05_04, H polarization
    rV = (eta2*cos2 - eta1*cos1)/(eta2*cos2 + eta1*cos1)      # 05_04, V polarization
    return rH, rV, kx, kz(n2, kx)

th = np.radians(np.linspace(0.0, 89.5, 400))
rH, rV, kx, kz2 = fresnel(th)
thc = theta_c(n1, n2)

fw.show_records(np.degrees(th), {"|r| H polarization": np.abs(rH),
                                 "|r| V polarization": np.abs(rV)},
                t_label="incidence angle [deg]", y_label="|r|", log_t=False,
                title=f"Reflection from the slow side. Your critical angle: {np.degrees(thc):.2f} deg")
fw.show_records(np.degrees(th), {"phase of r, H [deg]": np.degrees(np.angle(rH)),
                                 "phase of r, V [deg]": np.degrees(np.angle(rV))},
                t_label="incidence angle [deg]", y_label="phase [deg]", log_t=False,
                title="Past the critical angle the reflection keeps its size and turns its phase")

beyond = th > thc + np.radians(0.5)
fw.check_abs("k_z2 vanishes at your critical angle", np.abs(fresnel(thc)[3])/k0, 1e-6)
fw.check_abs("|r| = 1 beyond it, both polarizations",
             np.concatenate([np.abs(rH[beyond]), np.abs(rV[beyond])]) - 1.0, 1e-9,
             hint="if |r| < 1 past the critical angle, power is leaving through a wave that cannot propagate")
```

The picture below is the field itself. Medium 1 holds the incident and the reflected wave together, so it shows a standing pattern across $z$ and a travelling one along $x$. Medium 2 holds whatever is left.

```{code-cell} ipython3
# --- given: a snapshot of Re(E_y), with the incidence angle on the slider ---
x = np.linspace(-1.5, 3.0, 120)*lam0                     # [m]
z = np.linspace(-1.2, 0.9, 80)*lam0                      # [m], positive downward
X, Z = np.meshgrid(x, z, indexing="ij")
angles = np.concatenate([np.linspace(5.0, 30.0, 5),      # [deg], packed around
                         np.linspace(33.0, 40.0, 6),     # the critical angle, which
                         np.linspace(48.0, 85.0, 5)])    # is where the picture changes

maps = []
for a in angles:
    r_a, _, kx_a, kz2_a = fresnel(np.radians(a))
    kz1_a = kz(n1, kx_a)
    E1 = (np.exp(-1j*(kx_a*X + kz1_a*Z))                 # incident, going down
          + r_a*np.exp(-1j*(kx_a*X - kz1_a*Z)))          # reflected, going up
    E2 = (1 + r_a)*np.exp(-1j*(kx_a*X + kz2_a*np.maximum(Z, 0.0)))
    maps.append(np.real(np.where(Z < 0, E1, E2)))

fw.show_map(x, z, np.array(maps), angles, value_name="incidence angle", unit=" deg",
            value_fmt="{:.0f}", x_label="x [m]", y_label="z [m], downward",
            c_label="Re E_y", y_down=True, signed=True, equal_aspect=True, height=460,
            title="The field either side of the boundary. The sand is below z = 0")
```

:::{admonition} Solution — Task 1
:class: dropdown

```python
def kz(n, kx):
    root = np.sqrt(np.asarray((n*k0)**2 - kx**2, dtype=complex))
    grows = root.imag > 0          # exp(-1j*kz*z) = exp(+Im(kz)*z) grows when Im(kz) > 0
    return np.where(grows, -root, root)

def theta_c(n1, n2):
    return np.arcsin(n2/n1)        # kx = n2*k0 is as large as medium 2 can match
```

`np.arcsin` returns `nan` when $n_2>n_1$, which is the honest answer: coming from the fast side there is no critical angle.
:::

### Task 2 — how deep the field reaches, and what it carries

Beyond $\theta_c$ the factor $e^{-jk_zz}$ with $k_z=-j\kappa$ becomes $e^{-\kappa z}$. The field is there, it is large, and it goes nowhere. Two numbers settle what that means.

**Predict** first. The field at the boundary is continuous, so the transmitted amplitude is $1+r$ with $|r|=1$: how large can $|1+r|$ be, and at which angle? If a field of that size sits in the sand, how can it be true that no power enters the sand?

```{code-cell} ipython3
# Task 2 -- two blanks.
def decay_depth(kz2):
    """Depth at which the evanescent field falls to 1/e of its boundary value [m].
    The field goes as exp(-1j*kz2*z) with kz2 purely imaginary."""
    return ___

def Sz_mean(E, kz_here, w):
    """Time-averaged power crossing a plane z = constant, per unit area [W/m^2].
    For E = y^ E_y, Faraday gives H_x = -kz*E_y/(w*mu_0), and <S> = 0.5*Re(E x H*),
    whose z-component is 0.5*Re(E_y*conj(-H_x))... so only one part of kz survives."""
    return ___

# --- given: the two numbers, over the whole sweep --------------------------
S_in = Sz_mean(1.0, kz(n1, kx), omega)                   # the incident flux [W/m^2]
R = np.abs(rH)**2
T = Sz_mean(1 + rH, kz2, omega)/S_in
below = th < thc - np.radians(0.5)

fw.show_records(np.degrees(th), {"reflected power R": R, "transmitted power T": T,
                                 "R + T": R + T},
                t_label="incidence angle [deg]", y_label="fraction of incident power",
                log_t=False, title="Where the power goes")
fw.show_records(np.degrees(th[beyond]), {"decay depth [m]": decay_depth(kz2[beyond])},
                t_label="incidence angle [deg]", y_label="1/e depth in the sand [m]",
                log_t=False, title=f"How far the field reaches into the sand at {f0/1e6:.0f} MHz")

print(f"at the critical angle, |1 + r| = {abs(1 + fresnel(thc)[0]):.3f}")
for a in (40.0, 45.0, 60.0):
    print(f"  {a:.0f} deg: decay depth {decay_depth(fresnel(np.radians(a))[3]):.3f} m"
          f" = {decay_depth(fresnel(np.radians(a))[3])/lam0:.3f} free-space wavelengths")

fw.check_close("below the critical angle, R + T = 1", R[below] + T[below], 1.0, rtol=1e-6)
fw.check_abs("beyond it, no time-averaged power crosses the boundary", T[beyond], 1e-12,
             hint="T must be exactly zero, not merely small: Re(kz2) is zero there")
```

:::{admonition} Solution — Task 2
:class: dropdown

```python
def decay_depth(kz2):
    return 1.0/np.abs(kz2.imag)

def Sz_mean(E, kz_here, w):
    return 0.5*np.abs(E)**2*kz_here.real/(w*mu_0)
```
:::

:::{admonition} A field with no power in it
:class: important dropdown

At $\theta_c$ the transmitted amplitude is exactly **twice** the incident one, $|1+r|=2$, and the transmitted power is exactly zero. Those two statements live together because $\langle S_z\rangle$ carries $\operatorname{Re}k_z$, and past the critical angle $k_z$ is purely imaginary. Amplitude and energy flow are different questions, and a boundary can answer them differently.

The field is not weak, only short. At $45^\circ$ it falls to $1/e$ in **0.39 m**, and at $60^\circ$ in 0.25 m, which at 100 MHz is a tenth of a free-space wavelength. Bring a third medium within that distance and the power that could not cross alone now crosses, which is how a wave tunnels, and why a GPR antenna must be coupled to the ground rather than held above it.

Turn the two media around, sand over clay, and `theta_c` returns `nan`. Coming from the fast side every angle transmits, and the Brewster angle of lab 3 question 4 is the interesting one instead. Which of the two is interesting depends on which way the wave is going.
:::

---

## Part 2 — Two boundaries

A layer of dry sand lies between the air and the wet clay beneath, or is buried as a lens inside the clay. Either way the radar now receives two echoes, one from the top of the layer and one from its bottom, and between them the wave bounces up and down inside the layer for as long as there is anything left. Summing every bounce as a geometric series gives the reflection coefficient of the whole layer,

$$ R=\frac{r_{12}+r_{23}\,e^{-2jk_2d}}{1+r_{12}r_{23}\,e^{-2jk_2d}} , \qquad r_{ab}=\frac{\eta_b-\eta_a}{\eta_b+\eta_a} , $$ (eq:lab4-Rlayer)

with $k_2$ the wavenumber inside the layer. The numerator is the two echoes; the denominator is every internal bounce. All media here are lossless and non-magnetic, so $\eta_m=\eta_0/\sqrt{\epsilon_{r,m}}$.

```{figure} figures/lab4_layer.svg
:name: fig-lab4-layer
:width: 92%

The model of Task 4. A sand lens inside clay returns an echo from its top and one from its bottom, and then a weaker multiple from the extra round trip.
```

### Task 3 — the layer in the frequency domain

**Predict** before running. A 100 MHz radar looks down at a dry sand crust ($\epsilon_r=4$) over wet clay ($\epsilon_r=25$). With no crust at all the air meets the clay directly and $|R|=2/3$. Add a crust a quarter of a wavelength thick: does the echo get stronger or weaker? Both interfaces reflect with the same sign here. What does the extra half wavelength of two-way path do to the second echo?

```{code-cell} ipython3
er_a, er_b, er_c = 1.0, 4.0, 25.0        # air, dry sand crust, wet clay
f_gpr = 100e6                            # [Hz]
v_b = c/np.sqrt(er_b)                    # wave speed inside the crust [m/s]
lam_b = v_b/f_gpr                        # wavelength inside the crust [m]

# Task 3 -- two blanks.
def r_pair(ea, eb):
    """Normal-incidence reflection coefficient from medium a into medium b.
    (eta_b - eta_a)/(eta_b + eta_a) with eta = eta0/sqrt(er), written in er."""
    return ___

def R_layer(e1, e2, e3, d, f):
    """eq:lab4-Rlayer -- the layer's reflection coefficient, every bounce included."""
    r12, r23 = r_pair(e1, e2), r_pair(e2, e3)
    k2 = 2*np.pi*f*np.sqrt(e2)/c                 # wavenumber inside the layer [1/m]
    p = ___                                      # what one round trip does to the phase
    return (r12 + r23*p)/(1 + r12*r23*p)

# --- given: the layer swept in thickness, for four different media beneath -
d_grid = np.linspace(0.0, 1.0, 400)*lam_b                        # [m]
third = [100.0, 25.0, 9.0, 1.5]                                  # epsilon_r of medium 3
fw.show_profiles(d_grid/lam_b, np.array([np.abs(R_layer(er_a, er_b, e3, d_grid, f_gpr))
                                         for e3 in third]), third,
                 value_name="epsilon_r of medium 3", value_fmt="{:.4g}",
                 xlabel="layer thickness d / wavelength in the layer", ylabel="|R|",
                 title="One layer, swept in thickness", ylim=(0.0, 1.0))

# --- given: the same layer swept in frequency, at a fixed thickness --------
f_sweep = np.linspace(10e6, 600e6, 500)                          # [Hz]
fw.show_records(f_sweep/1e6, {f"d = {dd:.2f} m": np.abs(R_layer(er_a, er_b, er_c, dd, f_sweep))
                              for dd in (0.10, 0.375, 0.90)},
                t_label="frequency [MHz]", y_label="|R|", log_t=False,
                title="The same three crusts, seen by a radar that can change frequency")

d_quarter = lam_b/4
print(f"wavelength in the crust {lam_b:.3f} m, so a quarter of it is {d_quarter:.4f} m")
print(f"|R| with no crust      {abs(R_layer(er_a, er_b, er_c, 0.0, f_gpr)):.4f}")
print(f"|R| at a quarter wave  {abs(R_layer(er_a, er_b, er_c, d_quarter, f_gpr)):.4f}")
print(f"|R| at a half wave     {abs(R_layer(er_a, er_b, er_c, lam_b/2, f_gpr)):.4f}")

fw.check_scalar("no crust at all, against a single air-to-clay step",
                abs(R_layer(er_a, er_b, er_c, 0.0, f_gpr)), abs(r_pair(er_a, er_c)), rtol=1e-9)
fw.check_scalar("a quarter-wave crust, against the quarter-wave transformer",
                abs(R_layer(er_a, er_b, er_c, d_quarter, f_gpr)),
                abs((np.sqrt(er_a*er_c) - er_b)/(np.sqrt(er_a*er_c) + er_b)), rtol=1e-6,
                hint="a quarter wave turns the layer into an impedance eta_2**2/eta_3")
```

:::{admonition} Solution — Task 3
:class: dropdown

```python
def r_pair(ea, eb):
    return (np.sqrt(ea) - np.sqrt(eb))/(np.sqrt(ea) + np.sqrt(eb))

def R_layer(e1, e2, e3, d, f):
    r12, r23 = r_pair(e1, e2), r_pair(e2, e3)
    k2 = 2*np.pi*f*np.sqrt(e2)/c
    p = np.exp(-2j*k2*d)        # down and back up, so twice k2*d
    return (r12 + r23*p)/(1 + r12*r23*p)
```
:::

### Task 4 — the same layer in time, and the thickness that rings

A radar does not send one frequency. It sends a short pulse, here a Ricker wavelet of peak frequency 100 MHz, and what comes back is the two echoes plus the multiples, each delayed by one more round trip $\tau=2d\sqrt{\epsilon_{r,2}}/c$.

Now the layer is a **sand lens inside clay**, so the two interfaces reflect with *opposite* signs. A thin lens then returns almost nothing, because the two echoes arrive on top of each other and cancel. Somewhere above that the delay is right for them to add instead.

**Predict** before running. The wavelet has a peak followed by a trough, 3.9 ns apart. At what two-way time do the peak of the top echo and the trough of the inverted bottom echo land on the same instant? What layer thickness is that?

```{code-cell} ipython3
e1, e2, e3 = 25.0, 4.0, 25.0             # a dry sand lens inside wet clay
r12, r23 = r_pair(e1, e2), r_pair(e2, e3)
lam_lens = c/np.sqrt(e2)/f_gpr           # wavelength inside the lens [m]

# Task 4 -- two blanks.
def two_way_time(d, er):
    """Time to cross a layer of thickness d and come back [s]."""
    return ___

def bottom_echo(r12, r23):
    """Amplitude of the first echo from the bottom of the layer, relative to the
    incident wave: down through the top interface, off the bottom, back up again."""
    return ___

# --- given: a Ricker wavelet and the bounce series it produces -------------
def ricker(t, fc):
    a = (np.pi*fc*t)**2
    return (1 - 2*a)*np.exp(-a)          # unit peak at t = 0

dt, nt = 0.05e-9, 2048
t_ax = (np.arange(nt) - 400)*dt          # [s]

def trace(d, bounces=60):
    tau = two_way_time(d, e2)
    g = r12*ricker(t_ax, f_gpr)                      # the echo from the top
    amp = bottom_echo(r12, r23)                      # the echo from the bottom
    for n in range(1, bounces):                      # and every internal multiple
        g = g + amp*ricker(t_ax - n*tau, f_gpr)
        amp *= (-r12)*r23
    return g

d_frames = np.linspace(0.01, 1.5, 40)                # [m]
fw.show_profiles(t_ax*1e9, np.array([trace(d) for d in d_frames]), d_frames,
                 value_name="lens thickness d", value_fmt="{:.3f}", unit=" m",
                 xlabel="time [ns]", ylabel="reflected amplitude",
                 title="Press play: the bottom echo walks away from the top one")

d_fine = np.linspace(0.005, 1.5, 200)                # [m]
swing = np.array([trace(d).max() - trace(d).min() for d in d_fine])
d_tuning = d_fine[swing.argmax()]
fw.show_records(d_fine, {"peak-to-trough of the trace": swing},
                t_label="lens thickness d [m]", y_label="amplitude", log_t=False,
                peaks={"peak-to-trough of the trace": (d_tuning, swing.max())},
                title=f"Tuning: the thickest echo comes from a lens only {d_tuning:.3f} m thick")

t_pt = 3.898e-9                                      # the wavelet's own peak-to-trough time [s]
print(f"wavelength in the lens {lam_lens:.3f} m, a quarter of it {lam_lens/4:.3f} m")
print(f"tuning thickness measured {d_tuning:.3f} m = {d_tuning/lam_lens:.3f} wavelengths")
print(f"amplitude: thin lens {swing[0]:.3f}, at tuning {swing.max():.3f}, thick lens {swing[-1]:.3f}")

fw.check_scalar("the tuning thickness, against the wavelet's own peak-to-trough time",
                d_tuning, t_pt*c/np.sqrt(e2)/2, rtol=0.03,
                hint="the two echoes add when one round trip equals the peak-to-trough time")
_G, _W = np.fft.rfft(trace(0.30)), np.fft.rfft(ricker(t_ax, f_gpr))
_f = np.fft.rfftfreq(nt, dt); _b = (_f > 30e6) & (_f < 250e6)
fw.check_close("the trace you built against R_layer, frequency by frequency",
               np.abs(_G[_b]/_W[_b]), np.abs(R_layer(e1, e2, e3, 0.30, _f[_b])), rtol=1e-4,
               hint="the bounce series in time and eq:lab4-Rlayer in frequency are the same statement")
```

:::{admonition} Solution — Task 4
:class: dropdown

```python
def two_way_time(d, er):
    return 2*d*np.sqrt(er)/c            # down and back, at speed c/sqrt(er)

def bottom_echo(r12, r23):
    return (1 - r12**2)*r23             # transmitted down, reflected, transmitted up
```

$(1-r_{12}^2)$ is $t_{12}t_{21}$ written out, since $t_{12}=1+r_{12}$, $t_{21}=1-r_{12}$.
:::

:::{admonition} One number decides everything: the two-way time in periods
:class: important dropdown

The sand crust first. Both its interfaces reflect negative, so a quarter-wave crust delays the second echo by half a period and the two cancel: $|R|$ falls from **0.667 to 0.111**, and the same layer at half a wavelength returns the full 0.667 again. That is an antireflection coating, and it is why a radome, a lens coating and a quarter-wave matching layer are one piece of physics. In the frequency sweep the notch repeats, which is the frequency response that lets a wideband radar measure a layer it cannot resolve in time.

The lens is the opposite case. Its two interfaces reflect with opposite signs, so a thin lens cancels itself: the peak-to-trough swing is **0.086** as $d\to0$, against 0.778 for a single thick interface. Grow it and the echoes pull apart, and at $d=0.290$ m the trough of one lands on the peak of the other: the swing reaches **1.10**, forty per cent larger than a single interface. That is the tuning thickness, and it is why a thin bed can look brighter than a thick one on a radar or a seismic section.

Two numbers that are nearly but not quite the same are worth separating. The frequency domain puts its extremum at exactly $d=\lambda/4=0.375$ m. The time domain puts the largest swing at 0.290 m, which is $0.19\lambda$. Neither is wrong. The frequency statement is about one frequency; the time statement is about a wavelet whose own peak-to-trough time is $0.39T$, not $0.5T$, and $0.39T$ of two-way time is $0.29$ m of lens. Change the wavelet and the tuning thickness moves with it.

Below tuning the echo keeps shrinking but its shape stops changing. A radar cannot tell a thinner lens from a weaker one, which is the resolution limit stated honestly: not a thickness at which seeing stops, but a thickness below which thickness and contrast stop being separable.
:::

---

## Part 3 — A two-conductor line as a soil instrument

Two parallel rods pushed into the ground are a transmission line whose dielectric is the soil. {doc}`../02_03_transmission_lines` gives a line the two numbers that matter, $L'$ and $C'$, from the geometry and the material between the conductors. For a probe this runs backwards: the geometry is known, so the measurement returns the material.

Three facts set the whole instrument. Writing $g$ for the geometry factor of the rod pair,

$$ C'=\epsilon g,\qquad G'=\sigma g,\qquad L'=\mu_0/g,\qquad g=\frac{\eta_0}{Z_{0,\mathrm{air}}} , $$

because the capacitance and the conductance of the same rod pair solve the same Laplace problem. The first gives the speed, $v=1/\sqrt{L'C'}=c/\sqrt{\epsilon_r}$, so a round trip along the rods times the permittivity. The second gives the resistance the open-ended probe presents once everything has settled, $R=1/(G'L)$, so the final level of the trace times the conductivity.

```{figure} figures/lab4_probe.svg
:name: fig-lab4-probe
:width: 92%

The model of this part. A step is launched down a 50 Ω cable into a probe of length $L$ whose rods are open at the far end. The trace shows the junction, then the echo from the open end, then a level set by the soil conductivity.
```

### Task 5 — read the soil off the trace

**Predict** before running. The probe is 0.20 m long. In dry sand ($\epsilon_r\approx4$) and in saturated clay ($\epsilon_r\approx25$), how long does the step take to reach the open end and return? Which way does the echo move as the soil wets? And if the soil conducts, where does the energy go that used to come back?

```{code-cell} ipython3
L_probe, Z0_air, Z_cable, t_launch = 0.20, 200.0, 50.0, 2e-9     # [m], [ohm], [ohm], [s]

# --- given: the probe, as a lossy transmission line. No physics for you here,
# --- this is the instrument. It returns the voltage seen back at the cable --
def tdr_trace(er, sigma, nt=1 << 16, dt=5e-12, trise=150e-12):
    g = eta0/Z0_air                                   # geometry factor of the rod pair
    f = np.fft.rfftfreq(nt, dt); w = 2*np.pi*f
    Lp, Cp, Gp = mu_0/g, er*epsilon_0*g, sigma*g      # per unit length
    gam = np.sqrt(1j*w*Lp*(Gp + 1j*w*Cp) + 0j)
    gam = np.where(gam.real < 0, -gam, gam)
    Zp = np.sqrt(1j*w*Lp/(Gp + 1j*w*Cp) + 0j)
    with np.errstate(divide="ignore", invalid="ignore"):
        Zin = Zp/np.tanh(gam*L_probe)                 # open-ended line
    Zin[0] = 1.0/(sigma*g*L_probe)                    # the DC limit, 1/(G'L)
    rho = (Zin - Z_cable)/(Zin + Z_cable)
    t = np.arange(nt)*dt
    step = 0.5*(1 + np.tanh((t - t_launch)/(trise/2)))
    dstep = np.gradient(step, dt)
    return t, step + np.cumsum(np.fft.irfft(np.fft.rfft(dstep)*rho, nt))*dt

def pick_open_end(t, v):
    """Time of the steepest rise after the launch: the echo from the open end [s]."""
    m = (t > t_launch + 0.3e-9) & (t < t_launch + 40e-9)
    return t[m][np.argmax(np.gradient(v, t)[m])] - t_launch

def topp(er):
    """Topp's 1980 calibration: volumetric water content from permittivity [-]."""
    return -5.3e-2 + 2.92e-2*er - 5.5e-4*er**2 + 4.3e-6*er**3

# Task 5 -- two blanks.
def apparent_permittivity(t_round, L):
    """Relative permittivity from the round-trip time along a probe of length L."""
    return ___

def conductivity(R, L, Z0a):
    """Bulk soil conductivity [S/m] from the probe resistance R = 1/(G'L),
    with G' = sigma*g and g = eta0/Z0_air."""
    return ___

# --- given: four soils, and what the instrument reports --------------------
soils = {"dry sand":       (4.0,  0.002),
         "moist loam":     (9.0,  0.005),
         "wet loam":       (16.0, 0.010),
         "saturated clay": (25.0, 0.020)}

traces, picks = {}, {}
for name, (er_s, sig_s) in soils.items():
    t_s, v_s = tdr_trace(er_s, sig_s)
    traces[name] = v_s[:int(30e-9/5e-12)]
    picks[name] = pick_open_end(t_s, v_s)
t_show = np.arange(int(30e-9/5e-12))*5e-12

fw.show_records(t_show*1e9, traces, t_label="time [ns]", y_label="voltage on the cable [V]",
                log_t=False, peaks={k: ((t_launch + picks[k])*1e9, 1.0) for k in traces},
                title="One step, four soils. The circle marks the echo from the open end")

print(f"{'soil':<16}{'t_round [ns]':>13}{'epsilon_r':>11}{'water [-]':>11}"
      f"{'V_inf [V]':>11}{'sigma [S/m]':>13}")
for name, (er_s, sig_s) in soils.items():
    t_s, v_s = tdr_trace(er_s, sig_s)
    Ka = apparent_permittivity(picks[name], L_probe)
    V_inf = v_s[int(140e-9/5e-12)]
    R_probe = Z_cable*V_inf/(2 - V_inf)               # rho_inf = V_inf - 1
    print(f"{name:<16}{picks[name]*1e9:>13.3f}{Ka:>11.2f}{topp(Ka):>11.3f}"
          f"{V_inf:>11.3f}{conductivity(R_probe, L_probe, Z0_air):>13.4f}")

_er, _sig = 16.0, 0.010
_t, _v = tdr_trace(_er, _sig)
_Vinf = _v[int(140e-9/5e-12)]
fw.check_scalar("the permittivity you read back, against the soil that made the trace",
                apparent_permittivity(pick_open_end(_t, _v), L_probe), _er, rtol=0.01)
fw.check_scalar("the conductivity you read back, against the soil that made the trace",
                conductivity(Z_cable*_Vinf/(2 - _Vinf), L_probe, Z0_air), _sig, rtol=0.01,
                unit=" S/m")
```

Now break it. A saline soil conducts, and a conducting probe returns less and less from its far end.

```{code-cell} ipython3
# --- given: the same wet loam, made saline ---------------------------------
salty = {}
for sig_s in (0.001, 0.010, 0.050, 0.100, 0.300):
    _, v_s = tdr_trace(16.0, sig_s)
    salty[f"sigma = {sig_s:g} S/m"] = v_s[:int(30e-9/5e-12)]
fw.show_records(t_show*1e9, salty, t_label="time [ns]", y_label="voltage on the cable [V]",
                log_t=False, title="Conductivity eats the echo, but not the travel time")

print(f"{'sigma [S/m]':>12}{'step at the open end [V]':>26}{'permittivity read back':>24}")
for sig_s in (0.001, 0.010, 0.050, 0.100, 0.300):
    t_s, v_s = tdr_trace(16.0, sig_s)
    i0, i1 = int((t_launch + 0.6e-9)/5e-12), int((t_launch + 5.9e-9)/5e-12)
    print(f"{sig_s:>12.3f}{v_s[i1] - v_s[i0]:>26.3f}"
          f"{apparent_permittivity(pick_open_end(t_s, v_s), L_probe):>24.2f}")
print("\nthe soil is the same wet loam in every row: epsilon_r = 16")
```

:::{admonition} Solution — Task 5
:class: dropdown

```python
def apparent_permittivity(t_round, L):
    return (c*t_round/(2*L))**2         # v = c/sqrt(er) and t_round = 2L/v

def conductivity(R, L, Z0a):
    return Z0a/(eta0*L*R)               # R = 1/(sigma*g*L) with g = eta0/Z0a
```
:::

:::{admonition} The same line, read twice
:class: important dropdown

One trace carries two independent measurements, and they come from different parts of it. The **early** part is a travel time, so it reports $\epsilon_r$ and through Topp's calibration the water content: 0.055 in the dry sand, 0.400 in the saturated clay. The **late** part is a resistance, so it reports $\sigma$. Both inversions here return the soil that made the trace to better than one per cent, because both are exact consequences of $C'=\epsilon g$ and $G'=\sigma g$ with the same $g$.

That is the whole idea of a TDR soil probe, and the reason one costs rather less than a laboratory. Water has $\epsilon_r\approx80$ against 3 to 5 for dry minerals, so a few per cent of water by volume moves the round-trip time measurably, and the calibration is close to the same curve for most mineral soils.

Conductivity attacks the measurement from the other end. At $\sigma=0.001$ S/m the echo from the open end is a clean $+0.97$ V step. At 0.05 S/m it is $+0.12$ V, and by 0.1 S/m it has turned over and gone negative, because a salty probe is a resistor rather than an open circuit.

Watch what that does to the permittivity, which stays at 16.0 and then jumps to nonsense. Nothing changed in the soil. What failed is the picking rule: `pick_open_end` looks for the steepest **rise**, and once the echo is a fall there is no rise to find, so it reports some later feature instead. Every field instrument carries a rule like that one, and it is worth knowing the conditions under which it stops meaning what it says. A probe for saline soil picks the inflection rather than the rise, or abandons the open end and uses a shorted one.
:::

---

:::{admonition} What you measured today
:class: seealso

A single boundary does not always transmit. Past $\theta_c=35.3^\circ$ the vertical wavenumber in the sand is imaginary, $|r|=1$ exactly, the field at the boundary reaches twice the incident amplitude, and the time-averaged power crossing the boundary is exactly zero. The field is not gone; it reaches $1/e$ at 0.39 m at $45^\circ$, which is why anything brought inside that distance can collect the power that could not cross on its own.

A second boundary turns one echo into two, and the two-way time measured in periods decides what you see. A quarter-wave crust of sand over clay cancels its own echo, 0.667 down to 0.111, which is a matching layer. A sand lens in clay does the opposite and rings loudest at 0.29 m, forty per cent above a single interface. Both came out of the same four lines of code, with nothing changed but $\epsilon_r$ of the third medium.

A two-conductor line put into the ground reads the ground. The round trip gives $\epsilon_r$ and the water content; the level the trace settles to gives $\sigma$. The same geometry factor $g$ appears in both, which is why one probe and one trace are enough.
:::

:::{admonition} Run this lab on your own machine
:class: tip

Save <a href="../../_sources/5_electromagnetic_waves/labs/lab4_em_computer_lab.ipynb" download>lab4_em_computer_lab.ipynb</a> and {download}`fwtools.py` into the same folder, then

```bash
pip install jupyterlab numpy scipy matplotlib plotly ipympl
jupyter lab lab4_em_computer_lab.ipynb
```
:::
