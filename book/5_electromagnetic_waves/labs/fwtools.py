"""Plotting and self-check helpers for the ECTB2140 *Fields and Waves* labs,
electromagnetic-waves edition.

You are **not** expected to read or edit this file during a lab session. It
exists so that your time goes on the physics -- vertical wavenumbers, layer
reflection coefficients, travel times -- rather than on plotting boilerplate.

The self-check functions have the same names and behaviour as in the Lab 1,
Lab 2 and Lab 6 modules. ``show_profiles`` and ``show_records`` take curves
over one axis; ``show_map`` takes a field over a plane, indexed as
``np.meshgrid(..., indexing='ij')`` builds it, so ``F[ix, iy]`` sits at
``(x[ix], y[iy])``.

Requires: numpy, matplotlib, plotly.
"""


from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import plotly.graph_objects as go

__all__ = [
    "show_profiles", "show_records", "show_map", "table", "values",
    "check", "check_close", "check_abs", "check_scalar",
]

# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------

def _fmt(v, fmt):
    return fmt.format(v) if isinstance(fmt, str) else fmt(v)


def show_profiles(x, frames, values, *, value_name="t", value_fmt="{:.3g}",
                  unit="", reference=None, reference_name="initial condition",
                  xlabel="x [m]", ylabel="", title="", ylim=None, height=430,
                  ms_per_frame=90, colors=("#00A6D6", "#EC6842", "#7B61FF"),
                  log_x=False, log_y=False):
    """Profiles over time, with a play button and a draggable progress bar.

    ``frames`` is either one array of shape (len(values), nx), or a dict
    ``{name: array}`` to draw several curves that evolve together. Press play
    to run from the start, or drag the bar to any instant. Both run in the
    browser; nothing here needs the kernel once the figure exists.
    """
    if not isinstance(frames, dict):
        frames = {"profile": frames}
    frames = {k: np.asarray(v, float) for k, v in frames.items()}
    x = np.asarray(x, float)
    allv = np.concatenate([v.ravel() for v in frames.values()])
    lo, hi = (np.nanmin(allv), np.nanmax(allv)) if ylim is None else ylim
    pad = 0.06 * (hi - lo if hi > lo else 1.0)

    fig = go.Figure()
    if reference is not None:
        fig.add_trace(go.Scatter(x=x, y=reference, mode="lines", name=reference_name,
                                 line=dict(color="#8a9199", dash="dash", width=1.5)))
    live = []
    for k, (name, arr) in enumerate(frames.items()):
        fig.add_trace(go.Scatter(x=x, y=arr[0], mode="lines", name=name,
                                 line=dict(color=colors[k % len(colors)],
                                           width=2.5 if k == 0 else 2.0)))
        live.append(len(fig.data) - 1)

    n_steps = len(values)
    fig.frames = [go.Frame(name=str(k),
                           data=[go.Scatter(y=arr[k]) for arr in frames.values()],
                           traces=live)
                  for k in range(n_steps)]
    still = dict(mode="immediate", frame=dict(duration=0, redraw=False),
                 transition=dict(duration=0))
    steps = [dict(method="animate", label=_fmt(v, value_fmt), args=[[str(k)], still])
             for k, v in enumerate(values)]

    fig.update_layout(
        title=title, height=height, margin=dict(l=60, r=20, t=50, b=30),
        xaxis=dict(title=xlabel, type="log" if log_x else "linear"),
        yaxis=dict(title=ylabel, type="log" if log_y else "linear",
                   range=([np.log10(max(lo, 1e-300)), np.log10(max(hi, 1e-299))]
                          if log_y else [lo - pad, hi + pad])),
        legend=dict(x=0.99, xanchor="right", y=0.99),
        sliders=[dict(active=0, steps=steps, len=0.82, x=0.18, y=0, pad=dict(t=50, b=8),
                      currentvalue=dict(prefix=f"{value_name} = ", suffix=unit,
                                        font=dict(size=13)))],
        updatemenus=[dict(type="buttons", direction="left", showactive=False,
                          x=0.0, y=0, xanchor="left", yanchor="top", pad=dict(t=55, b=8),
                          buttons=[
                              dict(label="▶ play", method="animate",
                                   args=[None, dict(mode="immediate", fromcurrent=False,
                                                    frame=dict(duration=ms_per_frame, redraw=False),
                                                    transition=dict(duration=0))]),
                              dict(label="❚❚", method="animate", args=[[None], still])])])
    fig.show()


def show_records(t, records, *, t_label="t [s]", y_label="T [K]", title="",
                 peaks=None, log_t=True):
    """Time series at fixed positions, as a thermometer or a receiver records them.

    ``records`` maps a label to an array over ``t``. ``peaks`` optionally maps
    the same labels to a predicted (t_peak, value_peak), drawn as an open circle.
    """
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    _ls = ("-", "--", "-.", ":")         # not colour alone: the C2/C3 pair is a common confusion
    for k, (lab, y) in enumerate(records.items()):
        ax.plot(t, y, color=f"C{k}", ls=_ls[k % 4], lw=2, label=lab)
        if peaks and lab in peaks:
            ax.plot(*peaks[lab], "o", mfc="none", mec=f"C{k}", mew=1.5, ms=9)
    if log_t:
        ax.set_xscale("log")
    ax.set_xlabel(t_label); ax.set_ylabel(y_label); ax.set_title(title)
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()


def _arrow_lines(X, Y, U, V, length):
    """Unit arrows at (X, Y), as one broken line trace. NaN separates them."""
    n = np.hypot(U, V)
    n = np.where(n > 0, n, 1.0)
    u, v = U / n * length, V / n * length
    x0, y0 = X - 0.5 * u, Y - 0.5 * v
    x1, y1 = X + 0.5 * u, Y + 0.5 * v
    ang = np.arctan2(v, u)
    b = 0.34 * length
    lx, ly = x1 - b * np.cos(ang - 0.42), y1 - b * np.sin(ang - 0.42)
    rx, ry = x1 - b * np.cos(ang + 0.42), y1 - b * np.sin(ang + 0.42)
    nan = np.full_like(x0, np.nan)
    xs = np.stack([x0, x1, nan, lx, x1, rx, nan], axis=-1).ravel()
    ys = np.stack([y0, y1, nan, ly, y1, ry, nan], axis=-1).ravel()
    return xs, ys


def show_map(x, y, frames, values, *, value_name="t", value_fmt="{:.3g}", unit="",
             x_label="x [m]", y_label="y [m]", c_label="", title="", signed=None,
             arrows=None, arrow_every=8, zmin=None, zmax=None, per_frame_scale=False,
             log_c=False, log_floor=1e-4, y_down=False, equal_aspect=True,
             height=560, ms_per_frame=140):
    """A field over a plane, with a play button and a draggable slider.

    ``frames`` has shape (len(values), len(x), len(y)): one map per slider
    position, indexed the way ``np.meshgrid(..., indexing='ij')`` builds it.
    ``arrows`` is an optional pair ``(U, V)`` of the same shape, drawn as unit
    arrows every ``arrow_every`` points to show direction only.
    ``per_frame_scale=True`` rescales the colour axis on every frame, which
    shows the shape of a field whose amplitude changes by decades.
    ``log_c=True`` colours by the base-10 logarithm instead, keeping the shape
    of the pattern readable where the amplitude spans several decades; values
    below ``log_floor`` times the largest are clipped.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    frames = np.asarray(frames, float)
    if log_c:
        if signed:
            raise ValueError("log_c colours a magnitude, so the field must not change sign")
        signed = False
        scale = np.nanmax(np.abs(frames), axis=(1, 2), keepdims=True) if per_frame_scale \
            else np.nanmax(np.abs(frames))
        frames = np.log10(np.maximum(np.abs(frames) / scale, log_floor))
        per_frame_scale = False
        zmin, zmax = np.log10(log_floor), 0.0
    if signed is None:
        signed = np.nanmin(frames) < 0 < np.nanmax(frames)
    if per_frame_scale:
        lim = [float(np.nanmax(np.abs(f))) or 1.0 for f in frames]
        rng = [(-L, L) if signed else (0.0, L) for L in lim]
    else:
        hi = float(np.nanmax(np.abs(frames))) if signed else float(np.nanmax(frames))
        lo = -hi if signed else float(min(0.0, np.nanmin(frames)))
        rng = [(lo if zmin is None else zmin, hi if zmax is None else zmax)] * len(values)
    if log_c:
        rng = [(zmin, zmax)] * len(values)
    cs = "RdBu_r" if signed else "Inferno"

    def heat(k):
        return go.Heatmap(z=frames[k].T, x=x, y=y, colorscale=cs,
                          zmin=rng[k][0], zmax=rng[k][1], zsmooth="best",
                          colorbar=dict(title=c_label))

    quiver = None
    if arrows is not None:
        U, V = (np.asarray(a, float) for a in arrows)
        sx, sy = x[::arrow_every], y[::arrow_every]
        Xa, Ya = np.meshgrid(sx, sy, indexing="ij")
        step = float(min(sx[1] - sx[0], sy[1] - sy[0])) * 0.85
        quiver = [_arrow_lines(Xa, Ya, U[k][::arrow_every, ::arrow_every],
                               V[k][::arrow_every, ::arrow_every], step)
                  for k in range(len(values))]

    fig = go.Figure(heat(0))
    if quiver is not None:
        # cyan, not white: Inferno runs to near-white at the top, so white arrows
        # vanish over the bright core exactly where the pattern is worth reading
        fig.add_trace(go.Scatter(x=quiver[0][0], y=quiver[0][1], mode="lines",
                                 line=dict(color="#00A6D6", width=1.4),
                                 hoverinfo="skip", showlegend=False))
    data_k = (lambda k: [heat(k), go.Scatter(x=quiver[k][0], y=quiver[k][1])]) if quiver \
        else (lambda k: [heat(k)])
    fig.frames = [go.Frame(name=str(k), data=data_k(k),
                           traces=list(range(len(fig.data)))) for k in range(len(values))]

    still = dict(mode="immediate", frame=dict(duration=0, redraw=True),
                 transition=dict(duration=0))
    steps = [dict(method="animate", label=_fmt(v, value_fmt), args=[[str(k)], still])
             for k, v in enumerate(values)]
    fig.update_layout(
        title=title, height=height, margin=dict(l=60, r=20, t=50, b=30),
        xaxis=dict(title=x_label, constrain="domain"),
        yaxis=dict(title=y_label, autorange="reversed" if y_down else True,
                   scaleanchor="x" if equal_aspect else None, scaleratio=1),
        sliders=[dict(active=0, steps=steps, len=0.80, x=0.18, y=0, pad=dict(t=50, b=8),
                      currentvalue=dict(prefix=f"{value_name} = ", suffix=unit,
                                        font=dict(size=13)))],
        updatemenus=[dict(type="buttons", direction="left", showactive=False,
                          x=0.0, y=0, xanchor="left", yanchor="top", pad=dict(t=55, b=8),
                          buttons=[
                              dict(label="\u25b6 play", method="animate",
                                   args=[None, dict(mode="immediate", fromcurrent=False,
                                                    frame=dict(duration=ms_per_frame, redraw=True),
                                                    transition=dict(duration=0))]),
                              dict(label="\u275a\u275a", method="animate",
                                   args=[[None], still])])])
    fig.show()


def _cell(v, fmt):
    return v if isinstance(v, str) else fmt.format(v)


def table(headers, rows, fmt="{:.4g}", width=13):
    """An aligned table of numbers. ``rows`` is a list of sequences.

    Saves every lab page the f-string padding that a printed table otherwise
    costs. Strings pass through untouched, numbers go through ``fmt``. Each
    column is widened to fit its own longest entry, so a long header never
    runs into the column beside it.
    """
    cells = [[_cell(v, fmt) for v in r] for r in rows]
    w = []
    for k, h in enumerate(headers):
        longest = max([len(str(h))] + [len(r[k]) for r in cells if k < len(r)])
        w.append(max(width, longest + 2))
    print("".join(f"{str(h):>{w[k]}}" for k, h in enumerate(headers)))
    for r in cells:
        print("".join(f"{v:>{w[k]}}" for k, v in enumerate(r)))


def values(mapping, fmt="{:.4g}", unit=""):
    """One ``name = value`` per line, with the names aligned."""
    w = max(len(k) for k in mapping)
    for k, v in mapping.items():
        print(f"{k:<{w}}  {_cell(v, fmt)}{unit}")


def check(label: str, ok: bool, hint: str = "") -> None:
    """Report a pass, or raise with a hint about what to look at."""
    if ok:
        print(f"  [ok] {label}")
    else:
        raise AssertionError(f"{label} -- {hint}" if hint else label)


def check_close(label: str, got, want, rtol=0.05, where=None, hint: str = "") -> None:
    """Compare two arrays where both are finite (and where `where` is True)."""
    got, want = np.asarray(got, float), np.broadcast_to(np.asarray(want, float), np.shape(got))
    m = np.isfinite(got) & np.isfinite(want)
    if where is not None:
        m = m & where
    if not m.any():
        raise AssertionError(f"{label} -- nothing left to compare; the mask removed every point")
    rel = np.abs(got[m] - want[m]) / np.maximum(np.abs(want[m]), 1e-30)
    worst = float(np.max(rel))
    check(f"{label}: worst error {worst:.2%}", worst < rtol,
          hint or f"worst relative error {worst:.2%} exceeds {rtol:.0%}")


def check_abs(label: str, got, atol, where=None, hint: str = "") -> None:
    """Compare an array against zero on an absolute scale, in the field's own units."""
    got = np.asarray(got, float)
    m = np.isfinite(got)
    if where is not None:
        m = m & where
    if not m.any():
        raise AssertionError(f"{label} -- nothing left to compare")
    worst = float(np.max(np.abs(got[m])))
    check(f"{label}: worst |value| {worst:.2e}", worst < atol,
          hint or f"worst deviation {worst:.2e} exceeds {atol:.1e}")


def check_scalar(label: str, got: float, want: float, rtol: float = 0.01,
                 unit: str = "", hint: str = "") -> None:
    """Compare two single numbers and report the relative discrepancy."""
    got, want = float(got), float(want)
    rel = abs(got - want) / max(abs(want), 1e-30)
    check(f"{label}: {got:.4g}{unit} vs {want:.4g}{unit} ({rel:.2%} apart)",
          rel < rtol, hint or f"these should agree to better than {rtol:.0%}")
