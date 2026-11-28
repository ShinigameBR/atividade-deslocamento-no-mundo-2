"""Gera as figuras do relatório a partir dos resultados salvos.

Segue o mesmo padrão de ``qlearning-toytext/scripts/make_figures.py``: estilo
centralizado em ``src/plotting.py`` e nomes ``fig_01``, ``fig_02``, ...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from astar import executar_astar  # noqa: E402
from cenarios import cenario_aleatorio  # noqa: E402
from gerar_animacao import main as gerar_animacao  # noqa: E402
from plotting import COLORS, save, set_style  # noqa: E402

FIG = RAIZ / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

ALGORITMOS = list(COLORS)
GRUPOS = ["S2", "S3", "S4", "S5", "S6", "S7", "S8"]
ROTULOS = {
    "S2": "8x8 sem custos",
    "S3": "8x8 terreno",
    "S4": "8x8 + risco",
    "S5": "8x8 completo",
    "S6": "16x16 completo",
    "S7": "8x8 início/meta",
    "S8": "mapa do Colab",
}


def desenhar_grid(ax, cenario, matriz, titulo, caminho=None, cmap="YlOrRd") -> None:
    imagem = ax.imshow(matriz, cmap=cmap, interpolation="nearest")
    ax.set_title(titulo)
    ax.set_xticks(range(cenario.largura))
    ax.set_yticks(range(cenario.altura))
    ax.tick_params(labelsize=6)
    for x, y in cenario.buracos:
        ax.text(x, y, "×", ha="center", va="center", color="white",
                fontsize=11, fontweight="bold")
    sx, sy = cenario.inicio
    gx, gy = cenario.objetivo
    ax.text(sx, sy, "S", ha="center", va="center", color="black",
            fontsize=9, fontweight="bold")
    ax.text(gx, gy, "G", ha="center", va="center", color="black",
            fontsize=9, fontweight="bold")
    if caminho:
        xs = [ponto[0] for ponto in caminho]
        ys = [ponto[1] for ponto in caminho]
        ax.plot(xs, ys, color=COLORS["A* (h = Manhattan)"], linewidth=2, alpha=0.9)
        ax.scatter(xs, ys, s=14, color=COLORS["A* (h = Manhattan)"], zorder=4)
    ax.figure.colorbar(imagem, ax=ax, fraction=0.046, pad=0.04)


def figura_custos(cenario) -> None:
    resultado = executar_astar(cenario, modelo="completo", registrar_traço=False)
    yy, xx = np.indices((cenario.altura, cenario.largura))
    total = np.vectorize(lambda x, y: cenario.custo_real((int(x), int(y))))(xx, yy)

    fig, eixos = plt.subplots(2, 2, figsize=(9, 8))
    desenhar_grid(eixos[0, 0], cenario, cenario.terreno,
                  "Terreno (1 asfalto → 4 areia)")
    desenhar_grid(eixos[0, 1], cenario, cenario.risco,
                  "Risco policial (0 → 3)", cmap="Reds")
    desenhar_grid(eixos[1, 0], cenario, cenario.trafego,
                  "Intensidade do tráfego (0 → 3)", cmap="Blues")
    desenhar_grid(eixos[1, 1], cenario, total,
                  "Custo total de entrada + rota ótima", caminho=resultado.caminho)
    fig.suptitle("Cenário S5 (semente 8) — variáveis de custo e rota ótima", fontsize=11)
    save(fig, FIG / "fig_01_custos.png")


def figura_trajetorias(cenario) -> None:
    uniforme = executar_astar(cenario, modelo="uniforme", registrar_traço=False)
    completo = executar_astar(cenario, modelo="completo", registrar_traço=False)
    fig, eixos = plt.subplots(1, 2, figsize=(10.5, 4.4))
    for ax, resultado, titulo in (
        (eixos[0], uniforme, "Distância pura"),
        (eixos[1], completo, "Custo completo"),
    ):
        desenhar_grid(
            ax, cenario, cenario.terreno,
            f"{titulo} — custo real {resultado.custo_real:g}",
            caminho=resultado.caminho,
        )
    fig.suptitle("Mesmo lago, modelos de custo diferentes (S5, semente 8)", fontsize=11)
    save(fig, FIG / "fig_02_trajetorias.png")


def figura_expansao(linhas: pd.DataFrame) -> None:
    x = np.arange(len(GRUPOS))
    largura = 0.12
    fig, ax = plt.subplots(figsize=(11, 5))
    for i, algoritmo in enumerate(ALGORITMOS):
        valores = []
        for grupo in GRUPOS:
            registros = linhas[(linhas["grupo"] == grupo) & (linhas["algoritmo"] == algoritmo)]
            valores.append(registros["expandidos"].mean() if len(registros) else 0)
        ax.bar(x + (i - 3) * largura, valores, largura,
               label=algoritmo, color=COLORS[algoritmo])
    ax.set_xticks(x)
    ax.set_xticklabels([ROTULOS[g] for g in GRUPOS], rotation=18, ha="right")
    ax.set_ylabel("Nós removidos de OPEN (média)")
    ax.set_title("Esforço de busca por algoritmo e cenário")
    ax.legend(fontsize=7, ncol=2)
    save(fig, FIG / "fig_03_expansao.png")


def figura_qualidade(linhas: pd.DataFrame) -> None:
    uteis = ALGORITMOS[:3] + ["Guloso (só h)"]
    x = np.arange(len(GRUPOS))
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    for i, algoritmo in enumerate(uteis):
        valores = []
        for grupo in GRUPOS[1:]:
            registros = linhas[(linhas["grupo"] == grupo) & (linhas["algoritmo"] == algoritmo)]
            valores.append(registros["gap_pct"].mean() if len(registros) else 0)
        ax.bar(x[1:] + (i - 1.5) * 0.2, valores, 0.2,
               label=algoritmo, color=COLORS[algoritmo])
    ax.set_xticks(x[1:])
    ax.set_xticklabels([ROTULOS[g] for g in GRUPOS[1:]], rotation=18, ha="right")
    ax.set_ylabel("Gap médio em relação ao ótimo (%)")
    ax.set_title("Qualidade do caminho avaliada no modelo de custo completo")
    ax.legend(fontsize=8)
    save(fig, FIG / "fig_04_qualidade.png")


def figura_peso(resumo: dict) -> None:
    trade = resumo["tradeoff"]
    pesos = [item["peso"] for item in trade]
    fig, ax1 = plt.subplots(figsize=(8.5, 4.2))
    cor_expansao = COLORS["Dijkstra (h = 0)"]
    cor_gap = COLORS["Guloso (só h)"]
    ax1.plot(pesos, [item["expandidos"] for item in trade], "o-",
             color=cor_expansao, label="nós expandidos")
    ax1.set_xscale("log", base=2)
    ax1.set_xlabel("Peso w da heurística")
    ax1.set_ylabel("Nós removidos de OPEN", color=cor_expansao)
    ax2 = ax1.twinx()
    ax2.plot(pesos, [item["gap_pct"] for item in trade], "s--",
             color=cor_gap, label="gap (%)")
    ax2.set_ylabel("Gap em relação ao ótimo (%)", color=cor_gap)
    ax2.grid(False)
    ax1.set_title("Trade-off entre esforço de busca e optimalidade")
    ax1.grid(True, alpha=0.3)
    save(fig, FIG / "fig_05_peso.png")


def figura_escalabilidade(resumo: dict) -> None:
    escala = pd.DataFrame(resumo["escalabilidade"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for algoritmo in ("Dijkstra (h = 0)", "A* (h = Manhattan)", "A* (w = 2)"):
        dados = escala[escala["algoritmo"] == algoritmo]
        agrupado = dados.groupby("tamanho")["expandidos"].mean()
        ax.plot(agrupado.index, agrupado.values, "o-",
                label=algoritmo, color=COLORS[algoritmo])
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks([4, 8, 16, 24, 32])
    ax.set_xticklabels(["4", "8", "16", "24", "32"])
    ax.set_xlabel("Lado do grid")
    ax.set_ylabel("Nós expandidos (média, escala log)")
    ax.set_title("Escalabilidade com o tamanho do lago")
    ax.legend(fontsize=8)
    save(fig, FIG / "fig_06_escalabilidade.png")


def main() -> None:
    set_style()
    resumo = json.loads((RAIZ / "results" / "resumo.json").read_text(encoding="utf-8"))
    linhas = pd.read_csv(RAIZ / "results" / "metricas.csv")
    cenario = cenario_aleatorio("S5-s8", 8, 8)
    figura_custos(cenario)
    figura_trajetorias(cenario)
    figura_expansao(linhas)
    figura_qualidade(linhas)
    figura_peso(resumo)
    figura_escalabilidade(resumo)
    gerar_animacao()
    print(f"Figuras gravadas em {FIG}")


if __name__ == "__main__":
    main()
