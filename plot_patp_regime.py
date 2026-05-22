"""Regime-map figure: the PMM/PATP family is two-sided and harmless at the
Gaussian center, whereas the standard robust baseline (Huber) is one-sided.

Pulls the three exp1b_patp result sets (heavy-tail MC, platykurtic MC, real RF)
and plots, for each noise regime, the relative efficiency (RE vs OLS) of the
Huber M-estimator versus the adaptive PMM/PATP family (AUTO_EXT, plus the
regime-appropriate member). The RE=1 line is OLS; bars below it mean the
estimator is WORSE than OLS.

Usage:
  python experiments/exp1b_heavy_tail/plot_patp_regime.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
BASE = PROJECT_ROOT

try:
    plt.style.use("seaborn-v0_8-paper")
except OSError:
    pass
plt.rcParams.update({"figure.dpi": 120, "savefig.bbox": "tight", "font.size": 10})


def _re(summary_csv: Path, dataset: str, method: str) -> float:
    df = pd.read_csv(summary_csv)
    sub = df[(df["dataset"] == dataset) & (df["method"] == method)]
    return float(sub["RE"].mean()) if len(sub) else np.nan


def main() -> int:
    mc = BASE / "results_patp_mc/exp1b_patp_mc_summary.csv"
    platy = BASE / "results_patp_platy/exp1b_patp_platy_summary.csv"
    real = BASE / "results_patp_real/exp1b_patp_real_summary.csv"

    # (label, summary_csv, dataset, PMM-family member to show besides AUTO_EXT)
    cols = [
        ("Platykurtic\n(uniform)",       platy, "uniform",                 "PMM3"),
        ("Platykurtic\n(Beta 2,2)",      platy, "beta2_2",                 "PMM3"),
        ("Gaussian",                     mc,    "studentt_gaussian",       "PMM3"),
        ("Heavy tail\nStudent-t ν=3",    mc,    "studentt_nu3",            "PMM_FRAC"),
        ("Heavy tail\nα-stable 1.8",     mc,    "alphastable_1p8",         "PMM_FRAC"),
        ("Real RF\nMavic OcuSync",       real,  "mavic_ocusync_heavytail", "PMM_FRAC"),
        ("Real RF\nParrot disco",        real,  "parrot_disco_heavytail",  "PMM_FRAC"),
    ]

    labels = [c[0] for c in cols]
    huber = [_re(c[1], c[2], "HUBER") for c in cols]
    auto = [_re(c[1], c[2], "AUTO_EXT") for c in cols]
    member = [_re(c[1], c[2], c[3]) for c in cols]

    x = np.arange(len(labels))
    w = 0.27
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.bar(x - w, huber, w, label="Huber M (robust baseline)", color="#c03d3e")
    ax.bar(x, auto, w, label="AUTO_EXT (adaptive PMM/PATP)", color="#3274a1")
    ax.bar(x + w, member, w, label="regime member (PMM3 / PATP-frac)", color="#3a923a")

    ax.axhline(1.0, color="0.3", lw=1.0, ls="--", zorder=0)
    ax.text(len(labels) - 0.5, 1.02, "OLS (RE=1)", fontsize=8, color="0.3", ha="right")
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Relative efficiency  RE = MSE$_{OLS}$/MSE")
    ax.set_title("Robust Huber is one-sided (hurts on platykurtic & Gaussian); "
                 "the PMM/PATP family is two-sided and never below OLS")
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(True, axis="y", which="both", alpha=0.25)

    # annotate where Huber drops below OLS
    for xi, h in zip(x, huber):
        if h < 0.999:
            ax.annotate("↓ worse\nthan OLS", (xi - w, h), fontsize=6.5, color="#c03d3e",
                        ha="center", va="top", xytext=(0, -2), textcoords="offset points")

    fig.tight_layout()
    out = BASE / "figures_patp_mc/fig_patp_regime_map.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
