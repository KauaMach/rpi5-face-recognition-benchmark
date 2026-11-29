#!/usr/bin/env python3
"""Análise do E6 (F9-T4; D39: só ventoinha padrão, H7 não testada): estabilidade em 30 min contínuos.

Uso: python tools/analise_e6.py resultados/E6_<data>
Por execução: FPS por janela de 10 s (carimbos da etapa `quadro`), FPS dos 2 min iniciais × 5 min finais, variação
percentual, critério "estável" da §7.4 para a condição com cooler (sem *throttling* novo e FPS final a ±5% do inicial),
temperatura (máxima e média dos 5 min finais), frequência mínima, bits do get_throttled, energia estimada pelo PMIC na
janela inteira (J/quadro) e a partida (platô, D38). Grava e6_resumo.csv e e6_janelas.csv na pasta.
"""
import gzip
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.telemetry.energia import resumo_janela

d = Path(sys.argv[1])
ex = pd.read_csv(d / "execucoes.csv")
part = pd.read_csv(d / "partidas.csv", header=None, names=["run_id", "inicio", "temp_partida_c", "espera_s", "partida"]) if (d / "partidas.csv").exists() else None
sm = pd.concat([pd.read_csv(p) for p in sorted(d.glob("sysmon_*.csv"))])
sm["t"] = (pd.to_datetime(sm["timestamp_utc"], utc=True) - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds()  # independe da unidade interna do pandas
res, jan = [], []
for arq in sorted((d / "brutos").glob("*.csv.gz")):
    run = arq.name[:-7]
    with gzip.open(arq, "rt") as f:
        b = pd.read_csv(f, low_memory=False)
    q = b[b["etapa"] == "quadro"]
    ts = np.sort(q["timestamp"].to_numpy(float))
    t0, t1 = ts[0], ts[-1]
    bordas = np.arange(t0, t1, 10.0)
    fps = np.array([((ts >= a) & (ts < a + 10)).sum() / 10.0 for a in bordas[:-1]])
    for i, v in enumerate(fps):
        jan.append({"run_id": run, "janela": i, "t_rel_s": 10 * i, "fps": v})
    ini, fim = fps[:12].mean(), fps[-30:].mean()
    s = sm[(sm["t"] >= t0) & (sm["t"] <= t1)]
    s5 = s[s["t"] >= t1 - 300]
    en = resumo_janela(s["t"].to_numpy(), s["pmic_w"].to_numpy(), t0, t1, 5.0, 2.699)
    e = ex[ex["run_id"] == run].iloc[0]
    novos = int(e["throttled_depois"], 16) & ~int(e["throttled_antes"], 16) & 0xF0000 if isinstance(e["throttled_depois"], str) else None
    r = {"run_id": run, "duracao_s": t1 - t0, "quadros": len(ts), "fps_2min_iniciais": ini, "fps_5min_finais": fim,
         "variacao_pct": 100 * (fim - ini) / ini, "temp_max_c": s["temp_c"].max(), "temp_media_5min_finais_c": s5["temp_c"].mean(),
         "freq_min_mhz": s["freq_mhz"].min(), "throttled_antes": e["throttled_antes"], "throttled_depois": e["throttled_depois"],
         "throttling_novo": bool(novos) if novos is not None else None, "p_media_w": en["p_media_w"], "j_quadro": en["e_total_j"] / (len(ts) * en["duracao_s"] / (t1 - t0)),
         "valida": e["valida"], "motivo": e["motivo"]}
    if part is not None and run in set(part["run_id"]):
        p = part[part["run_id"] == run].iloc[-1]
        r.update({"temp_partida_c": p["temp_partida_c"], "espera_partida_s": p["espera_s"], "partida": p["partida"]})
    r["estavel_pm5"] = abs(r["variacao_pct"]) <= 5 and not r["throttling_novo"]
    res.append(r)
pd.DataFrame(res).to_csv(d / "e6_resumo.csv", index=False)
pd.DataFrame(jan).to_csv(d / "e6_janelas.csv", index=False)
print(pd.DataFrame(res).round(3).to_string())
print("H7: não testada (D39: sem a condição sem ventoinha). Energia estimada pelo PMIC (D19).")
