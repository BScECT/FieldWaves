# Transmission line

Electromagnetic wave fields can be used to transport energy between two points using **transmission lines**. The most common examples are the coaxial cable and a pair of parallel wires. Their specific use in the earth sciences is in reflection and transmission mode, to characterise soil or rock samples in terms of their electromagnetic properties. The coaxial cable is used in a controlled laboratory environment, where reflection and transmission can be measured from two sides and both electric and magnetic properties can be obtained for each frequency. A pair of parallel wires is used in the **time domain reflectometry** (TDR) method, which finds the in-situ electrical properties of soils and derives from them quantities such as the soil moisture content.

Here we limit ourselves to the two-wire one-dimensional transmission line, which carries so-called **transverse electromagnetic** (TEM) waves. We discuss a *uniform* line: its cross-section is constant along the line, and its conductive parts are perfect electric conductors, in the sense that they are electrically impenetrable. The first section is general and holds for any type of one-dimensional transmission line. The two sections that follow are specific to the two-wire line used in TDR measurements.

{doc}`02_03_transmission_lines` reached the telegrapher's equations for one particular line, the parallel-plate line, by integrating $E_x$ across the gap and $H_y$ across the width. This chapter asks the question in the opposite order. Given a cross-section of *any* shape, under what conditions does a TEM wave exist at all, and what fixes its characteristic impedance $Z_0$?

```{admonition} Notation in this chapter
:class: note

Frequency-domain quantities carry a hat, so $\hat V(z,\omega)$ is the phasor and $V(z,t)$ the transient it transforms to. We keep the book's $e^{j\omega t}$ convention and write $\partial_x$ for $\partial/\partial x$. The propagation factor is written $e^{-\gamma z}$ rather than $e^{-jkz}$; the two are the same object, since

$$
\gamma=jk=\alpha+j\beta ,
$$

with $\alpha$ the attenuation constant and $\beta$ the phase constant of {doc}`04_02_lossy_dielectrics`. Using $\gamma$ keeps the decaying solution visibly decaying in a lossy line.
```

## TEM waves

We begin with the six Maxwell equations in the frequency domain,

$$
\begin{aligned}
-\partial_y\hat H_z+\partial_z\hat H_y+(\sigma+j\omega\epsilon)\hat E_x&=0,\\
-\partial_z\hat H_x+\partial_x\hat H_z+(\sigma+j\omega\epsilon)\hat E_y&=0,\\
-\partial_x\hat H_y+\partial_y\hat H_x+(\sigma+j\omega\epsilon)\hat E_z&=0,
\end{aligned}
$$ (eq:em-tline-maxwell-e)

$$
\begin{aligned}
\partial_y\hat E_z-\partial_z\hat E_y+j\omega\mu\hat H_x&=0,\\
\partial_z\hat E_x-\partial_x\hat E_z+j\omega\mu\hat H_y&=0,\\
\partial_x\hat E_y-\partial_y\hat E_x+j\omega\mu\hat H_z&=0.
\end{aligned}
$$ (eq:em-tline-maxwell-h)

At the boundaries of the perfect conductors, $\mathcal{C}$, these equations are supplemented with the boundary condition that the tangential components of the electric field vanish. Let $\vec\tau=(\tau_x,\tau_y,0)$ be the unit tangent vector along the boundary of the conductors. The boundary condition is then

$$
\vec\tau\cdot\hat{\vec E}=0 \quad\text{on } \mathcal{C}.
$$ (eq:em-tline-pec)

Let the line allow for propagation of TEM waves in the $\hat z$ direction. A **TEM wave** is a one-dimensional wave whose electric and magnetic fields have no vector component in the direction of propagation, hence $\hat E_z=0$ and $\hat H_z=0$. We look for a solution by separation of variables, giving each field a vector part that depends on the coordinates of the $(x,y)$ plane and a scalar part that depends on $z$ and $\omega$:

$$
\begin{aligned}
\hat E_x&=e_x(x,y)\,\hat V(z,\omega), &\qquad \hat H_x&=h_x(x,y)\,\hat I(z,\omega),\\
\hat E_y&=e_y(x,y)\,\hat V(z,\omega), &\qquad \hat H_y&=h_y(x,y)\,\hat I(z,\omega),\\
\hat E_z&=0, & \hat H_z&=0.
\end{aligned}
$$ (eq:em-tline-separation)

The transverse vectors $(e_x,e_y,0)$ and $(h_x,h_y,0)$ have real-valued components, depend on $x$ and $y$ only, and carry the unit m$^{-1}$. This means that $\hat V$ has the unit volt (V) and $\hat I$ the unit ampère (A). The transverse vectors are normalised such that

$$
\int_{(x,y)\in\mathcal{S}}\hat z\cdot(\vec e\times\vec h)\,\mathrm{d}S
=\int_{(x,y)\in\mathcal{S}}(e_xh_y-e_yh_x)\,\mathrm{d}S=1,
$$ (eq:em-tline-normint)

where $\mathcal{S}$ is the cross-sectional surface between the conductors. The integrand is the transverse part of the Poynting vector of {doc}`03_02_energy_flow`, so this normalisation states that the whole cross-section carries the power $\hat V\hat I$, as it must if $\hat V$ and $\hat I$ are to be a voltage and a current.

Substituting {eq}`eq:em-tline-separation` in the Maxwell equations gives

$$
\begin{aligned}
h_y\partial_z\hat I+(\sigma+j\omega\epsilon)e_x\hat V&=0,\\
-h_x\partial_z\hat I+(\sigma+j\omega\epsilon)e_y\hat V&=0,\\
(\partial_xh_y-\partial_yh_x)\hat I&=0,
\end{aligned}
$$

$$
\begin{aligned}
-e_y\partial_z\hat V+j\omega\mu h_x\hat I&=0,\\
e_x\partial_z\hat V+j\omega\mu h_y\hat I&=0,\\
(\partial_xe_y-\partial_ye_x)\hat V&=0,
\end{aligned}
$$

together with $(\tau_xe_x+\tau_ye_y)\hat V=0$ on $\mathcal{C}$.

Because these equations have to hold for all $(x,y)\in\mathcal{S}$ and for all $z$, the $z$ dependence and the transverse dependence must separate. The differential equations for $\hat V(z,\omega)$ and $\hat I(z,\omega)$ are

$$
\partial_z\hat I+\gamma Y_0\hat V=0,\qquad
\partial_z\hat V+\gamma Z_0\hat I=0,
$$ (eq:em-tline-telegrapher)

with $Y_0Z_0=1$, and the transverse functions satisfy

$$
\begin{aligned}
-\gamma Y_0h_y+(\sigma+j\omega\epsilon)e_x&=0,\\
\gamma Y_0h_x+(\sigma+j\omega\epsilon)e_y&=0,\\
\partial_xh_y-\partial_yh_x&=0,
\end{aligned}
$$ (eq:em-tline-transverse-e)

$$
\begin{aligned}
\gamma Z_0e_y+j\omega\mu h_x&=0,\\
-\gamma Z_0e_x+j\omega\mu h_y&=0,\\
\partial_xe_y-\partial_ye_x&=0,
\end{aligned}
$$ (eq:em-tline-transverse-h)

with the same boundary condition on $\mathcal{C}$.

Here $\gamma Y_0$ and $\gamma Z_0$ play the role of separation constants. Each pair of transverse equations gives the same ratio of $e$ to $h$ only if the product of the two separation constants takes one particular value. Requiring that $e_x$ and $h_y$ satisfy both of their equations, and likewise $e_y$ and $h_x$, is therefore possible only if

$$
\boxed{\gamma=\sqrt{j\omega\mu(\sigma+j\omega\epsilon)},\qquad \Re(\gamma)\ge0.}
$$ (eq:em-tline-gamma)

The sign choice keeps $e^{-\gamma z}$ decaying rather than growing in the $+z$ direction, which is the same boundedness argument used in {doc}`04_02_lossy_dielectrics`. With $\gamma$ fixed, the magnetic field components follow from the electric ones:

$$
h_x=-\sqrt{\frac{\sigma+j\omega\epsilon}{j\omega\mu}}Z_0\,e_y,\qquad
h_y=\phantom{-}\sqrt{\frac{\sigma+j\omega\epsilon}{j\omega\mu}}Z_0\,e_x.
$$ (eq:em-tline-h-from-e)

Substituting these in $\partial_xh_y-\partial_yh_x=0$ gives

$$
\partial_xe_x+\partial_ye_y=0.
$$ (eq:em-tline-hordive)

The transverse electric field must be divergence-free. The last of {eq}`eq:em-tline-transverse-h` states that it must be curl-free as well. A curl-free field is the gradient of a scalar potential, $\vec e=-\nabla_\perp\phi$, and feeding that into {eq}`eq:em-tline-hordive` turns the two conditions into a single two-dimensional Laplace equation,

$$
\boxed{\partial_x\partial_x\phi+\partial_y\partial_y\phi=0,}
$$ (eq:em-tline-laplace)

with the boundary condition that $\phi$ is constant on $\mathcal{C}$, since each conductor is an equipotential.

A TEM wave therefore exists only if a non-trivial solution of {eq}`eq:em-tline-laplace` with that boundary condition can be found. Once $\phi$ is known, the electric and magnetic fields follow, and solving the normalisation integral {eq}`eq:em-tline-normint` determines the characteristic impedance $Z_0$ of the line. With $Z_0$ and $Y_0$ known, the propagation properties of the line are fully determined.

```{admonition} Why this result is worth the work
:class: question

{eq}`eq:em-tline-laplace` is the electrostatic problem of {doc}`../2_potential_fields/electrostatic_field/poisson_laplace`, in two dimensions, with the conductors as equipotentials. Two consequences follow, and both are used in the field.

1. A single hollow conductor cannot carry a TEM wave. What does the uniqueness of the solution of the Laplace equation say about $\phi$ inside a region bounded by one equipotential? Why does a line therefore need at least two conductors?
2. The same Laplace problem gives the capacitance per unit length $C'$ and the conductance per unit length $G'$ of the cross-section. If the medium filling the line has $\epsilon$ and $\sigma$, what is the ratio $G'/C'$, and why does the geometry cancel out of it?
```

## The two-conductor transmission line

To test soil in the field and retrieve information about its electrical properties in-situ, a three-conductor transmission line is often used. Some models use a two-conductor line, and that is the one described here. The line consists of two perfect conductors of length $L$. At $z=0$ it is excited by a source, and at $z=L$ it is terminated by a load of impedance $Z_L$.

The characteristic impedance is set by the two wires, in the same way as for the parallel-plate line of {doc}`02_03_transmission_lines`. For a wire pair it is

$$
\boxed{Z_0=\sqrt{\frac{j\omega\mu}{\sigma+j\omega\epsilon}}\;\frac{\ln(d/a)}{\pi},}
$$ (eq:em-tline-z0-wires)

where $d$ is the distance between the wires, $a$ is their radius, and the condition $d\gg a$ applies. The square root is the intrinsic impedance of the medium between the wires, and $\ln(d/a)/\pi$ is the dimensionless **geometry factor** of the cross-section, the solution of the Laplace problem above. Everything the soil does enters through the first factor, and everything the probe does through the second.

The voltage difference between the conductors is $\hat V(z,\omega)$ and the current through a conductor is $\hat I(z,\omega)$. Both describe the wave travelling along the conductors. A wave launched at $z=0$ travels as $e^{-\gamma z}$, reflects at $z=L$ with a coefficient $r_L$ that depends on the load, and returns, so that at a position $z$ the returning wave has travelled $L+(L-z)=2L-z$ in total:

$$
\hat V(z,\omega)=\hat v^+(\omega)\left\{e^{-\gamma z}+r_L\,e^{\gamma(z-2L)}\right\}.
$$ (eq:em-tline-hV)

The current follows from the second telegrapher's equation in {eq}`eq:em-tline-telegrapher`. The backward wave carries its current in the opposite direction, which is where the minus sign comes from:

$$
\hat I(z,\omega)=Y_0\,\hat v^+(\omega)\left\{e^{-\gamma z}-r_L\,e^{\gamma(z-2L)}\right\}.
$$ (eq:em-tline-hI)

At $z=0$ we define the **input impedance** as the ratio the source sees when it looks into the line,

$$
Z_{\mathrm{in}}=\frac{\hat V(z=0,\omega)}{\hat I(z=0,\omega)}
=Z_0\,\frac{1+r_Le^{-2\gamma L}}{1-r_Le^{-2\gamma L}}.
$$ (eq:em-tline-zin)

The reflection coefficient is determined by $Z_L$ through the condition $\hat V(z=L,\omega)=Z_L\hat I(z=L,\omega)$. Substituting {eq}`eq:em-tline-hV` and {eq}`eq:em-tline-hI` gives

$$
(1-Z_LY_0)+(1+Z_LY_0)\,r_L=0,
$$

and because $Y_0=1/Z_0$,

$$
\boxed{r_L=\frac{Z_L-Z_0}{Z_L+Z_0}.}
$$ (eq:em-tline-rl)

This is the same formula as the normal-incidence reflection coefficient of {doc}`05_01_normal_incidence`, with impedances in place of intrinsic impedances. From $r_L$ the input impedance in {eq}`eq:em-tline-zin` is now determined. Three standard loads are considered, and all three are useful for calibrating a TDR instrument:

$$
\begin{aligned}
\text{short-circuit load } (Z_L=0):&\qquad r_L=-1, &\quad Z_{\mathrm{in}}&=Z_0\frac{1-e^{-2\gamma L}}{1+e^{-2\gamma L}}=Z_0\tanh(\gamma L),\\
\text{open-circuit load } (Z_L=\infty):&\qquad r_L=+1, &\quad Z_{\mathrm{in}}&=Z_0\frac{1+e^{-2\gamma L}}{1-e^{-2\gamma L}}=Z_0\coth(\gamma L),\\
\text{matched load } (Z_L=Z_0):&\qquad r_L=0, &\quad Z_{\mathrm{in}}&=Z_0 .
\end{aligned}
$$ (eq:em-tline-loads)

The matched load is the one that returns nothing. A line terminated in its own characteristic impedance behaves exactly like a line of infinite length, because the load absorbs the arriving wave on the same terms the line would have carried it onwards. The value of $\hat v^+$ is determined by connecting a source to the line, which is the next step.

```{admonition} Read the three loads physically
:class: question

A line of length $L$ is short-circuited at the far end and is lossless, so $\gamma=j\omega/c_{\text{line}}$ and $Z_{\mathrm{in}}=jZ_0\tan(\omega L/c_{\text{line}})$.

1. At which frequencies does the shorted line look like an open circuit from the input, and at which like a short? Express both in terms of $L$ measured in wavelengths.
2. $Z_{\mathrm{in}}$ is purely imaginary. Where did the energy go, and what does the answer tell you about the time-averaged power flowing into a lossless line that reflects everything? Compare it with the evanescent field of {doc}`05_03_oblique_incidence`, which also carried $|r|=1$ and zero net power across the boundary.
```

## Time domain reflectometry

Time domain reflectometry requires that we evaluate the equations for many frequencies, so that pulses can be modelled in the time domain. The source signal generator has a source impedance, assumed real and therefore a resistance $Z_s$. The generator and the line form a voltage divider, so the voltage difference between the conductors at the feed point is

$$
\hat V(z=0,\omega)=\frac{Z_{\mathrm{in}}}{Z_{\mathrm{in}}+Z_s}\hat V_s(\omega),
$$ (eq:em-tline-divider)

where $\hat V_s$ is the frequency-domain equivalent of the source voltage time signature. Equating this with {eq}`eq:em-tline-hV` at $z=0$ and using {eq}`eq:em-tline-zin` gives the amplitude of the wave actually launched into the line,

$$
\hat v^+=\frac{Z_0}{Z_0+Z_s}\,\hat V_s\,\frac{1}{1-r_sr_Le^{-2\gamma L}},
\qquad
r_s=\frac{Z_s-Z_0}{Z_s+Z_0},
$$ (eq:em-tline-vplus)

where $r_s$ is the reflection coefficient the returning wave meets at the source end. Note that

$$
\frac{Z_0}{Z_0+Z_s}=1-r_s,
$$

which arises because the source is connected directly at the feed point of the line at $z=0$. Using {eq}`eq:em-tline-vplus` in {eq}`eq:em-tline-hV` gives the measured voltage at the input,

$$
\hat V(z=0,\omega)=\frac{Z_0}{Z_0+Z_s}\,\hat V_s\,
\frac{1+r_Le^{-2\gamma L}}{1-r_sr_Le^{-2\gamma L}} .
$$ (eq:em-tline-measured)

The denominator is a geometric series in the round-trip factor $r_sr_Le^{-2\gamma L}$, and expanding it separates the measurement into individual bounces,

$$
\boxed{\hat V(z=0,\omega)=\frac{Z_0}{Z_0+Z_s}\hat V_s
\left(1+(1+r_s)\,r_L\sum_{m=0}^{\infty}(r_sr_L)^m e^{-2(m+1)\gamma L}\right).}
$$ (eq:em-tline-series)

The leading $1$ represents the impedance mismatch between source and line, which is seen immediately and has not travelled anywhere. The $m=0$ term of the series is the primary reflection from the end of the line. Each term with $m>0$ is the $m$-th order multiple reflection, bouncing $m$ extra times between the two ends. This is the same series as the multiple reflections of a layer in {doc}`05_01_normal_incidence`, with $r_s$ and $r_L$ in the roles of the two interface coefficients and $e^{-2\gamma L}$ in the role of the two-way phase.

For a lossy medium with $\sigma\ne0$ there is no explicit time-domain description, because $Z_0$ is then complex and frequency-dependent, so each bounce changes shape as well as size. When the frequencies used are high enough that $\omega\epsilon\gg\sigma$, we may assume that the reflection coefficients are not influenced by the conductivity, and expand the propagation constant as

$$
\gamma\approx\frac{j\omega}{c}+\frac12\sqrt{\frac{\mu}{\epsilon}}\,\sigma,
\qquad c=\frac{1}{\sqrt{\mu\epsilon}} .
$$ (eq:em-tline-gamma-approx)

With these approximations the impedances are all real and constant, and the propagation factor becomes a delay together with a decay. Multiplied with $\hat V_s$ it gives

$$
\begin{aligned}
\hat V_se^{-2(m+1)\gamma L}
&=\hat V_s\exp\!\left(-\sqrt{\tfrac{\mu}{\epsilon}}\,\sigma(m+1)L\right)e^{-2j\omega(m+1)L/c}\\
&\longrightarrow\;\exp\!\left(-\sqrt{\tfrac{\mu}{\epsilon}}\,\sigma(m+1)L\right)V_s\!\left(t-\tfrac{2(m+1)L}{c}\right),
\end{aligned}
$$

and the transient voltage measured at $z=0$ is

$$
\boxed{\begin{aligned}
V(z=0,t)=\frac{Z_0}{Z_0+Z_s}\Bigg[\;&V_s(t)\\
+\;&2\frac{Z_s}{Z_0+Z_s}\,r_L\sum_{m=0}^{\infty}(r_sr_L)^m\,
e^{-\sqrt{\mu/\epsilon}\,\sigma(m+1)L}\,
V_s\!\left(t-\frac{2(m+1)L}{c}\right)\Bigg]
\end{aligned}}
$$ (eq:em-tline-transient)

The two prefactors are the same number written twice: $2Z_s/(Z_0+Z_s)=1+r_s$, which is what the series in {eq}`eq:em-tline-series` produced.

If the source applies a unit step, $V_s(t)=u(t)$, the solution is read off immediately: the measured voltage is a staircase. Every tread lasts one round trip $2L/c$, and each riser is smaller than the one before by the factor $r_sr_L\exp(-\sqrt{\mu/\epsilon}\,\sigma L)$. **Three numbers of the soil are therefore written on the trace in three different places.** The width of the treads gives $\epsilon$, the ratio of successive risers gives $\sigma$, and the level the staircase finally settles at combines the two.

### A numerical example

The numerical example uses $Z_s=50\,\Omega$, an open-circuited line so $r_L=1$, $\epsilon=6\epsilon_0$, $\sigma=2\times10^{-3}$ S/m and $\mu=\mu_0$. The line parameters are $L=0.3$ m, $d=0.03$ m and $a=1$ mm, and the source applies a unit step. These give

$$
Z_0=\sqrt{\frac{\mu_0}{6\epsilon_0}}\frac{\ln 30}{\pi}=166.5\;\Omega,
\qquad r_s=-0.538,
\qquad \frac{2L}{c}=4.90\ \mathrm{ns},
$$

so the first level is $Z_0/(Z_0+Z_s)=0.769$ V, each round trip takes 4.90 ns, and successive risers alternate in sign and shrink by $|r_sr_L|e^{-\sqrt{\mu/\epsilon}\sigma L}=0.491$. The measured response is shown in {numref}`fig:em-tline-tdr`.

```{figure} figures/tline_tdr_response.svg
:name: fig:em-tline-tdr
:width: 92%
:alt: Voltage measured at the start of a 0.3 m open-circuited two-wire line driven by a unit step. The trace is a staircase whose treads are 4.9 nanoseconds wide and whose risers alternate in sign and shrink by a factor of about one half, settling towards 0.986 volt.

The voltage measured at the start point of the line, $z=0$, as a function of time, from {eq}`eq:em-tline-transient`. The source sees $0.769$ V until the first echo returns after one round trip. Each tread is $2L/c=4.90$ ns wide and each riser is $-0.491$ times the one before, so the staircase converges on $0.986$ V. Two independent soil properties are written on this one trace: $\epsilon$ in the tread width, $\sigma$ in the riser ratio.
```

```{admonition} Three checks you can make on the figure without computing anything
:class: question

1. The risers alternate in sign. Which of $r_s$ and $r_L$ is negative here, and what physical mismatch does its sign record?
2. Let $\sigma\to0$ with the line still open-circuited. Sum the series in {eq}`eq:em-tline-transient` with $r_L=1$ and show that the staircase converges to exactly $1$ V. Why must it, given that a lossless open line carries no steady current?
3. The treads are 4.90 ns wide whatever the conductivity is, as long as $\omega\epsilon\gg\sigma$. Which factor in {eq}`eq:em-tline-transient` carries $\sigma$, and why does it leave the timing alone?
```

```{admonition} Where this goes next
:class: seealso

{doc}`labs/lab4_em_computer_lab` builds this instrument in Part 3. You assemble $Z_0$ and $\gamma$ from {eq}`eq:em-tline-z0-wires` and {eq}`eq:em-tline-gamma`, generate the staircase from {eq}`eq:em-tline-transient`, check it against the exact $Z_0\coth(\gamma L)$ line, and then run it backwards: read $\epsilon_r$ off the tread width, $\sigma$ off the riser ratio, and the water content off $\epsilon_r$ through Topp's calibration. Parts 1 and 2 of the same lab treat the two limits this chapter leans on, a single boundary that stops transmitting and a layer whose two echoes interfere.
```
