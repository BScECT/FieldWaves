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

Six tasks in plain NumPy. `fwtools` only draws, and every slider runs in the browser.
:::

## Learning objectives

- When a boundary stops transmitting, and what is left on the far side of it.
- Why a thin layer can be invisible, or brighter than a thick one.
- How two wires pushed into the ground measure the water in it and the salt in it.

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

The model of this part. A plane wave inside the clay meets the sand beneath it, polarised with $\vec E=E_y\hat y$, out of the page. Above the critical angle the field in the sand no longer propagates downward: it decays. The orange curve on the right is a graph rather than a ray. Depth runs down its axis, and the width of the shaded band is $|E|$ at that depth.
```

Explore it before you compute it. Move the angle, change the pair of media, and watch what happens to $k_{z2}$ and to the field below the boundary. Then build the same calculation yourself in the cells that follow.

```{raw} html
:file: ../interactives/evanescent_embed.html
```

### Task 1 — the vertical wavenumber, and which square root is physical

Both roots of $k_z^2=k^2-k_x^2$ solve the wave equation. Only one of them is a field. With the book's $e^{+j\omega t}$ and a depth factor $e^{-jk_zz}$, write down which sign of $\operatorname{Im}k_z$ makes the field grow without limit as $z$ increases, and reject it.

**Predict** before running. Sweep the angle from zero. The quantity under the root in medium 2 is $(n_2k_0)^2-(n_1k_0\sin\theta_i)^2$. At what angle does it reach zero? Past that angle, what has happened to the transmitted wave, and what must $|r|$ therefore be?

The first curve the cell draws is the one the activity above already drew for you, for the same pair of media. That is the point: it is your answer key. Choose the wrong root and your $|r|$ leaves 1 past the critical angle while the activity's stays on it.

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

Two parallel rods pushed into the ground are a transmission line whose dielectric is the soil, and Part 2 has already done most of the work. A step sent down the rods reflects at the far end, comes back, reflects again at the generator and goes round once more. That is the same bounce series as the layer, with the two ends of the line in place of the two interfaces.

{doc}`../06_00_transmission_line` gives the line two numbers, and they divide the problem cleanly:

$$
\gamma=\sqrt{j\omega\mu(\sigma+j\omega\epsilon)},
\qquad
Z_0=\sqrt{\frac{j\omega\mu}{\sigma+j\omega\epsilon}}\;\frac{\ln(d/a)}{\pi}.
$$

The square roots carry the soil. The factor $\ln(d/a)/\pi$ carries the probe, and it is the only place the geometry appears. At the open far end $r_L=+1$; at the generator the returning wave meets $r_s=(Z_s-Z_0)/(Z_s+Z_0)$. For a unit step the measured voltage is then a staircase whose treads are one round trip $2L/c$ wide and whose risers shrink by $r_sr_L\exp(-\sqrt{\mu/\epsilon}\,\sigma L)$ each time.

```{figure} figures/lab4_probe.svg
:name: fig-lab4-probe
:width: 95%

The model of this part. A generator of impedance $Z_s$ launches a step into a probe of length $L$, made of two rods of radius $a$ a distance $d$ apart, open at the far end. Everything the soil does enters through $\gamma$ and $Z_0$; everything the probe does enters through $\ln(d/a)/\pi$.
```

Move the sliders before you write any code. Watch what the conductivity does to the risers and what the permittivity does to the treads, and find the setting at which the multiples disappear altogether.

```{raw} html
:file: ../interactives/tdr_line_embed.html
```

### The cross-section behind $Z_0$

$\gamma$ and $Z_0$ arrived above as formulas. Both come from a picture, and the picture is worth one cell before the formulas get used.

The chapter splits every field on the line into a shape that lives in the cross-section and a scalar that lives along it,

$$
\hat E_x=e_x(x,y)\,\hat V(z,\omega),\qquad
\hat H_y=h_y(x,y)\,\hat I(z,\omega),
$$

and likewise for $\hat E_y$ and $\hat H_x$. The shapes $e$ and $h$ are the same at every $z$. The scalars $\hat V$ and $\hat I$ are what every plot in this part draws, so the two travelling quantities of the next two tasks are amplitudes riding on one fixed pattern. For two rods that pattern is $e=-\nabla\phi$ with $\phi$ a solution of {eq}`eq:em-tline-laplace`, and two line charges at $x=\pm b$ give it exactly, with $b=\sqrt{(d/2)^2-a^2}$ putting each rod surface on an equipotential. The normalisation $\int(e_xh_y-e_yh_x)\,\mathrm{d}S=1$ then fixes $Z_0$, and nothing else does.

```{code-cell} ipython3
d_wire, a_wire, L_probe, Z_s = 0.03, 0.001, 0.30, 50.0    # [m], [m], [m], [ohm]
G_geom = np.log(d_wire/a_wire)/np.pi                      # ln(d/a)/pi, dimensionless
er_soil, sigma_soil = 6.0, 2e-3                           # the chapter's example soil

# --- given: the static cross-section, and Z_0 read off it ------------------
def e_shape(X, Y, dd, aa):
    """phi [-] and e = -grad(phi) [1/m] for two rods of radius aa, dd apart."""
    b = np.sqrt((dd/2)**2 - aa**2)             # the line charges sit inside the rods
    K = np.arccosh(dd/(2*aa))                  # fixes phi to +-1/2 on the two rods
    rp2 = (X - b)**2 + Y**2                    # squared distance to the charge at +b
    rm2 = (X + b)**2 + Y**2                    # squared distance to the charge at -b
    phi = np.log(rm2/rp2)/(4*K)
    ex = -((X + b)/rm2 - (X - b)/rp2)/(2*K)
    ey = -(Y/rm2 - Y/rp2)/(2*K)
    return phi, ex, ey

def normalisation(dd, aa, nth=720):
    """int |e|^2 dS over the cross-section, as the flux leaving one rod.

    |e| is largest right at the rod surfaces, which a square grid cuts badly,
    so the area integral is taken in the form the divergence theorem gives it:
    the charge per unit length on one rod, which is C'/eps.
    """
    th = (np.arange(nth) + 0.5)*2*np.pi/nth
    _, ex, ey = e_shape(dd/2 + aa*np.cos(th), aa*np.sin(th), dd, aa)
    return np.sum(ex*np.cos(th) + ey*np.sin(th))*aa*2*np.pi/nth

xg = np.linspace(-0.035, 0.035, 221)
Xg, Yg = np.meshgrid(xg, xg, indexing="ij")
seps = np.array([0.012, 0.020, 0.030, 0.060])             # rod separations d [m]

phis, exs, eys, emags = [], [], [], []
for dd in seps:
    phi, ex, ey = e_shape(Xg, Yg, dd, a_wire)
    metal = (np.hypot(Xg - dd/2, Yg) < a_wire) | (np.hypot(Xg + dd/2, Yg) < a_wire)
    phis.append(np.where(metal, np.sign(Xg)*0.5, phi))    # each rod is an equipotential
    exs.append(np.where(metal, np.nan, ex))                # no arrows inside the metal
    eys.append(np.where(metal, np.nan, ey))
    emags.append(np.where(metal, 0.0, np.hypot(ex, ey)))   # no field inside the metal

fw.show_map(xg, xg, np.array(emags), seps*1e3, value_name="separation d", unit=" mm",
            value_fmt="{:.0f}", arrows=(np.array(exs), np.array(eys)), arrow_every=14,
            log_c=True, log_floor=3e-3, x_label="x [m]", y_label="y [m]",
            c_label="log10 |e|, scaled to its largest value",
            title="Where the probe is sensitive. Arrows along e, the rods are the two dark discs")

eta_soil = np.sqrt(mu_0/(er_soil*epsilon_0))
print(f"{'d [mm]':>8}{'int |e|^2 dS':>15}{'Z_0 from the field':>22}{'Z_0 from ln(d/a)/pi':>23}")
for dd in seps:
    N = normalisation(dd, a_wire)
    print(f"{dd*1e3:>8.0f}{N:>15.4f}{eta_soil/N:>18.1f} ohm"
          f"{eta_soil*np.log(dd/a_wire)/np.pi:>19.1f} ohm")

# one pattern, two fields: h is e turned through 90 degrees
hx, hy = -eys[2], exs[2]
fw.show_map(xg, xg, np.array([phis[2], phis[2]]),
            ["electric, across the gap", "magnetic, around the rods"],
            value_name="field", value_fmt=lambda s: s, arrow_every=14,
            arrows=(np.array([exs[2], hx]), np.array([eys[2], hy])),
            zmin=-0.12, zmax=0.12, x_label="x [m]", y_label="y [m]",
            c_label="potential phi [-], colour clipped at +-0.12",
            title="d = 30 mm. Each rod is an equipotential, and h is e turned by 90 degrees")

fw.check_scalar("Z_0 computed from the field, against sqrt(mu/eps) ln(d/a)/pi",
                eta_soil/normalisation(d_wire, a_wire), eta_soil*G_geom,
                rtol=0.01, unit=" ohm")
```

The field is strongest in the gap and falls away as a dipole outside it, which is why the probe reads the soil between the rods and little else. Taking the separation from 12 to 60 mm raises $Z_0$ from 121 to 200 Ω and takes the sensed volume with it. The last column is the thin-wire approximation of the third: $\ln(d/a)$ stands in for $\mathrm{arccosh}(d/2a)$, which costs 0.3 % at $d=12$ mm and nothing measurable at 30 mm.

### Task 5 — build the line

**Predict** before running. A shorted line is a dead short at zero frequency. As the frequency rises, at what length in wavelengths does the generator stop seeing a short and start seeing an open circuit? And what does a matched line look like from the input, at every frequency at once?

```{code-cell} ipython3
# Task 5 -- two blanks. Both are one line, straight from the two formulas above.
def gamma(w, er, sigma):
    """Propagation constant of the filled line [1/m]. w is omega, not frequency."""
    return ___

def Z0(w, er, sigma):
    """Characteristic impedance of the rod pair [ohm]."""
    return ___

# --- given: the three calibration loads of the chapter, across frequency ----
f = np.logspace(6, 9.6, 600)                              # 1 MHz to 4 GHz
g, z0 = gamma(2*np.pi*f, er_soil, sigma_soil), Z0(2*np.pi*f, er_soil, sigma_soil)

loads = {"short circuit, $r_L=-1$": z0*np.tanh(g*L_probe),
         "open circuit, $r_L=+1$":  z0/np.tanh(g*L_probe),
         "matched, $r_L=0$":        z0}
fw.show_records(f/1e6, {k: np.log10(np.abs(v)) for k, v in loads.items()},
                t_label="frequency [MHz]", y_label=r"$\log_{10}|Z_{in}|$  [ohm]", log_t=True,
                title="The three loads a TDR is calibrated against")

print(f"Z_0 at 1 GHz        = {Z0(2*np.pi*1e9, er_soil, sigma_soil).real:7.1f} ohm")
print(f"wave speed on line  = {2*np.pi*1e9/gamma(2*np.pi*1e9, er_soil, sigma_soil).imag/1e8:7.3f} x 1e8 m/s")
print(f"one round trip      = {2*L_probe*np.sqrt(er_soil)/c*1e9:7.3f} ns")

fw.check_scalar("Z_0 at 1 GHz, against sqrt(mu/eps) x ln(d/a)/pi",
                Z0(2*np.pi*1e9, er_soil, sigma_soil).real,
                np.sqrt(mu_0/(er_soil*epsilon_0))*G_geom, rtol=0.01, unit=" ohm")
fw.check_scalar("the speed read off gamma at 1 GHz, against c/sqrt(er)",
                2*np.pi*1e9/gamma(2*np.pi*1e9, er_soil, sigma_soil).imag,
                c/np.sqrt(er_soil), rtol=0.01, unit=" m/s")
```

:::{admonition} Solution — Task 5
:class: dropdown

```python
def gamma(w, er, sigma):
    return np.sqrt(1j*w*mu_0*(sigma + 1j*w*er*epsilon_0))        # eq:em-tline-gamma

def Z0(w, er, sigma):
    return np.sqrt(1j*w*mu_0/(sigma + 1j*w*er*epsilon_0))*G_geom  # eq:em-tline-z0-wires
```

`np.sqrt` of a complex argument returns the root with a non-negative real part, which is exactly the condition $\Re(\gamma)\ge0$ the chapter imposes. Nothing else selects it for you.
:::

### What the staircase is a slice of

Task 5 read the line in the frequency domain. The instrument works in time, and in time the two scalars of the cross-section become two travelling waves. The cell below sums the same bounces as {eq}`eq:em-tline-transient` but keeps $z$ as well as $t$,

$$
V(z,t)=V_0\sum_{m=0}^{\infty}(r_sr_L)^m\left[
e^{-\alpha(2mL+z)}u\!\left(t-\frac{2mL+z}{c_{\text{line}}}\right)
+r_L\,e^{-\alpha(2(m+1)L-z)}u\!\left(t-\frac{2(m+1)L-z}{c_{\text{line}}}\right)\right],
$$

with $V_0=Z_0/(Z_0+Z_s)$, $\alpha=\tfrac12\sqrt{\mu/\epsilon}\,\sigma$ and $u$ the unit step. The first term in the bracket is the wave going out, the second the one coming back. The current carries the same two terms with a minus sign between them, $I=(V^+-V^-)/Z_0$, because a wave travelling towards $-z$ carries its current backwards.

Set $z=0$ and this is the staircase Task 6 inverts. Every other $z$ is a measurement no TDR can make, because the only place it can put its voltmeter is the generator.

```{code-cell} ipython3
# --- given: the same bounces, along the whole line this time ---------------
alpha = 0.5*np.sqrt(mu_0/(er_soil*epsilon_0))*sigma_soil   # [1/m], eq:em-tline-gamma-approx
Z0_line = np.sqrt(mu_0/(er_soil*epsilon_0))*G_geom         # the sigma -> 0 limit of your Z0
c_line = c/np.sqrt(er_soil)
r_s, r_L = (Z_s - Z0_line)/(Z_s + Z0_line), 1.0            # open far end, so r_L = +1
V0 = Z0_line/(Z0_line + Z_s)

z_line = np.linspace(0, L_probe, 161)
t_line = np.linspace(-1e-9, 28e-9, 120)
Tg, Zl = np.meshgrid(t_line, z_line, indexing="ij")

Vzt = np.zeros_like(Tg)
Izt = np.zeros_like(Tg)
for m in range(30):
    out = 2*m*L_probe + Zl                                 # distance travelled, going out
    back = (2*m + 2)*L_probe - Zl                          # and the same bounce coming back
    Vp = V0*(r_s*r_L)**m*np.exp(-alpha*out)*np.where(Tg >= out/c_line, 1.0, 0.0)
    Vm = V0*r_L*(r_s*r_L)**m*np.exp(-alpha*back)*np.where(Tg >= back/c_line, 1.0, 0.0)
    Vzt = Vzt + Vp + Vm
    Izt = Izt + (Vp - Vm)/Z0_line

fw.show_profiles(z_line, {"V(z,t)  [V]": Vzt, "Z0 I(z,t)  [V]": Izt*Z0_line}, t_line*1e9,
                 value_name="t", unit=" ns", value_fmt="{:.1f}",
                 xlabel="distance along the probe z [m]", ylabel="[V]",
                 title="One step, bouncing between the generator and the open end. Press play")

fw.show_records(t_line*1e9, {"$z=0$, at the generator": Vzt[:, 0],
                             "$z=L/2$": Vzt[:, len(z_line)//2],
                             "$z=L$, the open end": Vzt[:, -1]},
                t_label="time after the step [ns]", y_label="voltage [V]", log_t=False,
                title="The same wave, recorded at three places along the line")

print(f"first level at the generator      = {V0:7.4f} V")
print(f"peak voltage at the open end      = {Vzt[:, -1].max():7.4f} V"
      f"   (2 V_0 exp(-alpha L) = {2*V0*np.exp(-alpha*L_probe):.4f} V)")
print(f"largest current at the open end   = {np.abs(Izt[:, -1]).max():7.4f} A")
```

The open end holds the current at exactly zero at every instant, and pays for it by doubling the voltage, to 1.47 V against a 1 V source. The reflection from the generator is negative because 50 Ω against 167 Ω makes $r_s=-0.54$, which is what alternates the risers. The $z=0$ record is the only one of the three a TDR ever sees, and it is the trace Task 6 takes apart.

### Task 6 — read the soil off the staircase

The staircase is built for you from the transient series. Your job is the inversion: run it backwards and recover the soil that produced it.

Three measurements live in three different places on one trace. The **tread width** is a two-way travel time, so it gives $\epsilon_r$. The **riser ratio** is the attenuation of one round trip, so with $\epsilon_r$ already known it gives $\sigma$. The **first level** is $Z_0/(Z_0+Z_s)$, which is a third, independent route to $\epsilon_r$.

**Predict** before running. If the soil wets, do the treads get wider or narrower? If it turns saline, which of the two changes, and which stays put?

```{code-cell} ipython3
# --- given: the staircase of eq:em-tline-transient, for a unit step ---------
def staircase(t, er, sigma, L=L_probe, Zs=Z_s, rL=1.0, nmax=40):
    """V(z=0,t) measured at the input of an open-ended probe [V]."""
    eta = np.sqrt(mu_0/(er*epsilon_0))                     # intrinsic impedance of the soil
    z0, c_line = eta*G_geom, c/np.sqrt(er)
    rs, T, dec = (Zs - z0)/(Zs + z0), 2*L/c_line, np.exp(-eta*sigma*L)
    v = np.where(t >= 0, 1.0, 0.0)
    for m in range(nmax):                                  # one term per round trip
        v = v + (1 + rs)*rL*(rs*rL)**m*dec**(m + 1)*np.where(t >= (m + 1)*T, 1.0, 0.0)
    return z0/(z0 + Zs)*v

def read_treads(t, v):
    """What an instrument picks off the trace: the time and size of each riser."""
    j = np.flatnonzero(np.abs(np.diff(v)) > 1e-9) + 1
    return t[j], v[j] - v[j - 1]

def source_reflection(er, L=L_probe, Zs=Z_s):
    """r_s, which the instrument knows: Z_s is its own, Z_0 follows from er."""
    z0 = np.sqrt(mu_0/(er*epsilon_0))*G_geom
    return (Zs - z0)/(Zs + z0)

def topp(er):
    """Topp's 1980 calibration: volumetric water content from permittivity [-]."""
    return -5.3e-2 + 2.92e-2*er - 5.5e-4*er**2 + 4.3e-6*er**3

# Task 6 -- two blanks.
def permittivity_from_tread(T_round, L):
    """Relative permittivity from the width of one tread [-]. One tread is 2L/c_line."""
    return ___

def conductivity_from_ratio(ratio, er, L, rs, rL):
    """Conductivity [S/m] from the ratio of two successive risers. That ratio is
    r_s*r_L*exp(-sqrt(mu/eps)*sigma*L), and everything but sigma is already known."""
    return ___

# --- given: four soils, and what the instrument makes of each one -----------
t = np.linspace(-1e-9, 60e-9, 200001)
soils = {"dry sand":       (4.0,  0.002),
         "moist loam":     (9.0,  0.005),
         "wet loam":       (16.0, 0.010),
         "saturated clay": (25.0, 0.020)}

traces = {name: staircase(t, er_t, sg_t) for name, (er_t, sg_t) in soils.items()}
fw.show_records(t*1e9, traces, t_label="time after the step [ns]", log_t=False,
                y_label="voltage at the input [V]",
                title="One step, four soils. Wider treads mean wetter ground")

print(f"{'soil':<16}{'tread [ns]':>11}{'er read':>9}{'er true':>9}"
      f"{'sigma read':>12}{'sigma true':>12}{'water [-]':>11}")
for name, (er_t, sg_t) in soils.items():
    t_jump, riser = read_treads(t, traces[name])
    er_read = permittivity_from_tread(t_jump[1] - t_jump[0], L_probe)
    sg_read = conductivity_from_ratio(riser[2]/riser[1], er_read, L_probe,
                                      source_reflection(er_read), 1.0)
    print(f"{name:<16}{(t_jump[1] - t_jump[0])*1e9:>11.3f}{er_read:>9.2f}{er_t:>9.1f}"
          f"{sg_read:>12.4f}{sg_t:>12.4f}{topp(er_read):>11.3f}")

_t, _r = read_treads(t, traces["wet loam"])
_er = permittivity_from_tread(_t[1] - _t[0], L_probe)
fw.check_scalar("the permittivity you read back, against the soil that made the trace",
                _er, 16.0, rtol=0.01)
fw.check_scalar("the conductivity you read back, against the soil that made the trace",
                conductivity_from_ratio(_r[2]/_r[1], _er, L_probe,
                                        source_reflection(_er), 1.0),
                0.010, rtol=0.01, unit=" S/m")
```

Now find out where the staircase stops being true. Every step of its derivation assumed $\omega\epsilon\gg\sigma$, which let the impedances stay real and each bounce keep its shape. The cell below drops that assumption and solves the same line exactly, with $Z_{\mathrm{in}}=Z_0\coth(\gamma L)$ and your own `gamma` and `Z0`.

```{code-cell} ipython3
# --- given: the same probe with no approximation at all --------------------
def tdr_exact(er, sigma, nt=1 << 16, dt=2e-12, t0=2e-9, L=L_probe, Zs=Z_s):
    """Z_in = Z_0 coth(gamma L), driven by a step. Returns (t - t0, V) [s], [V]."""
    w = 2*np.pi*np.fft.rfftfreq(nt, dt)
    with np.errstate(divide="ignore", invalid="ignore"):
        Zin = Z0(w, er, sigma)/np.tanh(gamma(w, er, sigma)*L)
    Zin[0] = G_geom/(sigma*L)                              # at DC the line is a resistor
    tt = np.arange(nt)*dt
    step = 0.5*(1 + np.tanh((tt - t0)/(5*dt)))             # a step with a 10 ps edge
    dv = np.fft.irfft(np.fft.rfft(np.gradient(step, dt))*(Zin/(Zin + Zs)), nt)
    return tt - t0, np.cumsum(dv)*dt

for sigma_try in (0.002, 0.020, 0.100):
    t_e, v_e = tdr_exact(er_soil, sigma_try)
    m = (t_e >= -1e-9) & (t_e <= 40e-9)
    fw.show_records(t_e[m]*1e9, {"staircase of the series": staircase(t_e[m], er_soil, sigma_try),
                                 "exact, $Z_0\\coth(\\gamma L)$": v_e[m]},
                    t_label="time after the step [ns]", y_label="voltage at the input [V]",
                    log_t=False, title=f"$\\epsilon_r$ = {er_soil:g}, $\\sigma$ = {sigma_try:g} S/m."
                                       f"  Loss tangent at 500 MHz: "
                                       f"{sigma_try/(2*np.pi*500e6*er_soil*epsilon_0):.3f}")
```

:::{admonition} Solution — Task 6
:class: dropdown

```python
def permittivity_from_tread(T_round, L):
    return (c*T_round/(2*L))**2         # one tread is 2L/c_line with c_line = c/sqrt(er)

def conductivity_from_ratio(ratio, er, L, rs, rL):
    decay = ratio/(rs*rL)               # strip the two reflections off the ratio
    return -np.log(decay)*np.sqrt(er*epsilon_0/mu_0)/L
```

The second one is the first-order perturbation $\gamma\approx j\omega/c+\tfrac12\sqrt{\mu/\epsilon}\,\sigma$ read backwards. Note the order the instrument has to work in: $\epsilon_r$ first, because without it there is no $Z_0$, hence no $r_s$, hence no way to separate the two reflections from the attenuation.
:::

:::{admonition} The same line, read twice, and the price of the approximation
:class: important dropdown

**Both inversions return the soil exactly.** All four rows recover $\epsilon_r$ and $\sigma$ to within 0.1 per cent, because both are exact consequences of the same $\gamma$ and $Z_0$, with the same geometry factor $\ln(d/a)/\pi$ appearing in each. That is the whole idea of a TDR soil probe, and the reason one costs rather less than a laboratory. Water has $\epsilon_r\approx80$ against 3 to 5 for dry minerals, so a few per cent of water by volume moves the tread width measurably, and Topp's calibration is close to the same curve for most mineral soils. Here it runs from 0.055 in the dry sand to 0.400 in the saturated clay.

**The two measurements are independent, and they sit in different parts of the trace.** The treads are a timing; the risers are an amplitude. Salt does not move the treads and water does not set the risers, which is why one probe and one step give two numbers rather than one ambiguous one.

**The staircase is an approximation, and the last cell shows its price.** At $\sigma=0.002$ S/m the loss tangent at 500 MHz is 0.012, the series and the exact solution lie on top of each other, and the treads are flat. At 0.02 S/m the loss tangent is 0.12: the exact trace now sags across each tread, because $Z_0$ has become complex and every bounce is a smeared edge rather than a step. At 0.1 S/m the loss tangent is 0.6, the series predicts a trace that barely moves while the exact one falls to 0.42 V, and the staircase has stopped describing the instrument at all. The chapter says this in one sentence: for $\sigma\ne0$ there is no explicit time-domain description, and what we used instead was the high-frequency limit of one.

That limit is a real design constraint. A TDR for saline soil either raises its frequency, shortens its probe, or gives up the open end and calibrates against a short instead.
:::

---

:::{admonition} What you measured today
:class: seealso

A single boundary does not always transmit. Past $\theta_c=35.3^\circ$ the vertical wavenumber in the sand is imaginary, $|r|=1$ exactly, the field at the boundary reaches twice the incident amplitude, and the time-averaged power crossing the boundary is exactly zero. The field is not gone; it reaches $1/e$ at 0.39 m at $45^\circ$, which is why anything brought inside that distance can collect the power that could not cross on its own.

A second boundary turns one echo into two, and the two-way time measured in periods decides what you see. A quarter-wave crust of sand over clay cancels its own echo, 0.667 down to 0.111, which is a matching layer. A sand lens in clay does the opposite and rings loudest at 0.29 m, forty per cent above a single interface. Both came out of the same four lines of code, with nothing changed but $\epsilon_r$ of the third medium.

A two-conductor line put into the ground reads the ground, and it is the layer of Part 2 again, with the generator and the open end in place of the two interfaces. The tread width gives $\epsilon_r$ and through it the water content, 0.055 in dry sand against 0.400 in saturated clay. The riser ratio gives $\sigma$. Both inversions return the soil that made the trace to better than 0.1 per cent, because the same $\gamma$, $Z_0$ and geometry factor $\ln(d/a)/\pi$ stand behind both. The honest caveat came last: the staircase itself is the $\omega\epsilon\gg\sigma$ limit, and by $\sigma=0.1$ S/m it no longer describes the instrument.
:::

:::{admonition} Run this lab on your own machine
:class: tip

Save <a href="../../_sources/5_electromagnetic_waves/labs/lab4_em_computer_lab.ipynb" download>lab4_em_computer_lab.ipynb</a> and {download}`fwtools.py` into the same folder, then

```bash
pip install jupyterlab numpy scipy matplotlib plotly ipympl
jupyter lab lab4_em_computer_lab.ipynb
```
:::
