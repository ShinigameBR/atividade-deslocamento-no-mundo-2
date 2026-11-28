"""Cenários do lago congelado para os experimentos com A*.

O grid segue a convenção dos slides da aula 27: uma célula é o par
``(x, y)`` (coluna, linha).  A cada célula são associados três atributos
que alimentam o custo de entrada:

* ``terreno``: 1 = asfalto, 2 = pedregulho, 3 = barro, 4 = areia;
* ``risco``: 0..3, quantidade de ocorrências policiais na região;
* ``trafego``: 0..3, intensidade do tráfego.

O custo de entrar em uma célula é sempre >= 1; isso garante que a
distância de Manhattan continua sendo uma heurística admissível mesmo
quando as variações de custo estão ativas.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable

import numpy as np

# Mapas oficiais do Gymnasium (is_slippery=False).  Mantidos como texto
# para que o módulo funcione mesmo sem a biblioteca instalada.
# Mapa do notebook-base distribuído pelo professor (Pratica_2_Completa.ipynb,
# link do último slide da aula 27).  S em (0,7) e G em (7,7) na convenção
# (linha, coluna) do notebook; aqui convertemos para (x, y) = (coluna, linha).
MAPA_COLAB: tuple[str, ...] = (
    "FFFFFFFS",
    "FHFHHHHH",
    "FHFFHFFF",
    "FHHFFFHF",
    "FHFHHHFF",
    "FHFFFHFH",
    "FHFHFHHH",
    "FFFHFFFG",
)

MAPAS_GYMNASIUM: dict[str, tuple[str, ...]] = {
    "FrozenLake-v1": (
        "SFFF",
        "FHFH",
        "FFFH",
        "HFFG",
    ),
    "FrozenLake8x8-v1": (
        "SFFFFFFF",
        "FFFFFFFF",
        "FFFHFFFF",
        "FFFFFHFF",
        "FFFHFFFF",
        "FHHFFFHF",
        "FHFFHFPG",
        "HFFHFHFH",
    ),
}

# A grafia oficial do mapa 8x8 usa 'P' para o poço da linha 6; o Gymnasium
# interpreta qualquer caractere diferente de S/F/G/H como gelo.  Aqui 'P'
# é tratado como gelo, exatamente como na implementação do ambiente.

NOMES_TERRENO = {1: "asfalto", 2: "pedregulho", 3: "barro", 4: "areia"}
DIRECOES: tuple[tuple[str, int, int], ...] = (
    ("N", 0, -1),
    ("S", 0, 1),
    ("L", -1, 0),
    ("O", 1, 0),
)


@dataclass(frozen=True)
class Cenario:
    """Descrição completa de um lago congelado."""

    nome: str
    largura: int
    altura: int
    inicio: tuple[int, int]
    objetivo: tuple[int, int]
    buracos: frozenset[tuple[int, int]]
    terreno: np.ndarray
    risco: np.ndarray
    trafego: np.ndarray
    semente: int

    def dentro(self, celula: tuple[int, int]) -> bool:
        x, y = celula
        return 0 <= x < self.largura and 0 <= y < self.altura

    def passavel(self, celula: tuple[int, int]) -> bool:
        return self.dentro(celula) and celula not in self.buracos

    def vizinhos(self, celula: tuple[int, int]) -> Iterable[tuple[str, tuple[int, int]]]:
        """Vizinhos 4-conectados, na ordem fixa N, S, L, O."""
        x, y = celula
        for acao, dx, dy in DIRECOES:
            destino = (x + dx, y + dy)
            if self.passavel(destino):
                yield acao, destino

    def custo_entrada(
        self,
        celula: tuple[int, int],
        *,
        usar_terreno: bool = True,
        usar_risco: bool = False,
        usar_trafego: bool = False,
    ) -> int:
        """Custo de entrar em ``celula`` conforme as variáveis ativas."""
        x, y = celula
        total = 1
        if usar_terreno:
            total += int(self.terreno[y, x]) - 1
        if usar_risco:
            total += 2 * int(self.risco[y, x])
        if usar_trafego:
            total += 2 * int(self.trafego[y, x])
        return total

    def custo_modelo(self, celula: tuple[int, int], modelo: str) -> int:
        """Custo segundo um dos modelos usados no planejamento."""
        if modelo == "uniforme":
            return 1
        if modelo == "terreno":
            return self.custo_entrada(celula, usar_terreno=True)
        if modelo == "terreno+risco":
            return self.custo_entrada(celula, usar_terreno=True, usar_risco=True)
        if modelo == "completo":
            return self.custo_entrada(
                celula, usar_terreno=True, usar_risco=True, usar_trafego=True
            )
        raise ValueError(f"modelo de custo desconhecido: {modelo}")

    def custo_real(self, celula: tuple[int, int]) -> int:
        """Custo usado para avaliar todos os caminhos (modelo completo)."""
        return self.custo_entrada(
            celula, usar_terreno=True, usar_risco=True, usar_trafego=True
        )


def do_mapa(
    nome: str,
    linhas: tuple[str, ...],
    *,
    usar_custos: bool = False,
    semente: int = 0,
) -> Cenario:
    """Converte um mapa textual (S/F/H/G) em :class:`Cenario`."""
    altura = len(linhas)
    largura = len(linhas[0])
    inicio = objetivo = None
    buracos: set[tuple[int, int]] = set()
    for y, linha in enumerate(linhas):
        if len(linha) != largura:
            raise ValueError("mapa com linhas de tamanhos diferentes")
        for x, simbolo in enumerate(linha):
            if simbolo == "S":
                inicio = (x, y)
            elif simbolo == "G":
                objetivo = (x, y)
            elif simbolo == "H":
                buracos.add((x, y))
    if inicio is None or objetivo is None:
        raise ValueError("mapa precisa ter S e G")

    rng = np.random.default_rng(semente)
    if usar_custos:
        terreno = rng.integers(1, 5, size=(altura, largura))
        risco = rng.integers(0, 4, size=(altura, largura))
        trafego = rng.integers(0, 4, size=(altura, largura))
    else:
        terreno = np.ones((altura, largura), dtype=int)
        risco = np.zeros((altura, largura), dtype=int)
        trafego = np.zeros((altura, largura), dtype=int)
    return Cenario(
        nome=nome,
        largura=largura,
        altura=altura,
        inicio=inicio,
        objetivo=objetivo,
        buracos=frozenset(buracos),
        terreno=terreno,
        risco=risco,
        trafego=trafego,
        semente=semente,
    )


def cenario_slide() -> Cenario:
    """Grid 4x4 sem buracos usado na explicação da aula 27."""
    linhas = ("SFFF", "FFFF", "FFFF", "FFFG")
    return do_mapa("slide-4x4", linhas)


def cenario_gymnasium(nome: str, *, usar_custos: bool = False, semente: int = 0) -> Cenario:
    """Cenário derivado de um ambiente Toy Text do Gymnasium."""
    return do_mapa(nome, MAPAS_GYMNASIUM[nome], usar_custos=usar_custos, semente=semente)


def cenario_colab(*, usar_custos: bool = False, semente: int = 0) -> Cenario:
    """Mapa 8x8 do notebook-base do Colab, com ou sem variações de custo."""
    return do_mapa(
        "S8-colab", MAPA_COLAB, usar_custos=usar_custos, semente=semente
    )


def cenario_aleatorio(
    nome: str,
    tamanho: int,
    semente: int,
    *,
    inicio: tuple[int, int] | None = None,
    objetivo: tuple[int, int] | None = None,
    densidade_buracos: float = 0.15,
    usar_custos: bool = True,
) -> Cenario:
    """Gera um lago com buracos, terrenos, risco e tráfego aleatórios."""
    rng = np.random.default_rng(semente)
    inicio = inicio or (0, 0)
    objetivo = objetivo or (tamanho - 1, tamanho - 1)
    buracos: set[tuple[int, int]] = set()
    for y in range(tamanho):
        for x in range(tamanho):
            if (x, y) in (inicio, objetivo):
                continue
            if rng.random() < densidade_buracos:
                buracos.add((x, y))
    if usar_custos:
        terreno = rng.integers(1, 5, size=(tamanho, tamanho))
        risco = rng.integers(0, 4, size=(tamanho, tamanho))
        trafego = rng.integers(0, 4, size=(tamanho, tamanho))
    else:
        terreno = np.ones((tamanho, tamanho), dtype=int)
        risco = np.zeros((tamanho, tamanho), dtype=int)
        trafego = np.zeros((tamanho, tamanho), dtype=int)
    return Cenario(
        nome=nome,
        largura=tamanho,
        altura=tamanho,
        inicio=inicio,
        objetivo=objetivo,
        buracos=frozenset(buracos),
        terreno=terreno,
        risco=risco,
        trafego=trafego,
        semente=semente,
    )


def custo_caminho(cenario: Cenario, caminho: list[tuple[int, int]]) -> int:
    """Soma o custo de entrada de cada célula após a inicial."""
    return sum(cenario.custo_real(celula) for celula in caminho[1:])


def com_mapa_base(cenario: Cenario, **mudancas) -> Cenario:
    """Cópia de um cenário com campos substituídos."""
    return replace(cenario, **mudancas)
