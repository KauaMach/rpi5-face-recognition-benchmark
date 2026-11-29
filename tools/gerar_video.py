#!/usr/bin/env python3
"""Configurações do vídeo (F8): E4, E5a (O3) e E5, a partir da seleção do F7-T4 e dos resultados anteriores.

Uso:
  python tools/gerar_video.py e4 --selecao resultados/selecao_F7T4_<data>.json [--repeticoes 5]
  python tools/gerar_video.py e5a_o3 --selecao ... --e4 resultados/E4_<data>           # O3 na melhor config. do E4
  python tools/gerar_video.py e5 --selecao ... --e4 resultados/E4_<data> --e5a resultados/E5a_<data>
Regras (fixadas antes de ver o E4; plano F8-T2 a F8-T4, protocolo curto D23):
- E4: pipeline sequencial, 4 threads por rede, sem otimizações (entrada 640×480, K = 1), nas configurações do F7-T4 e na
  referência pública (SCRFD-500M + MBF, ORT FP32; D22); trecho = 1.200 primeiros quadros de P1E_S2_C1 em laço; janela de
  70 s (energia: ≥ 60 s depois de 5 s de borda); W = 29; T₀ = 63 °C; 5 repetições;
- E5a (O3): divisão de núcleos detecção:extração ∈ {1:3, 2:2, 3:1}, 3 repetições, na configuração do E4 de maior FPS
  mediano; escolhe a de maior FPS mediano. O1 e K do O2 vêm da seleção (E2det e acurácia no notebook);
- E5: para cada extrator, a configuração selecionada no F7-T4 (fora a referência) de maior FPS mediano no E4;
  sem O1, a entrada é a cheia do detector (640×480; 640×640 no SCRFD-500M do NCNN, forma estática, D36); níveis nenhuma → O1 → O1+O2 → O1+O2+O3; 5 repetições.
O FPS de cada execução = quadros medidos ÷ duração medida (manifest), sem pandas (roda no Pi).
"""
import argparse
import json
import statistics
from pathlib import Path

import yaml

PROT = {"W": 29, "duracao_s": 70, "T0_c": 63.0, "espera_max_s": 300, "spinning": 1, "cooler": "ativo"}


def cid(c, sufixo=""):
    return f"{c['detector']}_{c['motor_det']}_{c['prec_det']}+{c['extrator']}_{c['motor_ext']}_{c['prec_ext']}{sufixo}"


def base(c, tau):
    return {"modelo": "video", "detector": c["detector"], "motor_det": c["motor_det"], "prec_det": c["prec_det"],
            "extrator": c["extrator"], "motor_ext": c["motor_ext"], "prec_ext": c["prec_ext"], "threads": 4,
            "entrada": [640, 640] if (c["detector"], c["motor_det"]) == ("scrfd500m", "ncnn") else [640, 480],
            "seq": "P1E_S2_C1", "n_quadros": 1200, "K": 1, "tau": tau, "otimizacoes": "nenhuma"}


def fps_por_config(dir_: Path) -> dict[str, float]:
    ex = {}
    import csv
    validas = {r["run_id"] for r in csv.DictReader(open(dir_ / "execucoes.csv", encoding="utf-8")) if r["valida"] == "True"}
    for m in sorted((dir_ / "manifest").glob("*.json")):
        run = m.stem
        if run not in validas:
            continue
        o = json.loads(m.read_text())["observacoes"]
        ex.setdefault(run.rsplit("_r", 1)[0], []).append(o["quadros_medidos"] / o["duracao_medida_s"])
    return {k: statistics.median(v) for k, v in ex.items()}


def gravar(nome, exp, rep, sem, cfgs, rotulo):
    prot = {"exp_id": exp, "repeticoes": rep, "semente": sem, **PROT, "rotulo": rotulo}
    with open(nome, "w", encoding="utf-8") as f:
        f.write(f"# Gerado por tools/gerar_video.py ({exp}). Não editar à mão.\n")
        yaml.safe_dump({"protocolo": prot, "configuracoes": cfgs}, f, allow_unicode=True, sort_keys=False)
    print(f"{nome}: {len(cfgs)} configurações × {rep} repetições: {[c['id'] for c in cfgs]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["e4", "e5a_o3", "e5"])
    ap.add_argument("--selecao", type=Path, required=True)
    ap.add_argument("--e4", type=Path)
    ap.add_argument("--e5a", type=Path)
    ap.add_argument("--repeticoes", type=int)
    ap.add_argument("--saida", type=Path)
    a = ap.parse_args()
    sel = json.loads(a.selecao.read_text())
    rot = "preliminar (D23); energia estimada pelo PMIC (D19)"
    if a.modo == "e4":
        cfgs = [{"id": cid(c), **base(c, c["tau"])} for c in sel["e4"]]
        gravar(a.saida or "configs/e4.yaml", "E4", a.repeticoes or 5, 20261201, cfgs, rot)
        return
    fps = fps_por_config(a.e4)
    por_id = {cid(c): c for c in sel["e4"]}
    if a.modo == "e5a_o3":
        melhor = max(fps, key=fps.get)
        c = por_id[melhor]
        cfgs = []
        for nd in (1, 2, 3):
            x = {"id": f"{melhor}_o3_{nd}x{4 - nd}", **base(c, c["tau"]), "paralelo": True, "nucleos_det": nd, "otimizacoes": "O3"}
            cfgs.append(x)
        gravar(a.saida or "configs/e5a_o3.yaml", "E5a", a.repeticoes or 3, 20261202, cfgs, rot + f"; config. de maior FPS no E4: {melhor} ({fps[melhor]:.2f})")
        return
    fps5a = fps_por_config(a.e5a)
    nd = int(max(fps5a, key=fps5a.get).rsplit("_o3_", 1)[1].split("x")[0])
    L, A = map(int, sel["o1_entrada"].split("x"))
    K = int(sel["o2_K"])
    cfgs = []
    for ext in sorted({c["extrator"] for c in sel["e4"]}):
        cands = {k: v for k, v in fps.items() if por_id[k]["extrator"] == ext and por_id[k].get("rotulo") == "F7-T4"}
        if not cands:
            continue
        melhor = max(cands, key=cands.get)
        c = por_id[melhor]
        cfgs.append({"id": f"{melhor}_nenhuma", **base(c, c["tau"])})
        cfgs.append({"id": f"{melhor}_O1", **base(c, c["tau"]), "entrada": [L, A], "otimizacoes": "O1"})
        cfgs.append({"id": f"{melhor}_O1O2", **base(c, c["tau"]), "entrada": [L, A], "K": K, "otimizacoes": "O1+O2"})
        cfgs.append({"id": f"{melhor}_O1O2O3", **base(c, c["tau"]), "entrada": [L, A], "K": K, "paralelo": True,
                     "nucleos_det": nd, "otimizacoes": "O1+O2+O3"})
    gravar(a.saida or "configs/e5.yaml", "E5", a.repeticoes or 5, 20261203, cfgs, rot + f"; O1 {L}x{A}, K = {K}, O3 {nd}:{4 - nd}")


if __name__ == "__main__":
    main()
