"""Monitor do sistema a 1 Hz, em processo separado (plano, F1-T4).

Uso no Pi:
    python -m frpi.telemetry.sysmon --saida sysmon.csv [--hz 1] [--duracao 120]

Colunas: timestamp_utc, mono_ns, dt_s, temp_c, freq_mhz, throttled, cpu_pct_0..cpu_pct_3, fan_rpm, pmic_w.
- `mono_ns` é o relógio monotônico (o mesmo do `perf_counter_ns` no Linux), para juntar com os tempos do benchmark.
- `dt_s` é o intervalo real desde a amostra anterior (RC14).
- `pmic_w` é a potência **estimada pelo PMIC** (D19).
Grava e descarrega cada linha, para não perder dados se o processo for interrompido. Para com SIGINT ou SIGTERM.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import signal
import sys
import time

import psutil

from frpi.telemetry import vcgencmd as vc

COLUNAS = ["timestamp_utc", "mono_ns", "dt_s", "temp_c", "freq_mhz", "throttled",
           "cpu_pct_0", "cpu_pct_1", "cpu_pct_2", "cpu_pct_3", "fan_rpm", "pmic_w"]

_parar = False


def _sinal(_signum, _frame):
    global _parar
    _parar = True


def amostrar(fan_path) -> dict:
    """Uma amostra de todas as colunas (exceto tempo)."""
    cpu = psutil.cpu_percent(percpu=True)
    cpu = (cpu + [float("nan")] * 4)[:4]
    fan = int(fan_path.read_text().strip()) if fan_path is not None else ""
    return {
        "temp_c": f"{vc.ler_temp_c():.3f}",
        "freq_mhz": f"{vc.ler_freq_mhz():.3f}",
        "throttled": hex(vc.ler_throttled()),
        "cpu_pct_0": cpu[0], "cpu_pct_1": cpu[1], "cpu_pct_2": cpu[2], "cpu_pct_3": cpu[3],
        "fan_rpm": fan,
        "pmic_w": f"{vc.pmic_potencia_w(vc.ler_pmic()):.6f}",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Monitor do sistema a 1 Hz (F1-T4).")
    ap.add_argument("--saida", required=True, help="CSV de saída")
    ap.add_argument("--hz", type=float, default=1.0, help="frequência de amostragem (padrão: 1 Hz)")
    ap.add_argument("--duracao", type=float, default=0.0, help="segundos; 0 = até SIGINT/SIGTERM")
    args = ap.parse_args(argv)

    signal.signal(signal.SIGINT, _sinal)
    signal.signal(signal.SIGTERM, _sinal)
    periodo = 1.0 / args.hz
    fan_path = vc.caminho_fan_rpm()
    psutil.cpu_percent(percpu=True)  # a primeira leitura do psutil é zerada; descartar

    with open(args.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        f.flush()
        inicio = time.monotonic()
        proximo = inicio + periodo
        anterior_ns = None
        while not _parar:
            agora = time.monotonic()
            if agora < proximo:
                time.sleep(proximo - agora)
                continue
            mono_ns = time.monotonic_ns()
            linha = {"timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds"),
                     "mono_ns": mono_ns,
                     "dt_s": "" if anterior_ns is None else f"{(mono_ns - anterior_ns) / 1e9:.4f}"}
            linha.update(amostrar(fan_path))
            w.writerow(linha)
            f.flush()
            anterior_ns = mono_ns
            proximo += periodo
            if proximo < time.monotonic():  # atrasou mais de um período: realinha sem acumular
                proximo = time.monotonic() + periodo
            if args.duracao and time.monotonic() - inicio >= args.duracao:
                break
    gravar_custo(args.saida + ".cpu.json", time.monotonic() - inicio)
    return 0


def gravar_custo(caminho: str, parede_s: float) -> None:
    """Grava o custo de CPU do sysmon, somando os processos vcgencmd que ele dispara (critério do F1-T4)."""
    import json
    import resource

    eu = resource.getrusage(resource.RUSAGE_SELF)
    filhos = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_s = eu.ru_utime + eu.ru_stime + filhos.ru_utime + filhos.ru_stime
    custo = {
        "parede_s": round(parede_s, 3),
        "cpu_proprio_s": round(eu.ru_utime + eu.ru_stime, 4),
        "cpu_filhos_s": round(filhos.ru_utime + filhos.ru_stime, 4),
        "cpu_total_s": round(cpu_s, 4),
        "pct_de_um_nucleo": round(100.0 * cpu_s / parede_s, 3) if parede_s > 0 else None,
    }
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(custo, f, indent=2)


if __name__ == "__main__":
    sys.exit(main())
