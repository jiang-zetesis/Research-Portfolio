"""Single-slit diffraction: theory curve, fit to extracted data, sensor-width effect.
Reference: Diaz-Melian et al., arXiv:1811.09546, Fig. 3(b)
Usage: python diffraction.py                    (theory only)
       python diffraction.py data/fig3b.csv     (with fit)
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

WAVELENGTH = 532e-9   # m, from the paper
L = 7.0               # m, slit to phone
A_PAPER = 140e-6      # m, slit width stated in the paper
X_TO_M = 1.0          # converts CSV x to metres (the figure axis is already in m)
SENSOR_WIDTHS = [0.0, 2e-3, 4e-3, 6e-3]  # m, assumed effective sensor widths
FIGDIR = Path(__file__).parent / "figures"


def ideal(x, a):
    """Fraunhofer single-slit intensity, peak = 1. np.sinc(z) = sin(pi z)/(pi z)."""
    sin_theta = x / np.hypot(x, L)
    return np.sinc(a * sin_theta / WAVELENGTH) ** 2


def averaged(x, a, width, n=41):
    """A finite sensor averages the intensity over its width (1-D approximation)."""
    if width == 0:
        return ideal(x, a)
    offsets = np.linspace(-width / 2, width / 2, n)
    return ideal(x[:, None] + offsets, a).mean(axis=1)


def make_model(width):
    def model(x, a, peak, x0, background):
        return peak * averaged(x - x0, a, width) + background
    return model


def plot_theory():
    x = np.linspace(-0.08, 0.08, 2000)
    plt.figure(figsize=(8, 4))
    plt.plot(x * 100, ideal(x, A_PAPER))
    plt.xlabel("Position on screen (cm)")
    plt.ylabel("I / I_max")
    plt.title("Single slit: a = 140 um, L = 7 m, 532 nm")
    plt.tight_layout()
    plt.savefig(FIGDIR / "theory.png", dpi=150)
    plt.close()
    print(f"First minimum: {WAVELENGTH * L / A_PAPER * 100:.2f} cm")


def fit(csv_path):
    data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
    data = data[np.argsort(data[:, 0])]
    x, y = data[:, 0] * X_TO_M, data[:, 1]
    start = [A_PAPER, y.max() - y.min(), x[np.argmax(y)], y.min()]
    bounds = ([20e-6, 0, x.min(), -y.max()], [1e-3, 10 * y.max(), x.max(), y.max()])

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), sharex=True,
                                      height_ratios=[3, 1])
    top.plot(x * 100, y, "ko", ms=4, label="Digitized data")
    xx = np.linspace(x.min(), x.max(), 1500)
    print("sensor width (mm) | slit width a (um) | RMSE")
    for width in SENSOR_WIDTHS:
        model = make_model(width)
        p, cov = curve_fit(model, x, y, p0=start, bounds=bounds)
        err = np.sqrt(np.diag(cov))
        res = y - model(x, *p)
        rmse = np.sqrt(np.mean(res ** 2))
        print(f"{width*1e3:6.0f} | {p[0]*1e6:.1f} ± {err[0]*1e6:.1f} | {rmse:.4g}")
        top.plot(xx * 100, model(xx, *p), label=f"width {width*1e3:.0f} mm")
        bottom.plot(x * 100, res, ".", ms=4)
    top.set_ylabel("Illuminance (a.u.)")
    top.legend()
    bottom.axhline(0, color="gray", lw=0.8)
    bottom.set_ylabel("Residual")
    bottom.set_xlabel("Position (cm)")
    fig.tight_layout()
    fig.savefig(FIGDIR / "fit.png", dpi=150)


if __name__ == "__main__":
    FIGDIR.mkdir(exist_ok=True)
    plot_theory()
    if len(sys.argv) > 1:
        fit(sys.argv[1])
