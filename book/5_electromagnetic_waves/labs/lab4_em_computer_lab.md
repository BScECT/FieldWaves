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

Five tasks in plain NumPy, fifteen lines to fill in. Every cell is short: the sweeps, grids and figure arguments live in `lab4tools`, and the physics stays here. `fwtools` only draws, and every slider runs in the browser.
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

import importlib
for _p in ("book/5_electromagnetic_waves/labs", "."):
    sys.path.insert(0, _p)
for _m in ("fwtools", "lab4tools"):
    try:
        importlib.import_module(_m)                     # already beside the page?
    except Exception:                                   # missing, or served as an error page
        from pyodide.http import pyfetch
        _r = await pyfetch(_m + ".py")
        pathlib.Path(_m + ".py").write_bytes(await _r.bytes())
        sys.modules.pop(_m, None)
        importlib.invalidate_caches()
        importlib.import_module(_m)
import fwtools as fw
import lab4tools as lab4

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

The first curve the cell draws is the one the activity above already drew for you, for the same pair of media, so you can compare them. It will not catch a wrong root, though: $|r|$ is 1 past the critical angle for either sign, and so is the decay depth. The phase curve flips sign, and the picture two cells below settles it. A field that grows with depth in the sand is the root you were told to reject.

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

sweep = lab4.reflection_sweep(fresnel, theta_c, n1, n2, k0)   # |r| and its phase
```

The picture below is the field itself. Medium 1 holds the incident and the reflected wave together, so it shows a standing pattern across $z$ and a travelling one along $x$. Medium 2 holds whatever is left.

```{code-cell} ipython3
# --- given: a snapshot of Re(E_y), with the incidence angle on the slider ---
lab4.field_snapshot(sweep, kz, n1, lam0)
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

# --- given: where the power goes, and how deep the field reaches -----------
lab4.power_and_depth(sweep, Sz_mean, decay_depth, kz, n1, omega, f0, lam0)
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

# --- given: the layer swept in thickness, then in frequency ----------------
lab4.layer_sweeps(R_layer, r_pair, er_a, er_b, er_c, f_gpr, lam_b)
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

Two results from {doc}`../05_01_normal_incidence` are needed below and are easy to lose: transmitting down and back up costs $t_{12}t_{21}=1-r_{12}^2$, and the same interface seen from inside the layer reflects with the opposite sign, $r_{21}=-r_{12}$.

**Predict** before running. The wavelet has a peak followed by a trough, 3.9 ns apart. At what two-way time do the peak of the top echo and the trough of the inverted bottom echo land on the same instant? What layer thickness is that?

```{code-cell} ipython3
e1, e2, e3 = 25.0, 4.0, 25.0             # a dry sand lens inside wet clay
r12, r23 = r_pair(e1, e2), r_pair(e2, e3)
lam_lens = c/np.sqrt(e2)/f_gpr           # wavelength inside the lens [m]

# Task 4 -- three blanks.
def two_way_time(d, er):
    """Time to cross a layer of thickness d and come back [s]."""
    return ___

def bottom_echo(r12, r23):
    """Amplitude of the first echo from the bottom of the layer, relative to the
    incident wave: down through the top interface, off the bottom, back up again."""
    return ___

# --- given: the source wavelet, a Ricker of peak frequency fc --------------
def ricker(t, fc):
    a = (np.pi*fc*t)**2
    return (1 - 2*a)*np.exp(-a)          # unit peak at t = 0

dt, nt = 0.05e-9, 2048
t_ax = (np.arange(nt) - 400)*dt          # [s]

def trace(d, bounces=60):
    """The whole bounce series in time: top echo, bottom echo, every multiple."""
    tau = two_way_time(d, e2)
    g = r12*ricker(t_ax, f_gpr)                      # the echo from the top
    amp = bottom_echo(r12, r23)                      # the echo from the bottom
    for n in range(1, bounces):                      # and every internal multiple
        g = g + amp*ricker(t_ax - n*tau, f_gpr)
        amp = ___                                    # one more round trip inside the layer
    return g

# --- given: the lens swept in thickness, and the tuning curve --------------
lab4.lens_tuning(trace, ricker, R_layer, t_ax, nt, dt, f_gpr, e1, e2, e3, lam_lens)
```

:::{admonition} Solution — Task 4
:class: dropdown

```python
def two_way_time(d, er):
    return 2*d*np.sqrt(er)/c            # down and back, at speed c/sqrt(er)

def bottom_echo(r12, r23):
    return (1 - r12**2)*r23             # transmitted down, reflected, transmitted up

def trace(d, bounces=60):
    tau = two_way_time(d, e2)
    g = r12*ricker(t_ax, f_gpr)
    amp = bottom_echo(r12, r23)
    for n in range(1, bounces):
        g = g + amp*ricker(t_ax - n*tau, f_gpr)
        amp = amp*(-r12)*r23            # down, off the top from inside, off the bottom
    return g
```

$(1-r_{12}^2)$ is $t_{12}t_{21}$ written out, since $t_{12}=1+r_{12}$, $t_{21}=1-r_{12}$.
:::

:::{admonition} One number decides everything: the two-way time in periods
:class: important dropdown

The sand crust first. Both its interfaces reflect negative, so a quarter-wave crust delays the second echo by half a period and the two cancel: $|R|$ falls from **0.667 to 0.111**, and the same layer at half a wavelength returns the full 0.667 again. That is an antireflection coating, and it is why a radome, a lens coating and a quarter-wave matching layer are one piece of physics. In the frequency sweep the notch repeats, which is the frequency response that lets a wideband radar measure a layer it cannot resolve in time.

The lens is the opposite case. Its two interfaces reflect with opposite signs, so a thin lens cancels itself: the swing falls off linearly with thickness and reaches zero at $d=0$, against 0.778 for a single thick interface. The thinnest lens in the sweep, 5 mm, already returns only **0.043**. Grow it and the echoes pull apart, and at $d=0.290$ m the trough of one lands on the peak of the other: the swing reaches **1.10**, forty per cent larger than a single interface. That is the tuning thickness, and it is why a thin bed can look brighter than a thick one on a radar or a seismic section.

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

The same probe in motion, before any of it becomes code.

```{video} figures/transmission_line.mp4
:width: 90%
```

Four scenes, about a minute. First the field pattern in the cross-section, $\boldsymbol{E}$ across the gap and $\boldsymbol{H}$ around each rod, the shape that $\ln(d/a)/\pi$ comes from. Then the step travelling down the rods, with $V(z,t)$ and $Z_0I(z,t)$ drawn underneath one on top of the other, because the line holds them at the fixed ratio $V/I=Z_0$. Then the open end, where the returning wave cancels the current and doubles the voltage. Last the staircase building itself at the generator, one tread per round trip.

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

# --- given: the static cross-section, and Z_0 read off its field -----------
lab4.cross_section(d_wire, a_wire, er_soil, G_geom)
```

The field is strongest in the gap and falls away as a dipole outside it, which is why the probe reads the soil between the rods and little else. Taking the separation from 12 to 60 mm raises $Z_0$ from 121 to 200 Ω and takes the sensed volume with it. The last column is the thin-wire approximation of the third: $\ln(d/a)$ stands in for $\mathrm{arccosh}(d/2a)$, which costs 0.3 % at $d=12$ mm and nothing measurable at 30 mm.

### Task 5 — the probe, and the soil it reads

Everything the soil does enters through $\gamma$ and $Z_0$, everything the probe does enters through $\ln(d/a)/\pi$, and the instrument knows its own $Z_s$. Build those three and the rest of this part is reading a trace.

**Predict** before running. A wetter soil has a larger $\epsilon_r$. Does that make $Z_0$ larger or smaller, and does it make the round trip longer or shorter?

```{code-cell} ipython3
# Task 5 -- six blanks in all, three of them here.
def gamma(w, er, sigma):
    """Propagation constant of the filled line [1/m]. w is omega, not frequency."""
    return ___                                             # eq:em-tline-gamma

def Z0(w, er, sigma):
    """Characteristic impedance of the rod pair [ohm]."""
    return ___                                             # eq:em-tline-z0-wires

def source_reflection(er, L=L_probe, Zs=Z_s):
    """r_s at the generator. Z_s is the instrument's own, Z_0 follows from er."""
    z0 = np.sqrt(mu_0/(er*epsilon_0))*G_geom               # the sigma -> 0 limit of Z0
    return ___                                             # eq:em-tline-rl, with Z_s

# --- given: your three parameters, printed and checked ---------------------
lab4.line_report(gamma, Z0, source_reflection, er_soil, sigma_soil, G_geom, L_probe)

# --- given: eq:em-tline-transient as code, driven by a unit step -----------
def staircase(t, er, sigma, L=L_probe, Zs=Z_s, rL=1.0, nmax=40):
    """V(z=0,t) measured at the input of an open-ended probe [V]."""
    eta = np.sqrt(mu_0/(er*epsilon_0))                     # intrinsic impedance of the soil
    z0, c_line = eta*G_geom, c/np.sqrt(er)
    rs, T, dec = (Zs - z0)/(Zs + z0), 2*L/c_line, np.exp(-eta*sigma*L)
    v = np.where(t >= 0, 1.0, 0.0)
    for m in range(nmax):                                  # one term per round trip
        v = v + (1 + rs)*rL*(rs*rL)**m*dec**(m + 1)*np.where(t >= (m + 1)*T, 1.0, 0.0)
    return z0/(z0 + Zs)*v
```

:::{admonition} Solution — the three line parameters
:class: dropdown

```python
def gamma(w, er, sigma):
    return np.sqrt(1j*w*mu_0*(sigma + 1j*w*er*epsilon_0))        # eq:em-tline-gamma

def Z0(w, er, sigma):
    return np.sqrt(1j*w*mu_0/(sigma + 1j*w*er*epsilon_0))*G_geom  # eq:em-tline-z0-wires

def source_reflection(er, L=L_probe, Zs=Z_s):
    z0 = np.sqrt(mu_0/(er*epsilon_0))*G_geom
    return (Zs - z0)/(Zs + z0)
```

`np.sqrt` of a complex argument returns the root with a non-negative real part, which is exactly the condition $\Re(\gamma)\ge0$ the chapter imposes. Nothing else selects it for you.
:::

#### What the staircase is a slice of

The instrument works in time, and in time the two scalars of the cross-section become two travelling waves. The cell below sums the same bounces as {eq}`eq:em-tline-transient` but keeps $z$ as well as $t$,

$$
V(z,t)=V_0\sum_{m=0}^{\infty}(r_sr_L)^m\left[
e^{-\alpha(2mL+z)}u\!\left(t-\frac{2mL+z}{c_{\text{line}}}\right)
+r_L\,e^{-\alpha(2(m+1)L-z)}u\!\left(t-\frac{2(m+1)L-z}{c_{\text{line}}}\right)\right],
$$

with $V_0=Z_0/(Z_0+Z_s)$, $\alpha=\tfrac12\sqrt{\mu/\epsilon}\,\sigma$ and $u$ the unit step. The first term in the bracket is the wave going out, the second the one coming back. The current carries the same two terms with a minus sign between them, $I=(V^+-V^-)/Z_0$, because a wave travelling towards $-z$ carries its current backwards.

Set $z=0$ and this is the staircase you are about to invert. Every other $z$ is a measurement no TDR can make, because the only place it can put its voltmeter is the generator.

```{code-cell} ipython3
# --- given: the same bounces, along the whole line this time ---------------
lab4.travelling_step(source_reflection, er_soil, sigma_soil, G_geom, L_probe, Z_s)
```

The open end holds the current at exactly zero at every instant, and pays for it by doubling the voltage, to 1.47 V against a 1 V source. The reflection from the generator is negative because 50 Ω against 167 Ω makes $r_s=-0.54$, which is what alternates the risers. The $z=0$ record is the only one of the three a TDR ever sees, and it is the one you now take apart.

#### Reading the soil back off the trace

Three measurements live in three different places on one trace. The **tread width** is a two-way travel time, so it gives $\epsilon_r$. The **riser ratio** is the attenuation of one round trip, so with $\epsilon_r$ already known it gives $\sigma$. The **first level** is $Z_0/(Z_0+Z_s)$, which is a third, independent route to $\epsilon_r$.

**Predict** before running. If the soil wets, do the treads get wider or narrower? If it turns saline, which of the two changes, and which stays put?

```{code-cell} ipython3
# Task 5 -- two more blanks.
def permittivity_from_tread(T_round, L):
    """Relative permittivity from the width of one tread [-]. One tread is 2L/c_line."""
    return ___

def conductivity_from_ratio(ratio, er, L, rs, rL):
    """Conductivity [S/m] from the ratio of two successive risers. That ratio is
    r_s*r_L*exp(-sqrt(mu/eps)*sigma*L), and everything but sigma is already known."""
    return ___

# --- given: four soils, and what the instrument makes of each one ----------
lab4.soil_table(staircase, permittivity_from_tread, conductivity_from_ratio,
                source_reflection, L_probe)
```

:::{admonition} Solution — the inversion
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

Now find out where the staircase stops being true. Every step of its derivation assumed $\omega\epsilon\gg\sigma$, which let the impedances stay real and each bounce keep its shape. The cell below drops that assumption and drives your `Z_in_open` with a step.

```{code-cell} ipython3
# Task 5 -- the last blank.
def Z_in_open(w, er, sigma, L=L_probe):
    """Input impedance of the open-ended line, with no approximation at all [ohm].
    Use your own gamma and Z0, and note that coth is 1/tanh."""
    return ___                                             # eq:em-tline-zin, with r_L = +1

# --- given: the same probe with no approximation at all --------------------
lab4.exact_vs_series(Z_in_open, staircase, er_soil, G_geom, L_probe, Z_s)
```

:::{admonition} Solution — the exact input impedance
:class: dropdown

```python
def Z_in_open(w, er, sigma, L=L_probe):
    return Z0(w, er, sigma)/np.tanh(gamma(w, er, sigma)*L)
```

An open end is $r_L=+1$, and {eq}`eq:em-tline-zin` with that value is $Z_0\coth(\gamma L)$. Everything in it is yours: no approximation is made anywhere.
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

Save <a href="../../_sources/5_electromagnetic_waves/labs/lab4_em_computer_lab.ipynb" download>lab4_em_computer_lab.ipynb</a> and both helpers, {download}`fwtools.py` and {download}`lab4tools.py`, into the same folder, then

```bash
pip install jupyterlab numpy scipy matplotlib plotly ipympl
jupyter lab lab4_em_computer_lab.ipynb
```
:::
