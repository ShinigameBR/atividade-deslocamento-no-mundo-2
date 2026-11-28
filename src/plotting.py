"""Funções auxiliares de visualização dos experimentos.

Mesmo estilo adotado na atividade de tomada de decisão: paleta Okabe-Ito,
sem espinhas superior/direita, grade discreta e figuras salvas com ``bbox_inches``.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("Agg")

# Paleta acessível (Okabe-Ito) e estilo consistente entre as figuras.
COLORS = {
    "Distância pura (custo uniforme)": "#000000",
    "Dijkstra (h = 0)": "#0072B2",
    "A* (h = Manhattan)": "#009E73",
    "A* (w = 1,5)": "#E69F00",
    "A* (w = 2)": "#56B4E9",
    "A* (w = 3)": "#CC79A7",
    "Guloso (só h)": "#D55E00",
}
SWEEP_COLORS = ["#000000", "#0072B2", "#009E73", "#E69F00", "#D55E00", "#CC79A7"]


def set_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 200,
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.linewidth": 0.6,
            "legend.fontsize": 8,
            "legend.frameon": False,
            "lines.linewidth": 1.4,
        }
    )


def save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"figura salva: {path}")
