#!/usr/bin/env python3
"""IC95% exato (Clopper-Pearson) de FNIR e FPIR por trilha, a partir do resumo de scripts/acuracia_video.py.

Uso: python scripts/ic_exato_trilhas.py results/E4acc_<data>/resumo.csv
Com poucas trilhas e nenhum erro, o bootstrap dá [0; 0], que é degenerado; o intervalo exato mostra a incerteza real.
Grava resumo_ic_exato.csv na mesma pasta.
"""
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import beta


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


arq = Path(sys.argv[1])
d = pd.read_csv(arq).drop_duplicates("rotulo", keep="last")
linhas = []
for r in d.itertuples():
    kf = round(r.fnir_trilha * r.trilhas_conhecidas); kp = round(r.fpir_trilha * r.trilhas_desconhecidas)
    f, p = cp(kf, r.trilhas_conhecidas), cp(kp, r.trilhas_desconhecidas)
    linhas.append({"rotulo": r.rotulo, "config": r.config, "entrada": r.entrada, "K": r.K, "tau": r.tau,
                   "trilhas_conhecidas": r.trilhas_conhecidas, "erros_conhecidas": kf, "fnir_trilha": r.fnir_trilha,
                   "fnir_cp95_lo": round(f[0], 4), "fnir_cp95_hi": round(f[1], 4),
                   "trilhas_desconhecidas": r.trilhas_desconhecidas, "erros_desconhecidas": kp, "fpir_trilha": r.fpir_trilha,
                   "fpir_cp95_lo": round(p[0], 4), "fpir_cp95_hi": round(p[1], 4), "trilhas_sem_gt": r.trilhas_sem_gt})
out = pd.DataFrame(linhas)
out.to_csv(arq.parent / "resumo_ic_exato.csv", index=False)
print(out[["rotulo", "trilhas_conhecidas", "erros_conhecidas", "fnir_cp95_hi", "trilhas_desconhecidas", "erros_desconhecidas", "fpir_cp95_hi"]].to_string())
