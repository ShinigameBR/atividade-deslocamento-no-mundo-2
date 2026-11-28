"""Executa a bateria de experimentos e grava os resultados em ``results/``."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from experimentos import executar_tudo, traco_slide  # noqa: E402


def main() -> None:
    resultados = RAIZ / "results"
    (resultados / "tracos").mkdir(parents=True, exist_ok=True)

    linhas, resumo = executar_tudo()
    pd.DataFrame(linhas).to_csv(resultados / "metricas.csv", index=False)
    (resultados / "resumo.json").write_text(
        json.dumps(resumo, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    (resultados / "tracos" / "traco-slide.md").write_text(
        traco_slide(), encoding="utf-8"
    )

    print(f"Executadas {len(linhas)} execuções.")
    print(f"Arquivos gravados em {resultados}")


if __name__ == "__main__":
    main()
