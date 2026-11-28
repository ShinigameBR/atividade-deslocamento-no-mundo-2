"""Bateria de experimentos, métricas e verificações teóricas."""

from __future__ import annotations

from dataclasses import asdict, replace
from statistics import mean, stdev
from typing import Iterable

from astar import executar_astar, manhattan
from cenarios import (
    Cenario,
    cenario_aleatorio,
    cenario_colab,
    cenario_gymnasium,
    cenario_slide,
)

SEMENTES = tuple(range(10))

# (algoritmo, modelo de planejamento, peso da heurística).  O marcador
# ``__grupo__`` é substituído pelo modelo de custo do grupo.
CONFIGURACOES: tuple[tuple[str, str, float], ...] = (
    ("Distância pura (custo uniforme)", "uniforme", 1.0),
    ("Dijkstra (h = 0)", "__grupo__", 0.0),
    ("A* (h = Manhattan)", "__grupo__", 1.0),
    ("A* (w = 1,5)", "__grupo__", 1.5),
    ("A* (w = 2)", "__grupo__", 2.0),
    ("A* (w = 3)", "__grupo__", 3.0),
    ("Guloso (só h)", "__grupo__", 1.0e9),
)

MODELO_POR_GRUPO = {
    "S1": "uniforme",
    "S2": "uniforme",
    "S3": "terreno",
    "S4": "terreno+risco",
    "S5": "completo",
    "S6": "completo",
    "S7": "completo",
    "S8": "completo",
}


def cenarios_experimento() -> list[tuple[str, list[Cenario]]]:
    """Devolve os grupos de cenários, cada um com suas repetições."""
    grupos: list[tuple[str, list[Cenario]]] = [
        ("S1 — slide 4x4, sem custos", [cenario_slide()]),
        ("S2 — FrozenLake8x8-v1, sem custos", [cenario_gymnasium("FrozenLake8x8-v1")]),
        (
            "S3 — 8x8 com terreno",
            [cenario_aleatorio(f"S3-s{s}", 8, s) for s in SEMENTES],
        ),
        (
            "S4 — 8x8 com terreno + risco",
            [cenario_aleatorio(f"S4-s{s}", 8, s) for s in SEMENTES],
        ),
        (
            "S5 — 8x8 com terreno + risco + tráfego",
            [cenario_aleatorio(f"S5-s{s}", 8, s) for s in SEMENTES],
        ),
        (
            "S6 — 16x16 com todos os custos",
            [cenario_aleatorio(f"S6-s{s}", 16, s) for s in SEMENTES],
        ),
        (
            "S7 — 8x8 com início/meta variáveis",
            [
                cenario_aleatorio(
                    f"S7-s{s}", 8, s, inicio=(0, 7), objetivo=(7, 0)
                )
                for s in SEMENTES
            ],
        ),
        (
            "S8 — mapa do notebook-base (Colab)",
            [
                cenario_colab(usar_custos=True, semente=s)
                for s in SEMENTES
            ],
        ),
    ]
    return grupos


def custo_otimo(cenario: Cenario) -> float:
    """Custo ótimo no modelo completo, obtido com Dijkstra."""
    resultado = executar_astar(
        cenario, modelo="completo", peso=0, registrar_traço=False
    )
    return resultado.custo_real


def avaliar(
    cenario: Cenario,
    algoritmo: str,
    modelo: str,
    peso: float,
    otimo: float,
) -> dict:
    """Executa uma configuração e devolve uma linha de métricas."""
    r = executar_astar(
        cenario, modelo=modelo, peso=peso, algoritmo=algoritmo,
        registrar_traço=False,
    )
    return {
        "grupo": cenario.nome.split("-")[0],
        "cenario": cenario.nome,
        "semente": cenario.semente,
        "tamanho": cenario.largura,
        "algoritmo": algoritmo,
        "modelo": modelo,
        "peso": peso,
        "sucesso": r.sucesso,
        "custo_real": r.custo_real if r.sucesso else None,
        "custo_otimo": otimo,
        "gap_pct": (
            100 * (r.custo_real - otimo) / otimo if r.sucesso and otimo else None
        ),
        "expandidos": r.expandidos,
        "gerados": r.gerados,
        "tempo_ms": r.tempo_ms,
        "comprimento": r.comprimento,
        "nos_modelo": len(cenario.buracos),
    }


def executar_tudo() -> tuple[list[dict], dict]:
    """Executa todos os grupos e devolve (linhas, resumo agregado)."""
    linhas: list[dict] = []
    resumo: dict = {"grupos": {}, "tradeoff": [], "escalabilidade": [], "verificacao": {}}

    for nome_grupo, cenarios in cenarios_experimento():
        grupo = nome_grupo[:2]
        modelo_grupo = MODELO_POR_GRUPO[grupo]
        linhas_grupo: list[dict] = []
        for cenario in cenarios:
            otimo = custo_otimo(cenario)
            configs = [
                (algoritmo, modelo_grupo if modelo == "__grupo__" else modelo, peso)
                for algoritmo, modelo, peso in CONFIGURACOES
            ]
            for algoritmo, modelo, peso in configs:
                linhas_grupo.append(
                    avaliar(cenario, algoritmo, modelo, peso, otimo)
                )
        linhas.extend(linhas_grupo)
        resumo["grupos"][nome_grupo] = agregar(linhas_grupo)

    # Estudo do peso da heurística em um único cenário (semente 8 de S5),
    # escolhida por apresentar ao mesmo tempo um bom ganho de expansões e
    # uma clara perda de optimalidade para pesos altos.
    cenario = next(
        c for nome, cenarios in cenarios_experimento()
        if nome.startswith("S5") for c in cenarios if c.semente == 8
    )
    otimo = custo_otimo(cenario)
    for peso in (1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0):
        r = executar_astar(
            cenario, modelo="completo", peso=peso, registrar_traço=False
        )
        resumo["tradeoff"].append(
            {
                "peso": peso,
                "custo_real": r.custo_real,
                "gap_pct": 100 * (r.custo_real - otimo) / otimo,
                "expandidos": r.expandidos,
                "comprimento": r.comprimento,
            }
        )

    # Estudo de escalabilidade: 4, 8, 16, 24 e 32.
    for tamanho in (4, 8, 16, 24, 32):
        for semente in range(3):
            c = cenario_aleatorio(f"ESC-{tamanho}-s{semente}", tamanho, semente)
            for algoritmo, modelo, peso in (
                ("Dijkstra (h = 0)", "completo", 0.0),
                ("A* (h = Manhattan)", "completo", 1.0),
                ("A* (w = 2)", "completo", 2.0),
            ):
                r = executar_astar(
                    c, modelo=modelo, peso=peso, registrar_traço=False
                )
                resumo["escalabilidade"].append(
                    {
                        "tamanho": tamanho,
                        "semente": semente,
                        "algoritmo": algoritmo,
                        "expandidos": r.expandidos,
                        "custo_real": r.custo_real,
                        "tempo_ms": r.tempo_ms,
                    }
                )

    resumo["verificacao"] = verificar_heuristica(
        cenario_colab(usar_custos=True, semente=0)
    )
    return linhas, resumo


def agregar(linhas: list[dict]) -> list[dict]:
    """Média e desvio padrão por algoritmo dentro de um grupo."""
    por_algoritmo: dict[str, list[dict]] = {}
    for linha in linhas:
        por_algoritmo.setdefault(linha["algoritmo"], []).append(linha)
    saida: list[dict] = []
    for algoritmo, registros in por_algoritmo.items():
        def stat(campo: str) -> tuple[float, float]:
            valores = [r[campo] for r in registros if r[campo] is not None]
            if not valores:
                return float("nan"), float("nan")
            return mean(valores), stdev(valores) if len(valores) > 1 else 0.0

        custo, custo_sd = stat("custo_real")
        expandidos, exp_sd = stat("expandidos")
        gap, gap_sd = stat("gap_pct")
        saida.append(
            {
                "algoritmo": algoritmo,
                "custo_medio": custo,
                "custo_sd": custo_sd,
                "expandidos_medio": expandidos,
                "expandidos_sd": exp_sd,
                "gap_medio": gap,
                "gap_sd": gap_sd,
                "n": len(registros),
            }
        )
    return saida


def verificar_heuristica(cenario: Cenario, amostra: int = 12) -> dict:
    """Checa admissibilidade e consistência no modelo de custo completo."""
    celulas = [
        (x, y)
        for y in range(cenario.altura)
        for x in range(cenario.largura)
        if cenario.passavel((x, y))
    ]
    passo = max(1, len(celulas) // amostra)
    amostradas = celulas[::passo]
    if cenario.objetivo not in amostradas:
        amostradas.append(cenario.objetivo)

    admissiveis = 0
    violacoes: list[dict] = []
    for celula in amostradas:
        derivado = replace(cenario, inicio=celula)
        r = executar_astar(
            derivado, modelo="completo", peso=0, registrar_traço=False
        )
        h = manhattan(cenario, celula)
        if h <= r.custo_real:
            admissiveis += 1
        else:
            violacoes.append(
                {"celula": celula, "h": h, "custo_real": r.custo_real}
            )

    consistentes = 0
    arestas = 0
    for celula in celulas:
        for acao, viz in cenario.vizinhos(celula):
            arestas += 1
            if manhattan(cenario, celula) <= cenario.custo_real(viz) + manhattan(cenario, viz):
                consistentes += 1

    return {
        "celulas_amostradas": len(amostradas),
        "admissiveis": admissiveis,
        "violacoes_admissibilidade": violacoes,
        "arestas_verificadas": arestas,
        "consistentes": consistentes,
    }


def traco_slide() -> str:
    """Markdown com o traço completo do exemplo 4x4 da aula."""
    cenario = cenario_slide()
    r = executar_astar(cenario, modelo="uniforme")
    linhas = [
        "# Traço completo — slide da aula 27 (4x4, custo uniforme)",
        "",
        f"Caminho: {' → '.join(str(c) for c in r.caminho)}  ·  custo = {r.custo_real:g}",
        "",
        "| It. | Removido | g | h | f | Filhos gerados | OPEN após (f) | CLOSED |",
        "|---:|---|---:|---:|---:|---|---|---|",
    ]
    for passo in r.passos:
        filhos = ", ".join(
            f"{f.estado}({f.acao},g={f.g:g},h={f.h:g},f={f.f:g},{f.situacao})"
            for f in passo.filhos
        ) or "—"
        aberto = ", ".join(f"{estado}:{f:g}" for estado, f in passo.aberto) or "—"
        fechado = ", ".join(str(c) for c in passo.fechado) or "—"
        linhas.append(
            f"| {passo.numero} | {passo.removido} | {passo.g:g} | {passo.h:g} | "
            f"{passo.f:g} | {filhos} | {aberto} | {fechado} |"
        )
    return "\n".join(linhas) + "\n"


def serializar(resumo: dict) -> dict:
    """Converte tipos NumPy/Path em tipos nativos para JSON."""
    return asdict(resumo) if hasattr(resumo, "__dataclass_fields__") else resumo
