"""Shared matplotlib style for paper figures.

Usage in paper/figures/src/<figure_id>.py:

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../tools"))
    from plot_style import setup, PALETTE, save
    setup(columns=1)                 # 1 = single column, 2 = full width
    fig, ax = plt.subplots()
    ...
    save(fig, "fig_main_results")    # writes ../fig_main_results.pdf and .png

Rules baked in: vector PDF, Type-1 friendly fonts, colour-blind-safe palette,
font sizes that stay legible when the figure is scaled to the column width.
"""
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Okabe-Ito (colour-blind safe). First colour = "ours".
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#000000"]
GREY = "#7f7f7f"

WIDTH_IN = {1: 3.3, 2: 6.9}  # CVPR/ICLR column ≈ 3.25in, full text width ≈ 6.9in


def setup(columns=1, aspect=0.62):
    w = WIDTH_IN.get(columns, 3.3)
    plt.rcParams.update({
        "figure.figsize": (w, w * aspect),
        "figure.dpi": 150,
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8,
        "axes.titlesize": 8,
        "axes.labelsize": 8,
        "legend.fontsize": 7,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.5,
        "lines.linewidth": 1.4,
        "lines.markersize": 4,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.prop_cycle": matplotlib.cycler(color=PALETTE),
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    })


def save(fig, figure_id, out_dir=None):
    out_dir = out_dir or os.path.join(os.path.dirname(os.path.abspath(__import__("__main__").__file__)), "..")
    os.makedirs(out_dir, exist_ok=True)
    pdf = os.path.join(out_dir, f"{figure_id}.pdf")
    png = os.path.join(out_dir, f"{figure_id}.png")
    fig.savefig(pdf)
    fig.savefig(png, dpi=200)
    plt.close(fig)
    print(f"saved {pdf}\nsaved {png}")
