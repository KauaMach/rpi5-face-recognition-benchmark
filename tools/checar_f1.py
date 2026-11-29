#!/usr/bin/env python3
"""Confere os critérios do F1-T4, F1-T5 e F1-T6 (I10) a partir das saídas de tools/pi_f1_telemetria.sh.

Uso:
    python tools/checar_f1.py t4 resultados/F1T4_<data>
    python tools/checar_f1.py t5 resultados/F1T5_<data>
    python tools/checar_f1.py t6 resultados/F1T6_<data>
Imprime o resultado de cada critério e grava <dir>/checagem.json. Sai com código 1 se algum critério falhar.
Toda potência e energia daqui é **estimada pelo PMIC** (D19).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

from frpi.telemetry.energia import integrar_trapezios
from frpi.telemetry.vcgencmd import MASCARA_ATUAL, MASCARA_OCORREU, parse_get_throttled


def ler(d: Path):
    with open(d / "sysmon.csv", newline="", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    t = np.array([int(r["mono_ns"]) for r in linhas], dtype=np.int64) / 1e9
    temp = np.array([float(r["temp_c"]) for r in linhas])
    pot = np.array([float(r["pmic_w"]) for r in linhas])
    thr = [int(r["throttled"], 16) for r in linhas]
    fan = np.array([float(r["fan_rpm"]) if r["fan_rpm"] != "" else np.nan for r in linhas])
    marc = {}
    with open(d / "marcadores.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            marc[r["evento"]] = int(r["mono_ns"]) / 1e9
    cond = dict(l.split("=", 1) for l in (d / "condicoes.txt").read_text(encoding="utf-8").splitlines() if "=" in l)
    return linhas, t, temp, pot, thr, fan, marc, cond


def criterio(res: dict, nome: str, ok: bool, valor) -> None:
    res["criterios"].append({"criterio": nome, "ok": bool(ok), "valor": valor})
    print(f"[{'ok' if ok else 'FALHOU'}] {nome}: {valor}")


def t4(d: Path, res: dict) -> None:
    linhas, t, temp, pot, thr, fan, marc, cond = ler(d)
    ocioso = (t >= marc["inicio"]) & (t < marc["carga_inicio"])
    carga = (t >= marc["carga_inicio"]) & (t <= marc["carga_fim"])
    criterio(res, "linhas do sysmon (60 s ocioso + 60 s de carga = 120 esperadas)", 118 <= len(linhas) <= 125, len(linhas))
    subida = float(temp[carga][-5:].mean() - temp[ocioso][-5:].mean())
    criterio(res, "temperatura sobe na carga (fim da carga − fim do ocioso, °C)", subida > 0, round(subida, 2))
    custo = json.loads((d / "sysmon.csv.cpu.json").read_text())
    criterio(res, "sysmon usa menos de 1% de um núcleo", custo["pct_de_um_nucleo"] < 1.0, custo)


def t5(d: Path, res: dict) -> None:
    linhas, t, temp, pot, thr, fan, marc, cond = ler(d)
    atual = [v & MASCARA_ATUAL for v in thr]
    criterio(res, "nenhum bit atual de throttling (bits 0–3) nas amostras", not any(atual), hex(max(thr)))
    antes = parse_get_throttled(cond["throttled_antes"])
    depois = parse_get_throttled(cond["throttled_depois"])
    novos = (depois & ~antes) & MASCARA_OCORREU
    criterio(res, "nenhum bit novo de 'ocorreu' (bits 16–19)", novos == 0, {"antes": hex(antes), "depois": hex(depois)})
    criterio(res, "temperatura máxima registrada (°C)", True, float(temp.max()))
    quente = temp > 50.0
    rpm_ok = bool(quente.any()) and bool(np.all(fan[quente] > 0))
    criterio(res, "ventoinha com RPM > 0 acima de 50 °C", rpm_ok,
             {"amostras_acima_de_50C": int(quente.sum()), "rpm_min_acima_de_50C": float(np.nanmin(fan[quente])) if quente.any() else None})
    criterio(res, "EXT5V registrado (antes e depois)", "ext5v_antes" in cond and "ext5v_depois" in cond,
             {"antes": cond.get("ext5v_antes"), "depois": cond.get("ext5v_depois")})
    subtensao = any(v & 0x1 for v in thr) or bool(depois & 0x10000)
    criterio(res, "sem subtensão", not subtensao, subtensao)


def t6(d: Path, res: dict) -> None:
    linhas, t, temp, pot, thr, fan, marc, cond = ler(d)
    ci, cf = marc["carga_inicio"], marc["carga_fim"]
    ocioso1 = (t >= marc["inicio"] + 5) & (t < ci)
    carga = (t >= ci + 5) & (t <= cf - 2)
    ocioso2 = (t >= cf + 5) & (t <= marc["fim"])
    p_oc = float(np.concatenate([pot[ocioso1], pot[ocioso2]]).mean())
    p_ca = float(pot[carga].mean())
    criterio(res, "potência média na carga > ociosa (W, estimada pelo PMIC)", p_ca > p_oc, {"carga": round(p_ca, 3), "ociosa": round(p_oc, 3)})
    limiar = p_oc + 0.5 * (p_ca - p_oc)
    sobe = t[(t >= ci) & (pot > limiar)]
    desce = t[(t >= cf) & (pot < limiar)]
    atraso_sobe = float(sobe[0] - ci) if sobe.size else None
    atraso_desce = float(desce[0] - cf) if desce.size else None
    ok_degrau = atraso_sobe is not None and atraso_desce is not None and atraso_sobe <= 2.0 and atraso_desce <= 2.0
    criterio(res, "degraus a ≤ 2 s dos marcadores (s)", ok_degrau, {"subida": atraso_sobe, "descida": atraso_desce})
    lacuna = float(np.diff(t).max())
    criterio(res, "nenhuma lacuna > 2 s entre amostras (s)", lacuna <= 2.0, round(lacuna, 3))
    res["p_ociosa_w_estimada_pmic"] = round(p_oc, 4)
    res["e_carga_j_estimada_pmic"] = round(integrar_trapezios(t[carga], pot[carga]), 3)
    res["amostras_por_s"] = round(len(t) / (t[-1] - t[0]), 3)
    print(f"potência ociosa estimada pelo PMIC: {p_oc:.3f} W; amostras por segundo: {res['amostras_por_s']}")


def main() -> int:
    modo, d = sys.argv[1], Path(sys.argv[2])
    res = {"modo": modo, "dir": str(d), "criterios": []}
    {"t4": t4, "t5": t5, "t6": t6}[modo](d, res)
    res["ok"] = all(c["ok"] for c in res["criterios"])
    (d / "checagem.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("RESULTADO:", "ok" if res["ok"] else "FALHOU")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
