"""Gera o notebook entregue a partir do notebook-base do slide 36.

As oito células originais de ``Pratica_2_Completa.ipynb`` são preservadas.
Ao final, são acrescentadas apenas cinco células para atender ao exercício
de variação de custos, mantendo o mesmo mapa, funções e animação.

Base: https://drive.google.com/file/d/17MqiG-smtxgpHkODRRGZcZO0rxdafAzc/view
"""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

# Células 0 a 7: código original do notebook distribuído pelo professor.
ORIGINAL: list[tuple[str, str, str]] = [
    ("markdown", "dm1548jL7O5W", """# Importações"""),
    ("code", "U9rVVOmA7Oja", """#!pip install swig                                                              # Instala pacotes necessários para o uso do Gym
#!pip install gymnasium[box2d]                                                  # Instala pacotes necessários para o uso do Gym
import gymnasium as gym                                                         # Importa a biblioteca do gymnasium
import numpy as np                                                              # Importa a biblioteca do numpy
import heapq                                                                    # Importa a biblioteca da pilha
import matplotlib.pyplot as plt                                                 # Importa a biblioteca Matplotlib para visualização de dados
import imageio                                                                  # Importa a biblioteca imageio para ler arquivos de imagem
from IPython.display import display, Image                                      # Importa as funções display para exibir objetos no colab e Image para carregar imagens de arquivos"""),
    ("markdown", "vHYMBnb_8N-n", """# Funções auxiliares e do A* e configuração do ambiente"""),
    ("code", "y8wMyI88u6ks", """# --- Configuração do ambiente determinístico ---
mapa = ["FFFFFFFS",                                                             # Desenho do mapa do ambiente
        "FHFHHHHH",                                                             # F é a parte congelada onde se pode andar
        "FHFFHFFF",                                                             # H é a parte com buracos onde não se pode andar
        "FHHFFFHF",                                                             # S é a posição inicial e G é a posição final
        "FHFHHHFF",
        "FHFFFHFH",
        "FHFHFHHH",
        "FFFHFFFG"]
n_rows = 8                                                                      # Número de linhas do mapa
n_cols = 8                                                                      # Número de colunas do mapa
env = gym.make("FrozenLake-v1", desc=mapa, is_slippery=False, render_mode="rgb_array") # Cria o mapa
env.reset()                                                                     # Reinicia o mapa
frames = []                                                                     # Lista de frames para a animação
custo_mov = 1                                                                   # Custo de cada movimento

# --- Funções auxiliares do A* ---
def neighbors(pos):                                                             # Função que retorna as posições adjacentes a uma dada posição do mapa
    moves = [(-1,0), (1,0), (0,-1), (0,1)]                                      # Esq, dir, cima, baixo
    result = []                                                                 # Lista de posições possíveis
    for dx, dy in moves:                                                        # Percorre as posições possíveis
        nx, ny = pos[0] + dx, pos[1] + dy                                       # Posição final após o movimento
        if 0 <= nx < n_rows and 0 <= ny < n_cols:                               # Se a nova posição está dento dos limites do mapa
            if mapa[nx][ny] != 'H':                                             # Verifica se a nova posição evita buracos
                result.append((nx, ny))                                         # Adiciona a nova posição a lista de posições possíveis
    return result                                                               # Retorna a lista de posições possíveis

def find_pos(letra):                                                            # Função que localiza uma posição única no mapa
    for i in range(n_rows):                                                     # Percorre as linhas do mapa
        for j in range(n_cols):                                                 # Percorre as colunas do mapa
            if mapa[i][j] == letra:                                             # Verifica se a posição atual é a posição desejada
                return (i, j)                                                   # Se sim, retorna a posição

def heuristic(a, b):                                                            # Função heurística h() que calcula a estimativa de custo entre dois pontos do mapa
    return abs(a[0] - b[0]) + abs(a[1] - b[1])                                  # Distância de Manhattan

def cost_function(acc_cost, a, b):                                              # Função de custo de real g() desde o inicio e levando em consideração o custo entre pontos adjacentes.
    if a[0]==b[0] and a[1]==b[1]:                                               # No caso desse problema, sempre é 1, ou zero caso o ponto de origem e destino sejam o mesmo, mas para
      return 0 + acc_cost                                                       # outros problemas, pode ser necessário alterar essa função tabelando o custo entre as posições do mapa.
    else:                                                                       # retorna o custo até aqui mais o custo desse movimento entre esses dois pontos do mapa
      return custo_mov + acc_cost

def a_star(start, goal):                                                        # implementação da função A*
    f = cost_function(0, start, start) + heuristic(start, goal)                 # Calcula a estimativa de custo inicial
    heap = [(f, cost_function(0, start, start), start, [])]                     # Adiciona na pilha o primeiro dado
    visited = set()                                                             # Cria a lista de nós visitados
    while heap:                                                                 # Enquanto existirem elementos na pilha
        f, cost, current, path = heapq.heappop(heap)                            # Desempilha
        if current in visited:                                                  # Verifica se o nó já foi visitado (se está na lista de visitados)
            continue                                                            # Se sim, passa para o próximo elemento da pilha
        path = path + [current]                                                 # Se não, adiciona o nó atual ao path
        if current == goal:                                                     # Verifica se o nó atual é o objetivo
            return path                                                         # Se sim, retorna o caminho até o objetivo
        visited.add(current)                                                    # Adiciona o nó atual à lista de visitados
        for neighbor in neighbors(current):                                     # Para cada vizinho do nó atual (caminhos possíveis)
            f = cost_function(cost, neighbor, current) + heuristic(neighbor, goal) # Calcula o custo total desse nó vizinho
            heapq.heappush(heap, (f, cost_function(cost, neighbor, current), neighbor, path)) # Adiciona o novo nó a pilha
    return None                                                                 # Se não encotrar uma solução, retorna nada"""),
    ("markdown", "ZwEUjvqc3CSa", """# Funções auxiliares para o Gym"""),
    ("code", "Eap4DGMP3GzH", """def to_action(curr, next):                                                      # Função que mapeia posições para ações do Gym
    dx = next[0] - curr[0]
    dy = next[1] - curr[1]
    if dx == -1: return 3  # cima
    if dx == 1: return 1   # baixo
    if dy == -1: return 0  # esquerda
    if dy == 1: return 2   # direita"""),
    ("markdown", "NMavRJvP2mCM", """# Código Principal"""),
    ("code", "UJRWegR12pP5", """start_pos = find_pos('S')                                                       # Localiza a posição inicial no mapa
goal_pos = find_pos('G')                                                        # Localiza a posição final no mapa

path = a_star(start_pos, goal_pos)                                              # Executar o A* da posição inicial ao objetivo e retorna o caminho encontrado

# Movimenta o agente conforme o caminho encontrado
env.reset()
for i in range(1, len(path)):                                                   # Executar todas as ações do caminho
    action = to_action(path[i-1], path[i])                                      # Determina a ação tomada entre duas posições do caminho
    env.step(action)                                                            # Executa a ação no ambiente
    frames.append(env.render())                                                 # Adiciona a imagem atual do mapa à lista de frames
env.close()                                                                     # Fecha o ambiente

# Criar e exibir GIF do movimento do agente no ambiente
imageio.mimsave("Walk.gif", frames, duration=0.5)                               # Gera um gif a partir das imagens geradas de todas as tentativas
display(Image(filename="Walk.gif"))                                             # Exibe o gif gerado"""),
]

# Células acrescentadas para o exercício: extensão mínima sobre o notebook-base.
ADICIONADAS: list[tuple[str, str, str]] = [
    ("markdown", "adaptacao-1", """# Adaptação solicitada no exercício (slides 33–36)

As células acima são as do notebook-base. Para o exercício, basta acrescentar custos
variáveis às células: **terreno**, **risco policial** e **tráfego**, conforme o slide 34.
O nó de busca passa a guardar explicitamente **estado, pai, ação e g(n)** (slide 35).

O mapa-base continua o mesmo. Nele, os buracos deixam um corredor quase único, de modo
que as rotas com e sem custos coincidem; a diferença aparece nos lagos aleatórios
usados nos experimentos do relatório.
"""),
    ("code", "adaptacao-2", """from dataclasses import dataclass
from itertools import count
from typing import Optional

import pandas as pd

@dataclass(frozen=True)
class No:
    estado: tuple
    pai: Optional["No"]
    acao: Optional[str]
    g: float
    h: float
    f: float


def vizinhos_com_acao(pos):
    for nome, (dx, dy), acao_gym in (
        ("cima", (-1, 0), 3), ("baixo", (1, 0), 1),
        ("esquerda", (0, -1), 0), ("direita", (0, 1), 2),
    ):
        nx, ny = pos[0] + dx, pos[1] + dy
        if 0 <= nx < n_rows and 0 <= ny < n_cols and mapa[nx][ny] != 'H':
            yield nome, (nx, ny), acao_gym


def custo_entrada(mundo, pos, modelo="completo"):
    i, j = pos
    if modelo == "uniforme":
        return 1
    total = int(mundo["terreno"][i, j])
    if modelo in ("terreno+risco", "completo"):
        total += 2 * int(mundo["risco"][i, j])
    if modelo == "completo":
        total += 2 * int(mundo["trafego"][i, j])
    return total


def a_star_com_custos(mundo, inicio, objetivo, modelo="completo", w=1.0, traco=False):
    objetivo = tuple(objetivo)
    raiz = No(tuple(inicio), None, None, 0, heuristic(inicio, objetivo), w * heuristic(inicio, objetivo))
    serial = count()
    heap = [(raiz.f, raiz.h, next(serial), raiz)]
    melhor_g = {tuple(inicio): 0}
    fechados, passos = set(), []

    while heap:
        _, _, _, atual = heapq.heappop(heap)
        if atual.g != melhor_g.get(atual.estado):
            continue
        if traco:
            passos.append((atual.estado, atual.g, atual.h, atual.f, sorted(fechados)))
        if atual.estado == objetivo:
            caminho, no = [], atual
            while no is not None:
                caminho.append(no.estado)
                no = no.pai
            caminho.reverse()
            custo = sum(custo_entrada(mundo, c) for c in caminho[1:])
            return dict(caminho=caminho, custo=custo, expandidos=len(passos), passos=passos)
        fechados.add(atual.estado)
        for acao, destino, _ in vizinhos_com_acao(atual.estado):
            if destino in fechados:
                continue
            novo_g = atual.g + custo_entrada(mundo, destino, modelo)
            if destino in melhor_g and novo_g >= melhor_g[destino]:
                continue
            melhor_g[destino] = novo_g
            filho = No(destino, atual, acao, novo_g, heuristic(destino, objetivo),
                       novo_g + w * heuristic(destino, objetivo))
            heapq.heappush(heap, (filho.f, filho.h, next(serial), filho))
    return dict(caminho=[], custo=float("inf"), expandidos=len(passos), passos=passos)


rng = np.random.default_rng(0)
mundo = {
    "mapa": mapa,
    "terreno": rng.integers(1, 5, (n_rows, n_cols)),
    "risco": rng.integers(0, 4, (n_rows, n_cols)),
    "trafego": rng.integers(0, 4, (n_rows, n_cols)),
}
ru = a_star_com_custos(mundo, start_pos, goal_pos, modelo="uniforme")
rc = a_star_com_custos(mundo, start_pos, goal_pos, modelo="completo")
print("Distância pura : custo real", ru["custo"], "em", len(ru["caminho"]) - 1, "passos")
print("Custo completo : custo real", rc["custo"], "em", len(rc["caminho"]) - 1, "passos")
print("Mesma rota no mapa-base:", ru["caminho"] == rc["caminho"])"""),
    ("code", "adaptacao-3", """fig, eixos = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, resultado, titulo in ((eixos[0], ru, "Distância pura"),
                              (eixos[1], rc, "Custo completo")):
    ax.imshow(mundo["terreno"], cmap="YlOrRd")
    xs, ys = zip(*resultado["caminho"])
    ax.plot(xs, ys, color="#0072B2", lw=2)
    ax.set_title(f"{titulo} — custo {resultado['custo']}")
    ax.set_xticks(range(n_cols)); ax.set_yticks(range(n_rows))
    ax.tick_params(labelsize=6)
    for i in range(n_rows):
        for j in range(n_cols):
            if mapa[i][j] == 'H':
                ax.text(j, i, "x", ha="center", va="center", color="white", weight="bold")
plt.tight_layout()"""),
    ("code", "adaptacao-4", """resultados_w = []
otimo = a_star_com_custos(mundo, start_pos, goal_pos, "completo", 0)["custo"]
for w in (1, 2, 4, 8, 16, 32):
    r = a_star_com_custos(mundo, start_pos, goal_pos, "completo", float(w), traco=True)
    resultados_w.append((w, r["expandidos"], r["custo"], 100 * (r["custo"] - otimo) / otimo))

pd.DataFrame(resultados_w, columns=["w", "expandidos", "custo", "gap (%)"])"""),
    ("markdown", "adaptacao-5", """# Conclusões

- O notebook-base foi preservado: mesmo mapa, ambiente determinístico e GIF `Walk.gif`.
- Manhattan continua admissível porque o custo mínimo de entrada é 1.
- Aumentar `w` reduz expansões, mas pode destruir a optimalidade.
- Próximos passos: heurísticas que considerem terreno, risco e tráfego, e o modo
  estocástico do Gymnasium (`is_slippery=True`).

Relatório e código: https://github.com/ShinigameBR/atividade-deslocamento-no-mundo-2
"""),
]

TODAS = ORIGINAL + ADICIONADAS

NB = {
    "cells": [
        {
            "cell_type": tipo,
            "metadata": {"id": ident},
            **(
                {"source": codigo.splitlines(keepends=True), "execution_count": None, "outputs": []}
                if tipo == "code"
                else {"source": codigo.splitlines(keepends=True)}
            ),
        }
        for tipo, ident, codigo in TODAS
    ],
    "metadata": {
        "colab": {"provenance": [], "collapsed_sections": ["ZwEUjvqc3CSa"]},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}


def main() -> None:
    destino = RAIZ / "notebooks" / "LagoCongelado_Astar.ipynb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(NB, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Notebook gravado em", destino, f"({len(TODAS)} células)")


if __name__ == "__main__":
    main()
