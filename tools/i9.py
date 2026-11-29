#!/usr/bin/env python3
"""I9 — pipeline paralelo (O3) × sequencial numa sequência do ChokePoint (plano §6.2; F5-T4).

Uso: python tools/i9.py resultados/I9_<data>   (execuções `seq_r01` e `par_r01` do runner, mesmo trecho, uma volta)
Critério: identidades iguais por trilha, escores a ±10⁻⁵, mesma contagem de quadros e de extrações, e nenhum quadro
perdido ou repetido no processo de extração (iterações 0..n−1, cada uma uma vez, na etapa `quadro`).
"""
import csv
import gzip
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
tr = {m: list(csv.DictReader(open(d / "trilhas" / f"{m}_r01.csv", encoding="utf-8"))) for m in ("seq", "par")}
man = {m: json.loads((d / "manifest" / f"{m}_r01.json").read_text())["observacoes"] for m in ("seq", "par")}
ok = len(tr["seq"]) == len(tr["par"])
dif_id = sum(1 for a, b in zip(tr["seq"], tr["par"]) if (a["tid"], a["decisao"]) != (b["tid"], b["decisao"]))
dif_esc = max((abs(float(a["escore"] or 0) - float(b["escore"] or 0)) for a, b in zip(tr["seq"], tr["par"])), default=0.0)
iters = []
with gzip.open(d / "brutos" / "par_r01.csv.gz", "rt") as f:
    for r in csv.DictReader(f):
        if r["etapa"] == "quadro":
            iters.append(int(r["iter"]))
n = man["par"]["quadros_medidos"]
sem_perda = sorted(iters) == list(range(n))
ok &= dif_id == 0 and dif_esc <= 1e-5 and man["seq"]["quadros_medidos"] == n and man["seq"]["extracoes_medidas"] == man["par"]["extracoes_medidas"] and sem_perda
r = {"trilhas": len(tr["seq"]), "decisoes_diferentes": dif_id, "maior_diferenca_escore": dif_esc, "quadros_seq": man["seq"]["quadros_medidos"],
     "quadros_par": n, "extracoes_seq": man["seq"]["extracoes_medidas"], "extracoes_par": man["par"]["extracoes_medidas"],
     "sem_quadro_perdido_ou_repetido": sem_perda, "I9": "ok" if ok else "FALHOU"}
(d / "I9.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
print(r)
sys.exit(0 if ok else 1)
