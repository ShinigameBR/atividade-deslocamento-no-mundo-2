"""Busca A* genérica sobre o grid do lago congelado.

Cada nó da árvore de busca guarda explicitamente os quatro componentes
indicados no slide 35 da aula 27: ``estado``, ``pai``, ``acao`` e
``g(n)``.  A prioridade é ``f(n) = g(n) + w · h(n)``; com ``w = 1`` temos
o A* clássico e com ``w = 0`` temos Dijkstra.
"""

from __future__ import annotations

import heapq
import time
from dataclasses import dataclass, field
from itertools import count
from typing import Callable, Optional

from cenarios import Cenario

Celula = tuple[int, int]


@dataclass(frozen=True)
class No:
    """Nó da árvore de busca (slide 35)."""

    estado: Celula
    pai: Optional["No"]
    acao: Optional[str]
    g: float
    h: float
    f: float


@dataclass
class Filho:
    """Registro de um sucessor gerado durante uma expansão."""

    estado: Celula
    acao: str
    custo_arco: float
    g: float
    h: float
    f: float
    situacao: str


@dataclass
class Passo:
    """Uma iteração completa de ``removeLowestF()``."""

    numero: int
    removido: Celula
    g: float
    h: float
    f: float
    filhos: list[Filho] = field(default_factory=list)
    aberto: list[tuple[Celula, float]] = field(default_factory=list)
    fechado: list[Celula] = field(default_factory=list)
    eh_objetivo: bool = False


@dataclass
class Resultado:
    """Saída da busca, com métricas e traço completo."""

    cenario: str
    algoritmo: str
    caminho: list[Celula]
    custo_planejado: float
    custo_real: float
    expandidos: int
    gerados: int
    ignorados: int
    tempo_ms: float
    passos: list[Passo]
    modelo: str
    peso: float

    @property
    def comprimento(self) -> int:
        return max(0, len(self.caminho) - 1)

    @property
    def sucesso(self) -> bool:
        return bool(self.caminho)


def manhattan(cenario: Cenario, celula: Celula) -> int:
    """Distância de Manhattan até o objetivo (mínimo 1 por passo)."""
    x, y = celula
    gx, gy = cenario.objetivo
    return abs(x - gx) + abs(y - gy)


def executar_astar(
    cenario: Cenario,
    *,
    modelo: str = "uniforme",
    peso: float = 1.0,
    algoritmo: str | None = None,
    registrar_traço: bool = True,
) -> Resultado:
    """Executa A* (ou Dijkstra/guloso, conforme ``peso``) no cenário.

    ``modelo`` define o custo usado no planejamento; ``peso`` multiplica a
    heurística.  O custo real do caminho encontrado é sempre recalculado
    com o modelo completo, para que algoritmos com modelos diferentes
    possam ser comparados de forma justa.
    """

    t0 = time.perf_counter()
    rotulo = algoritmo or _rotulo(modelo, peso)
    h: Callable[[Celula], int] = lambda celula: manhattan(cenario, celula)
    custo: Callable[[Celula], int] = lambda celula: cenario.custo_modelo(celula, modelo)

    no_inicial = No(cenario.inicio, None, None, 0, h(cenario.inicio), peso * h(cenario.inicio))

    fila: list[tuple[float, float, int, No]] = []
    serial = count()
    heapq.heappush(fila, (no_inicial.f, no_inicial.h, next(serial), no_inicial))
    melhor_g: dict[Celula, float] = {cenario.inicio: 0}
    nos: dict[Celula, No] = {cenario.inicio: no_inicial}
    fechados: set[Celula] = set()
    passos: list[Passo] = []
    gerados = 0
    ignorados = 0
    expandidos = 0

    while fila:
        _, _, _, atual = heapq.heappop(fila)
        # Entrada obsoleta: já existe um caminho melhor para este estado.
        if atual.g != melhor_g.get(atual.estado):
            continue
        expandidos += 1

        passo = Passo(
            numero=len(passos) + 1,
            removido=atual.estado,
            g=atual.g,
            h=atual.h,
            f=atual.f,
        )
        if registrar_traço:
            passo.aberto = [
                (no.estado, no.f) for _, _, _, no in sorted(
                    fila, key=lambda item: (item[0], item[1], item[2])
                )
            ]
            passo.fechado = sorted(fechados)

        if atual.estado == cenario.objetivo:
            passo.eh_objetivo = True
            if registrar_traço:
                passos.append(passo)
            return _resultado(
                cenario, rotulo, atual, modelo, peso, passos, gerados,
                ignorados, expandidos, inicio_tempo=t0,
            )

        fechados.add(atual.estado)
        for acao, destino in cenario.vizinhos(atual.estado):
            if destino in fechados:
                ignorados += 1
                if registrar_traço:
                    passo.filhos.append(Filho(destino, acao, 0, 0, 0, 0, "já em CLOSED"))
                continue
            gerados += 1
            ja_conhecido = destino in melhor_g
            novo_g = atual.g + custo(destino)
            novo_h = h(destino)
            novo_f = novo_g + peso * novo_h
            if destino in melhor_g and novo_g >= melhor_g[destino]:
                ignorados += 1
                if registrar_traço:
                    passo.filhos.append(
                        Filho(destino, acao, custo(destino), novo_g, novo_h, novo_f,
                              "g não melhorou")
                    )
                continue
            melhor_g[destino] = novo_g
            filho = No(destino, atual, acao, novo_g, novo_h, novo_f)
            nos[destino] = filho
            heapq.heappush(fila, (novo_f, novo_h, next(serial), filho))
            if registrar_traço:
                situacao = "relaxado" if ja_conhecido else "inserido"
                passo.filhos.append(
                    Filho(destino, acao, custo(destino), novo_g, novo_h, novo_f, situacao)
                )

        if registrar_traço:
            passos.append(passo)

    # OPEN esvaziou sem alcançar o objetivo.
    return Resultado(
        cenario=cenario.nome,
        algoritmo=rotulo,
        caminho=[],
        custo_planejado=float("inf"),
        custo_real=float("inf"),
        expandidos=expandidos,
        gerados=gerados,
        ignorados=ignorados,
        tempo_ms=(time.perf_counter() - t0) * 1000,
        passos=passos,
        modelo=modelo,
        peso=peso,
    )


def _rotulo(modelo: str, peso: float) -> str:
    if peso == 0:
        return "Dijkstra"
    if peso == 1:
        return "A* (h = Manhattan)"
    if peso > 1:
        return f"A* (w = {peso:g})"
    return f"A* (w = {peso:g})"


def _resultado(
    cenario: Cenario,
    rotulo: str,
    no: No,
    modelo: str,
    peso: float,
    passos: list[Passo],
    gerados: int,
    ignorados: int,
    expandidos: int,
    *,
    inicio_tempo: float,
) -> Resultado:
    caminho: list[Celula] = []
    atual: Optional[No] = no
    while atual is not None:
        caminho.append(atual.estado)
        atual = atual.pai
    caminho.reverse()
    return Resultado(
        cenario=cenario.nome,
        algoritmo=rotulo,
        caminho=caminho,
        custo_planejado=no.g,
        custo_real=float(sum(cenario.custo_real(celula) for celula in caminho[1:])),
        expandidos=expandidos,
        gerados=gerados,
        ignorados=ignorados,
        tempo_ms=(time.perf_counter() - inicio_tempo) * 1000,
        passos=passos,
        modelo=modelo,
        peso=peso,
    )


def reconstruir_caminho(no: No) -> list[Celula]:
    """Utilitário público para recuperar a cadeia de pais."""
    caminho: list[Celula] = []
    while no is not None:
        caminho.append(no.estado)
        no = no.pai  # type: ignore[assignment]
    return caminho[::-1]
