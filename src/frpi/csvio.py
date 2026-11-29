"""CSV de desempenho no esquema da seção 7.2 do plano, com as colunas da D4 (`run_id`, `iter`, `modelo`, `entrada`).

As colunas `rss_mb`, `temp_c` e `freq_mhz` são preenchidas depois, por junção com o sysmon (script de análise).
"""
from __future__ import annotations

import csv
import gzip
from pathlib import Path

COLUNAS_DESEMPENHO = ["exp_id", "run_id", "rep", "iter", "modelo", "extrator", "motor", "precisao", "threads", "entrada",
                      "otimizacoes", "cooler", "n_galeria", "etapa", "ns", "rss_mb", "temp_c", "freq_mhz", "timestamp"]
ETAPAS = {"leitura", "det_pre", "det_inf", "det_pos", "rastreio", "alinh", "fila", "ext_pre", "ext_inf", "ext_pos",
          "busca", "decisao", "quadro"}
COLUNAS_EXECUCOES = ["run_id", "config", "inicio_utc", "fim_utc", "temp_inicio_c", "throttled_antes", "throttled_depois", "valida", "motivo"]


class EscritorDesempenho:
    """Escreve linhas no CSV bruto (gzip), validando a etapa e as colunas."""

    def __init__(self, caminho: Path | str):
        self.caminho = Path(caminho)
        novo = not self.caminho.exists()
        self.f = gzip.open(self.caminho, "at", newline="", encoding="utf-8")
        self.w = csv.DictWriter(self.f, fieldnames=COLUNAS_DESEMPENHO, extrasaction="raise")
        if novo:
            self.w.writeheader()

    def escrever(self, **campos) -> None:
        if campos.get("etapa") not in ETAPAS:
            raise ValueError(f"etapa fora do vocabulário da §7.2: {campos.get('etapa')}")
        self.w.writerow({c: campos.get(c, "") for c in COLUNAS_DESEMPENHO})

    def fechar(self) -> None:
        self.f.close()
