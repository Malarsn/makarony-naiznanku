"""Генерация иллюстраций: карта режимов и критические кривые."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams["font.family"] = "DejaVu Sans"

from makarony.core import SMOOTH_THRESHOLD, BETA

def regime_map(path="docs/img/regime_map.png"):
    """Карта режимов на плоскости (R/H, R/t)."""
    fig, ax = plt.subplots(figsize=(8, 5.5), dpi=150)
    rho = np.linspace(0.01, 1.5, 400)      # R/H
    tau = np.logspace(-2, 2.5, 400)        # R/t

    X, Y = np.meshgrid(rho, tau)
    # все условия: rho >= 0.5 и tau >= BETA
    Z = ((X >= SMOOTH_THRESHOLD) & (Y >= BETA)).astype(int)

    ax.contourf(X, Y, Z, levels=[-0.5, 0.5, 1.5],
                colors=["#fde0dd", "#c7e9c0"])
    ax.axvline(SMOOTH_THRESHOLD, color="#31a354", lw=2)
    ax.axhline(BETA, color="#31a354", lw=2)
    ax.text(SMOOTH_THRESHOLD + 0.03, 0.06, "R/H = 1/2\n(гладкий порог D = H)",
            fontsize=9, color="#31a354", rotation=90, va="bottom")
    ax.text(1.1, BETA * 1.15, "R/t = beta (складка умещается)",
            fontsize=9, color="#31a354")
    ax.text(0.1, 100, "НЕ выворачивается", fontsize=11, color="#b2182b")
    ax.text(0.75, 30, "Выворачивается", fontsize=11, color="#238b45")
    ax.set_xscale("linear"); ax.set_yscale("log")
    ax.set_xlabel("R / H"); ax.set_ylabel("R / t")
    ax.set_title("Карта режимов выворачивания цилиндра\n"
                 "(реальный материал: три условия модели)", fontsize=11)
    ax.set_xlim(0.01, 1.5); ax.set_ylim(0.05, 300)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

def critical_curves(path="docs/img/critical_curves.png"):
    """Предельная высота H_max(R) для разных материалов."""
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    R = np.linspace(0.3, 6, 200)
    mats = [("Писчая бумага", 0.010, 0.30, "#2166ac"),
            ("Ватман", 0.020, 0.30, "#67a9cf"),
            ("Картон", 0.040, 0.35, "#b2182b"),
            ("ПЭ-плёнка", 0.0025, 0.40, "#f4a582")]
    for name, t, mu, color in mats:
        H_smooth = 2 * R                      # порог D = H
        H_frict = 7 / mu * np.ones_like(R)    # трение
        H_max = np.minimum(H_smooth, H_frict)
        ax.plot(R, H_max, label=f"{name} (t = {t*10:.1f} мм, mu = {mu})", color=color, lw=2)
    ax.plot(R, 2 * R, "--", color="gray", lw=1, label="гладкий порог D = H (идеал)")
    ax.set_xlabel("Радиус R, см"); ax.set_ylabel("Максимальная высота $H_{max}$, см")
    ax.set_title("Граница выворачивания для реальных материалов")
    ax.legend(fontsize=9); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

if __name__ == "__main__":
    regime_map(); critical_curves()
    print("Графики сохранены в docs/img/")
