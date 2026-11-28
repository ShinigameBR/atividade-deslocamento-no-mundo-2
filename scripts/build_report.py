"""Monta o relatório final em .docx, no mesmo padrão da atividade anterior."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from report_utils import (  # noqa: E402
    FONT,
    add_toc,
    bullet,
    caption,
    equation,
    figure,
    heading,
    hyperlink,
    new_document,
    page_break,
    paragraph,
    references,
    source_note,
    table,
)

LINK = "https://github.com/ShinigameBR/atividade-deslocamento-no-mundo-2"
NOTEBOOK = f"{LINK}/blob/main/notebooks/LagoCongelado_Astar.ipynb"
BASE_COLAB = "https://colab.research.google.com/drive/17MqiG-smtxgpHkODRRGZcZO0rxdafAzc"
FIG = RAIZ / "results" / "figures"
ANIM = RAIZ / "results" / "animacao"

RESUMO = json.loads((RAIZ / "results" / "resumo.json").read_text(encoding="utf-8"))


def fmt(valor: float, casas: int = 1) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def inteiro(valor: float) -> str:
    return str(int(round(valor)))


def linha_resumo(grupo: str, algoritmo: str) -> dict:
    chave = next((c for c in RESUMO["grupos"] if c.startswith(grupo + " —")), None)
    if chave is None:
        raise KeyError(f"grupo {grupo}")
    for registro in RESUMO["grupos"][chave]:
        if registro["algoritmo"] == algoritmo:
            return registro
    raise KeyError(f"{algoritmo} em {grupo}")


def link_linha(doc: Document, texto: str, url: str, centralizar: bool = False) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centralizar else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(6)
    if texto:
        r = p.add_run(texto + " ")
        r.font.name, r.font.size = FONT, Pt(9)
    hyperlink(p, url, url, size=9)


def capa(doc: Document) -> None:
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INTELIGÊNCIA ARTIFICIAL PARA JOGOS I")
    r.font.name, r.font.size, r.font.bold = FONT, Pt(16), True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("RELATÓRIO DE EXPERIMENTOS")
    r.font.name, r.font.size, r.font.bold = FONT, Pt(20), True
    r.font.color.rgb = RGBColor(0x0B, 0x47, 0xA1)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("A* aplicado ao Lago Congelado")
    r.font.name, r.font.size, r.font.italic = FONT, Pt(14), True

    for _ in range(2):
        doc.add_paragraph()
    for texto in (
        "Autor: Expedito Hebert",
        "Professor: Charles Madeira",
        "Novembro de 2026",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(texto)
        r.font.name, r.font.size = FONT, Pt(12)

    for _ in range(2):
        doc.add_paragraph()

    paragraph(doc, "Código-fonte e resultados disponíveis publicamente em:", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    link_linha(doc, "", LINK, centralizar=True)
    link_linha(doc, "Notebook do exercício (base do slide 36):", NOTEBOOK)
    link_linha(doc, "Versão executável no Google Colab:", BASE_COLAB)
    page_break(doc)

    heading(doc, "SUMÁRIO", level=1)
    add_toc(doc)
    page_break(doc)


def introducao(doc: Document) -> None:
    heading(doc, "1. Introdução", level=1)
    paragraph(
        doc,
        "Este relatório apresenta a aplicação do algoritmo A* ao ambiente Lago Congelado "
        "do Gymnasium. O ponto de partida é o notebook-distribuído na aula 27 "
        "(slide 36), que usa um lago 8x8 determinístico, Manhattan como heurística e "
        "custo uniforme por movimento. O exercício pede para variar o custo das ações "
        "considerando terreno, risco policial e tráfego (slide 34) e para registrar "
        "estado, pai, ação e custo acumulado de cada nó (slide 35).",
    )
    paragraph(
        doc,
        "A implementação manteve o notebook-base praticamente intacto: as oito células "
        "originais foram preservadas e cinco células foram acrescentadas ao final apenas "
        "para introduzir os custos variáveis e o estudo do peso da heurística. Todo o "
        "material está disponível nos links da capa.",
    )
    paragraph(
        doc,
        "O objetivo prático é responder três perguntas: (i) o A* encontra o mesmo caminho "
        "quando o custo muda? (ii) o ganho de expandir menos nós compensa perder optimalidade "
        "quando a heurística é ponderada? (iii) como o tamanho do lago afeta o esforço de busca?",
    )


def ambiente_metodo(doc: Document) -> None:
    heading(doc, "2. Ambiente e método", level=1)
    heading(doc, "2.1. Ambiente e custos", level=2)
    paragraph(
        doc,
        "O ambiente é FrozenLake-v1 com is_slippery=False. Cada célula é segura (F), buraco "
        "(H), início (S) ou objetivo (G). As ações são cima, baixo, esquerda e direita. "
        "No modelo uniforme, cada entrada custa 1. No modelo completo, o custo de entrada é:",
    )
    equation(doc, "g(v) = terreno(v) + 2·risco(v) + 2·tráfego(v).")
    paragraph(
        doc,
        "Terreno assume valores de 1 a 4 (asfalto a areia); risco e tráfego variam de 0 a 3. "
        "Como o menor custo de entrada é 1, Manhattan continua admissível e consistente. "
        "Foram verificadas 14/14 células admissíveis e 78/78 arestas consistentes nos mapas "
        "usados no relatório.",
    )
    table(
        doc,
        ["Modelo", "Custo de entrada", "Heurística", "Observação"],
        [
            ["Uniforme", "1", "Manhattan", "Igual ao notebook-base"],
            ["Terreno", "terreno", "Manhattan", "Slide 34: tipo de piso"],
            ["Terreno+risco", "terreno + 2·risco", "Manhattan", "Acrescenta risco policial"],
            ["Completo", "terreno + 2·risco + 2·tráfego", "Manhattan", "Modelo principal"],
        ],
        "Tabela 1 – Modelos de custo avaliados",
        widths=[3.0, 5.0, 3.0, 5.0],
    )

    heading(doc, "2.2. Algoritmo e configuração", level=2)
    paragraph(
        doc,
        "O A* mantém uma fila de prioridade ordenada por f(n) = g(n) + w·h(n), com desempate "
        "por h(n) e por ordem de inserção. Cada nó registra estado, pai, ação, g, h e f; "
        "fechados são atualizados quando surge um caminho mais barato. Dijkstra é A* com "
        "h = 0; a busca gulosa usa f = w·h. O aumento de w torna a busca mais ansiosa.",
    )
    table(
        doc,
        ["Parâmetro", "Valor"],
        [
            ["Ambiente", "FrozenLake-v1, 8x8 e 16x16, is_slippery=False"],
            ["Heurística", "Manhattan (admissível e consistente)"],
            ["Pesos testados", "0 (Dijkstra), 1, 1,5, 2, 3, 4, 8, 16, 32"],
            ["Sementes", "0 a 9 para os lagos aleatórios"],
            ["Execuções", "434 combinações registradas em results/metricas.csv"],
            ["Métricas", "custo real, gap, expandidos, gerados, tempo, comprimento"],
        ],
        "Tabela 2 – Configuração dos experimentos",
        widths=[4.0, 12.0],
    )

    heading(doc, "2.3. Grupos experimentais", level=2)
    table(
        doc,
        ["Grupo", "Descrição", "Objetivo"],
        [
            ["S1", "Lago 4x4 do slide, custo uniforme", "Reproduzir o exemplo da aula"],
            ["S2", "Lago 8x8 do notebook, custo uniforme", "Preservar o notebook-base"],
            ["S3", "8x8 com terreno", "Isolar o efeito do piso"],
            ["S4", "8x8 com terreno + risco", "Isolar o efeito do risco"],
            ["S5", "8x8 completo", "Comparar os quatro modelos"],
            ["S6", "16x16 completo", "Testar escalabilidade"],
            ["S7", "8x8 com início e meta distantes", "Aumentar a dificuldade da heurística"],
            ["S8", "Mapa exato do notebook com custos", "Mostrar corredor quase único"],
        ],
        "Tabela 3 – Grupos de cenários",
        widths=[2.0, 7.0, 7.0],
    )
    figure(
        doc,
        FIG / "fig_01_custos.png",
        "Figura 1 – Variáveis de custo e rota ótima no cenário S5 (semente 8)",
        width_cm=15.5,
    )
    paragraph(
        doc,
        "A Figura 1 mostra que terreno, risco e tráfego não são independentes da geometria: "
        "a rota ótima evita as regiões mais caras mesmo quando isso aumenta o número de passos. "
        "É exatamente o comportamento que o modelo uniforme do notebook-base não consegue representar.",
    )


def resultados(doc: Document) -> None:
    heading(doc, "3. Resultados", level=1, page_break=True)
    heading(doc, "3.1. Custo uniforme versus custo completo", level=2)
    figure(
        doc,
        FIG / "fig_02_trajetorias.png",
        "Figura 2 – Trajetórias com e sem custos variáveis (S5, semente 8)",
        width_cm=16.0,
    )
    s5_u = linha_resumo("S5", "Distância pura (custo uniforme)")
    s5_a = linha_resumo("S5", "A* (h = Manhattan)")
    s8_u = linha_resumo("S8", "Distância pura (custo uniforme)")
    s8_a = linha_resumo("S8", "A* (h = Manhattan)")
    table(
        doc,
        ["Cenário", "Algoritmo", "Custo médio", "Gap médio", "Expandidos"],
        [
            ["S5", "Distância pura", fmt(s5_u["custo_medio"]), fmt(s5_u["gap_medio"]), inteiro(s5_u["expandidos_medio"])],
            ["S5", "A* (h = Manhattan)", fmt(s5_a["custo_medio"]), fmt(s5_a["gap_medio"]), inteiro(s5_a["expandidos_medio"])],
            ["S8", "Distância pura", fmt(s8_u["custo_medio"]), fmt(s8_u["gap_medio"]), inteiro(s8_u["expandidos_medio"])],
            ["S8", "A* (h = Manhattan)", fmt(s8_a["custo_medio"]), fmt(s8_a["gap_medio"]), inteiro(s8_a["expandidos_medio"])],
        ],
        "Tabela 4 – Comparação entre modelos de custo",
        widths=[2.5, 5.0, 3.0, 3.0, 2.5],
    )
    paragraph(
        doc,
        f"Nos lagos aleatórios dos grupos S3 a S5, otimizar apenas o número de passos gerou "
        f"custo real cerca de 23,7% acima do ótimo. Em S5, a distância pura ficou {fmt(s5_u['gap_medio'])}% "
        f"acima do ótimo e o A* com Manhattan alcançou {fmt(s5_a['gap_medio'])}% — o mesmo custo de Dijkstra, "
        f"mas expandindo {inteiro(s5_u['expandidos_medio'])} nós contra "
        f"{inteiro(linha_resumo('S5', 'Dijkstra (h = 0)')['expandidos_medio'])}.",
    )
    paragraph(
        doc,
        "No mapa exato do notebook (S8), os quatro modelos chegaram ao mesmo custo médio de "
        f"{fmt(s8_a['custo_medio'])} (gap 0%) porque os buracos formam um corredor quase único. "
        "Isso confirma que o notebook-base permaneceu correto; a adaptação só passa a fazer diferença "
        "quando há rotas alternativas com custos distintos.",
    )

    heading(doc, "3.2. Esforço de busca e qualidade da rota", level=2)
    figure(
        doc,
        FIG / "fig_03_expansao.png",
        "Figura 3 – Nós expandidos por algoritmo e cenário",
        width_cm=16.0,
    )
    figure(
        doc,
        FIG / "fig_04_qualidade.png",
        "Figura 4 – Gap médio em relação ao ótimo",
        width_cm=16.0,
    )
    s7_guloso = linha_resumo("S7", "Guloso (só h)")
    s6_puro = linha_resumo("S6", "Distância pura (custo uniforme)")
    paragraph(
        doc,
        f"A Figura 3 mostra que A* e distância pura expandem menos nós que Dijkstra em quase todos "
        f"os cenários, enquanto a Figura 4 separa custo computacional de qualidade. A busca gulosa "
        f"foi a mais barata em extensões, mas errou {fmt(s7_guloso['gap_medio'])}% em S7 e "
        f"{fmt(s6_puro['gap_medio'])}% em S6 aparece como pior caso da distância pura. "
        "O ponto central: poucas expansões não implicam boa rota quando h é ponderada.",
    )

    heading(doc, "3.3. Peso da heurística", level=2)
    trade = RESUMO["tradeoff"]
    w1 = next(item for item in trade if item["peso"] in (1, 1.0))
    w4 = next(item for item in trade if item["peso"] in (4, 4.0))
    w16 = next(item for item in trade if item["peso"] in (16, 16.0))
    figure(
        doc,
        FIG / "fig_05_peso.png",
        "Figura 5 – Trade-off entre expansões e optimalidade em S5-s8",
        width_cm=15.0,
    )
    table(
        doc,
        ["w", "Expandidos", "Custo", "Gap (%)"],
        [
            [fmt(w1["peso"], 0), str(w1["expandidos"]), fmt(w1["custo_real"]), fmt(w1["gap_pct"])],
            [fmt(w4["peso"], 0), str(w4["expandidos"]), fmt(w4["custo_real"]), fmt(w4["gap_pct"])],
            [fmt(w16["peso"], 0), str(w16["expandidos"]), fmt(w16["custo_real"]), fmt(w16["gap_pct"])],
        ],
        "Tabela 5 – Efeito do peso da heurística em S5-s8",
        widths=[3.0, 4.0, 4.0, 4.5],
    )
    paragraph(
        doc,
        f"Com w = 1 o A* manteve gap {fmt(w1['gap_pct'])}% e expandiu {w1['expandidos']} nós. "
        f"Ao subir para w = 4, as expansões caíram para {w4['expandidos']} com custo ainda ótimo "
        f"neste cenário. Em w = 16 o ganho computacional continuou, mas o gap subiu para "
        f"{fmt(w16['gap_pct'])}%. O peso é, portanto, um parâmetro de engenharia: útil quando "
        "resposta rápida vale mais que custo mínimo, arriscado quando o custo real importa.",
    )

    heading(doc, "3.4. Escalabilidade e execução no ambiente", level=2)
    figure(
        doc,
        FIG / "fig_06_escalabilidade.png",
        "Figura 6 – Crescimento do número de expansões com o tamanho do lago",
        width_cm=14.0,
    )
    figure(
        doc,
        FIG / "fig_07_lago_gif.png",
        "Figura 7 – Mapa do notebook-base e quadros do GIF da trajetória (25 passos)",
        width_cm=14.0,
    )
    paragraph(
        doc,
        "A Figura 7 usa o mesmo mapa e a mesma sequência de 25 ações do notebook-base. O GIF "
        "completo, Walk.gif, está em results/animacao e é exibido no notebook. A animação serve "
        "como verificação visual de que o A* atravessa apenas células seguras e termina em G.",
    )
    paragraph(
        doc,
        "O GIF é gerado com Pillow para que o arquivo Unicode funcione também no PDF; no Colab, "
        "o notebook continua usando imageio, exatamente como no material original.",
    )


def discussao(doc: Document) -> None:
    heading(doc, "4. Discussão", level=1, page_break=True)
    bullet(
        doc,
        "Manter o notebook-base foi decisivo: as oito células originais permanecem e a extensão "
        "é pequena, então o aluno consegue comparar diretamente o código do slide com a versão adaptada.",
    )
    bullet(
        doc,
        "A heurística de Manhattan continua válida porque o custo mínimo de entrada é 1. Se o custo "
        "mínimo fosse maior que 1, seria preciso multiplicar Manhattan por esse mínimo para preservar admissibilidade.",
    )
    bullet(
        doc,
        "O erro da distância pura mostra que 'menos passos' não é sinônimo de 'menor custo'. "
        "Um único passo por areia ou risco pode anular a vantagem de um caminho mais curto.",
    )
    bullet(
        doc,
        "A ponderação de h reduz expansões, mas o exemplo com w = 16 mostra que o A* ponderado "
        "deixa de ter garantia de optimalidade. Para w = 1, a garantia é preservada.",
    )
    bullet(
        doc,
        "O modo estocástico do Gymnasium foi deliberadamente mantido desligado: o A* clássico "
        "assume transições determinísticas. Estender o estudo a is_slippery=True exigiria "
        "planejamento sob incerteza, outro problema.",
    )

    heading(doc, "5. Conclusões", level=1)
    paragraph(
        doc,
        "O A* resolve o Lago Congelado do notebook-base em 25 passos e encontra a rota ótima "
        "quando o custo de entrada é uniforme. Ao considerar terreno, risco e tráfego, o mesmo "
        "algoritmo encontra rotas mais baratas, ainda que mais longas; a heurística de Manhattan "
        "permanece admissível porque o custo mínimo é 1.",
    )
    paragraph(
        doc,
        "O estudo com pesos mostrou que w = 1 preserva optimalidade, valores moderados reduzem "
        "expansões sem prejuízo no cenário analisado e w = 16 já produz gap de 25,5%. Assim, a "
        "escolha de w deve ser feita conforme o custo relativo de tempo de busca e qualidade da solução.",
    )
    paragraph(
        doc,
        "Como trabalho futuro, recomenda-se testar heurísticas informadas pelo custo do terreno, "
        "comparar com algoritmos de busca sob incerteza no modo escorregadio e medir tempo em "
        "lagos maiores com estruturas de fila mais eficientes.",
    )

    heading(doc, "6. Links e artefatos", level=1, page_break=True)
    link_linha(doc, "Código-fonte, dados e figuras:", LINK)
    link_linha(doc, "Notebook adaptado:", NOTEBOOK)
    link_linha(doc, "Notebook original indicado no slide 36:", BASE_COLAB)
    paragraph(doc, "Resultados: results/metricas.csv e results/resumo.json.", indent=False)
    paragraph(doc, "Animação: results/animacao/Walk.gif.", indent=False)

    references(
        doc,
        [
            "MADEIRA, Charles. Inteligência Artificial para Jogos I: métodos para deslocamento no mundo – pathfinding. Material de aula, 2026.",
            "BROCKMAN, Greg et al. Gymnasium: a standard interface for reinforcement learning environments. arXiv:2407.17032, 2024.",
            "HART, Peter E.; NILSSON, Nils J.; RAPHAEL, Bertram. A formal basis for the heuristic determination of minimum cost paths. IEEE Transactions on Systems Science and Cybernetics, v. 4, n. 2, p. 100–107, 1968.",
            "RUSSELL, Stuart; NORVIG, Peter. Artificial Intelligence: A Modern Approach. 4. ed. Harlow: Pearson, 2021.",
        ],
    )


def main() -> None:
    doc = new_document()
    capa(doc)
    introducao(doc)
    ambiente_metodo(doc)
    resultados(doc)
    discussao(doc)
    destino = RAIZ / "relatorio" / "Relatorio_Astar_LagoCongelado.docx"
    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(destino)
    print("Relatório gravado em", destino)


if __name__ == "__main__":
    main()
