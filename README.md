# Exercício sobre deslocamento no mundo — A* no Lago Congelado

**IA para Jogos I** — Aula 27 (*Métodos para Movimentação no Mundo*)

**Aluno:** Expedito Hebert Firmino da Rocha

Resposta ao exercício dos últimos slides da aula 27: experimentar o algoritmo A* no
cenário do Lago Congelado, adicionando variações de configuração e de custo. O trabalho
parte do notebook-base indicado no slide 36 — [`Pratica_2_Completa.ipynb`](https://drive.google.com/file/d/17MqiG-smtxgpHkODRRGZcZO0rxdafAzc/view) — e preserva suas oito células originais, seu mapa 8x8, seu ambiente Gymnasium e sua animação. A adaptação ao exercício foi acrescentada ao final do notebook.

> **Entrega em PDF:** [`relatorio/Relatorio_Astar_LagoCongelado.pdf`](relatorio/Relatorio_Astar_LagoCongelado.pdf)
> — 11 páginas, gerado a partir do `.docx` com o mesmo padrão da atividade anterior: capa formal,
> sumário atualizado no Word, Times New Roman 12, espaçamento 1,5, cabeçalho, rodapé,
> tabelas e figuras legendadas, incluindo quadros do GIF do lago.
>
> **Notebook adaptado:** [`notebooks/LagoCongelado_Astar.ipynb`](notebooks/LagoCongelado_Astar.ipynb)
> — 8 células do notebook-base preservadas + uma extensão curta para custos variáveis e peso da heurística. Executável no Jupyter ou no Colab; gera `Walk.gif` com Pillow no Jupyter e com `imageio` no Colab.
>
> **Link aberto previsto:** `https://github.com/ShinigameBR/atividade-deslocamento-no-mundo-2`
> (o repositório precisa ser publicado antes da entrega para que o link funcione).

---

## O que foi feito

O exemplo da aula usava Manhattan pura em um grid 4x4. Aqui o cenário foi estendido com:

| Variação | Valores testados |
|---|---|
| Tamanho | mapa 8x8 do notebook-base; 4x4, 8x8, 16x16, 24x24 e 32x32 (estudo de escalabilidade) |
| Início e objetivo | fixos nos mapas do Gymnasium; `(0,7) → (7,0)` no grupo S7 |
| Buracos | mapas oficiais do FrozenLake e posições aleatórias (10 sementes) |
| Terreno | asfalto (1), pedregulho (2), barro (3), areia (4) |
| Segurança | 0 a 3 ocorrências policiais, com peso 2 no custo |
| Tráfego | intensidade 0 a 3, com peso 2 no custo |

Custo de entrada: `c = t + 2·r + 2·tr`. Como o mínimo é 1, Manhattan continua admissível.

Foram comparados sete comportamentos: distância pura (custo uniforme), Dijkstra,
A* com `w = 1`, `1,5`, `2` e `3`, e busca gulosa. Todos os caminhos são avaliados
no modelo de custo completo, para comparação justa.

---

## Resultado principal

| Configuração | Custo médio (8x8) | Gap |
|---|---:|---:|
| Distância pura | 123,8 | 23,7% |
| Dijkstra / A* com modelo completo | 100,5 | 0% |
| Busca gulosa | 108,3 | 7,8% |

- Ignorar apenas o risco já gera gap de 17,3%; ignorar risco e tráfego, 5,5%.
- No FrozenLake8x8-v1, o A* expande 19 nós contra 48 do Dijkstra, com o mesmo custo 13.
- Com custos muito heterogêneos (16x16), A* e Dijkstra expandem praticamente o mesmo número de nós: Manhattan é correta, mas fraca.
- Elevar o peso `w` reduz expansões (51 → 18 no cenário S5-s8) até tornar a heurística não admissível, quando o custo sobe 25,5%.
- No mapa 8x8 do notebook-base (S8) os buracos formam um corredor quase único: todas as variantes pagam o mesmo custo médio (217,1). A geometria pode dominar o custo.

---

## Estrutura

```
.
├── notebooks/
│   └── LagoCongelado_Astar.ipynb        <- notebook-base + extensão curta
├── src/
│   ├── cenarios.py                       grids, terreno, risco, tráfego, buracos
│   ├── astar.py                          nó (estado, pai, ação, g), OPEN/CLOSED, traço
│   ├── experimentos.py                   8 grupos, métricas, verificações
│   ├── report_utils.py                   capa, sumário, tabelas e figuras .docx
│   └── plotting.py                       estilo dos gráficos (Okabe-Ito)
├── scripts/
│   ├── gerar_notebook.py                 preserva as 8 células originais + extensão
│   ├── executar_experimentos.py          434 execuções -> results/
│   ├── gerar_animacao.py                 GIF + quadros do lago do Colab
│   ├── gerar_figuras.py                  7 figuras do relatório
│   ├── build_report.py                   reconstrói o .docx
│   ├── convert_to_pdf.ps1                atualiza o sumário e exporta via Word
│   └── export_pdf.ps1                    atalho de conversão
├── results/
│   ├── metricas.csv · resumo.json
│   ├── tracos/traco-slide.md
│   ├── animacao/Walk.gif                 26 quadros do agente no mapa-base
│   └── figures/*.png
├── relatorio/
│   ├── Relatorio_Astar_LagoCongelado.docx
│   └── Relatorio_Astar_LagoCongelado.pdf <- entrega
├── requirements.txt
└── README.md
```

## Como reproduzir

Requer Python 3.10+ e Microsoft Word para converter o `.docx` em PDF.

```bash
pip install -r requirements.txt

python scripts/executar_experimentos.py   # traço, métricas e resumo
python scripts/gerar_figuras.py           # figuras e GIF do relatório
python scripts/build_report.py            # reconstrói o .docx
powershell -ExecutionPolicy Bypass -File scripts/export_pdf.ps1  # atualiza TOC e gera o PDF
python scripts/gerar_notebook.py          # reconstrói o notebook
```

Os módulos em `src/` usam apenas biblioteca padrão + NumPy + python-docx. O notebook
é independente e pode ser executado sem clonar o repositório.

## Referências

- Slides 2, 17–32 e 33–36 de `artifacts/4.2_-_IA_para_Jogos_I_-_Mtodos_para_deslocamento_-_pathfinding.pdf`.
- `Modelo_Topicos_Relatorio_Experimentos_-_2026.docx` (modelo de tópicos do SIGAA).
- Atividade anterior da disciplina (A* em Arad → Bucharest), usada como referência de formato.
- `atividade-tomada-de-decisao-3/qlearning-toytext/scripts/build_report.py` e `src/report_utils.py`, usados como referência de capa, sumário, legendas e estrutura de figuras.
