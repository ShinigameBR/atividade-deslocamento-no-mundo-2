"""Gera o GIF do agente no lago do notebook-base e a figura do relatório.

O mapa, o ambiente Gymnasium e a sequência de ações são os mesmos do
``Pratica_2_Completa.ipynb`` indicado no último slide da aula 27. A diferença
é que o GIF também é gravado localmente com Pillow para entrar no PDF.
"""

from __future__ import annotations

import sys
from pathlib import Path

import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from astar import executar_astar  # noqa: E402
from cenarios import MAPA_COLAB, cenario_colab  # noqa: E402
from plotting import save, set_style  # noqa: E402

ANIM = RAIZ / "results" / "animacao"
FIG = RAIZ / "results" / "figures"
TAMANHO_QUADRO = 300
PASSOS_DESTACADOS = (0, 5, 10, 15, 20, 25)


def caminho_no_mapa() -> list[tuple[int, int]]:
    """Caminho A* em (linha, coluna), como no notebook-base."""
    resultado = executar_astar(cenario_colab(), modelo="uniforme", registrar_traço=False)
    if not resultado.sucesso:
        raise RuntimeError("o A* não encontrou caminho no mapa do notebook-base")
    return [(y, x) for x, y in resultado.caminho]


def acao_entre(atual: tuple[int, int], proximo: tuple[int, int]) -> int:
    """Converte (linha, coluna) para a ação do FrozenLake."""
    dr, dc = proximo[0] - atual[0], proximo[1] - atual[1]
    if dr == -1:
        return 3   # cima
    if dr == 1:
        return 1   # baixo
    if dc == -1:
        return 0   # esquerda
    if dc == 1:
        return 2   # direita
    raise ValueError("movimento diagonal ou nulo")


def renderizar_frames(caminho: list[tuple[int, int]]) -> list[Image.Image]:
    env = gym.make(
        "FrozenLake-v1",
        desc=list(MAPA_COLAB),
        is_slippery=False,
        render_mode="rgb_array",
    )
    env.reset()
    frames = [Image.fromarray(env.render()).convert("RGB")]
    for atual, proximo in zip(caminho, caminho[1:]):
        _, _, terminado, truncado, _ = env.step(acao_entre(atual, proximo))
        frames.append(Image.fromarray(env.render()).convert("RGB"))
        if terminado or truncado:
            break
    env.close()
    return [frame.resize((TAMANHO_QUADRO, TAMANHO_QUADRO)) for frame in frames]


def salvar_gif(frames: list[Image.Image]) -> Path:
    ANIM.mkdir(parents=True, exist_ok=True)
    destino = ANIM / "Walk.gif"
    frames[0].save(
        destino,
        save_all=True,
        append_images=frames[1:],
        duration=420,
        loop=0,
        disposal=2,
    )
    return destino


def contact_sheet(frames: list[Image.Image]) -> Image.Image:
    indices = [passo for passo in PASSOS_DESTACADOS if passo < len(frames)]
    folha = Image.new("RGB", (TAMANHO_QUADRO * 3, (TAMANHO_QUADRO + 24) * 2), "#eceff1")
    desenho = ImageDraw.Draw(folha)
    for posicao, passo in enumerate(indices):
        coluna, linha = posicao % 3, posicao // 3
        x = coluna * TAMANHO_QUADRO
        y = linha * (TAMANHO_QUADRO + 24)
        folha.paste(frames[passo], (x, y + 24))
        desenho.text((x + 6, y + 6), f"passo {passo}", fill="#263238")
    return folha


def salvar_figura(caminho: list[tuple[int, int]], frames: list[Image.Image]) -> Path:
    set_style()
    fig, (ax_mapa, ax_gif) = plt.subplots(1, 2, figsize=(11, 5.2))

    matriz = np.full((8, 8), 0.0)
    for linha, texto in enumerate(MAPA_COLAB):
        for coluna, simbolo in enumerate(texto):
            if simbolo == "H":
                matriz[linha, coluna] = 1.0
    ax_mapa.imshow(matriz, cmap="Greys", vmin=-0.2, vmax=1.4, interpolation="nearest")
    xs = [coluna for _, coluna in caminho]
    ys = [linha for linha, _ in caminho]
    ax_mapa.plot(xs, ys, color="#0072B2", lw=2, zorder=3)
    ax_mapa.scatter(xs[1:-1], ys[1:-1], s=12, color="#0072B2", zorder=4)
    ax_mapa.text(xs[0], ys[0], "S", ha="center", va="center", fontsize=11,
                 fontweight="bold", color="#009E73", zorder=5)
    ax_mapa.text(xs[-1], ys[-1], "G", ha="center", va="center", fontsize=11,
                 fontweight="bold", color="#D55E00", zorder=5)
    ax_mapa.set_xticks(range(8))
    ax_mapa.set_yticks(range(8))
    ax_mapa.set_title("Mapa 8x8 do notebook-base — 25 passos")
    ax_mapa.grid(color="#90a4ae", linewidth=0.5, alpha=0.6)

    ax_gif.imshow(contact_sheet(frames))
    ax_gif.axis("off")
    ax_gif.set_title("Quadros do GIF nos passos 0, 5, 10, 15, 20 e 25")

    fig.suptitle("Trajetória do agente no Lago Congelado", fontsize=11)
    FIG.mkdir(parents=True, exist_ok=True)
    destino = FIG / "fig_07_lago_gif.png"
    save(fig, destino)
    return destino


def main() -> None:
    caminho = caminho_no_mapa()
    frames = renderizar_frames(caminho)
    gif = salvar_gif(frames)
    figura = salvar_figura(caminho, frames)
    print(f"GIF gravado em {gif} ({len(frames)} quadros)")
    print(f"Figura gravada em {figura}")


if __name__ == "__main__":
    main()
