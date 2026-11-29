"""Leitura da telemetria do Raspberry Pi 5 pelo `vcgencmd` e pelo sysfs (plano, F1-T4).

As funções `parse_*` só interpretam texto, para serem testadas no notebook com saídas reais
copiadas do Pi (teste U11). As funções `ler_*` executam os comandos e só funcionam no Pi.

Energia: `pmic_potencia_w` soma tensão × corrente dos trilhos do PMIC que têm as duas leituras.
É uma **estimativa**: o PMIC não mede a corrente total de entrada da placa (D19, RC7).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

_RE_CLOCK = re.compile(r"frequency\(\d+\)=(\d+)")
_RE_THROTTLED = re.compile(r"throttled=(0x[0-9a-fA-F]+)")
_RE_TEMP = re.compile(r"temp=([\d.]+)'C")
_RE_PMIC = re.compile(r"^\s*(\S+)_(A|V)\s+(current|volt)\(\d+\)=([\d.]+)(A|V)\s*$")

# Bits do get_throttled (documentação do Raspberry Pi).
BITS_THROTTLED = {
    0: "subtensao",
    1: "frequencia_limitada",
    2: "throttling",
    3: "limite_termico_suave",
    16: "subtensao_ocorreu",
    17: "frequencia_limitada_ocorreu",
    18: "throttling_ocorreu",
    19: "limite_termico_suave_ocorreu",
}
MASCARA_ATUAL = 0xF  # bits 0–3
MASCARA_OCORREU = 0xF0000  # bits 16–19


def parse_measure_clock(texto: str) -> float:
    """`frequency(0)=2400027136` -> 2400.027136 (MHz)."""
    m = _RE_CLOCK.search(texto)
    if not m:
        raise ValueError(f"saída inesperada do measure_clock: {texto!r}")
    return int(m.group(1)) / 1e6


def parse_get_throttled(texto: str) -> int:
    """`throttled=0x50005` -> 0x50005 (inteiro)."""
    m = _RE_THROTTLED.search(texto)
    if not m:
        raise ValueError(f"saída inesperada do get_throttled: {texto!r}")
    return int(m.group(1), 16)


def bits_throttled(valor: int) -> dict[str, bool]:
    """Decodifica os bits conhecidos do get_throttled."""
    return {nome: bool(valor >> bit & 1) for bit, nome in BITS_THROTTLED.items()}


def parse_measure_temp(texto: str) -> float:
    """`temp=53.8'C` -> 53.8 (°C)."""
    m = _RE_TEMP.search(texto)
    if not m:
        raise ValueError(f"saída inesperada do measure_temp: {texto!r}")
    return float(m.group(1))


def parse_pmic_read_adc(texto: str) -> dict[str, dict[str, float]]:
    """Interpreta o `pmic_read_adc`: {trilho: {"A": corrente, "V": tensão}}.

    Linhas como `VDD_CORE_A current(7)=1.16983000A` e `VDD_CORE_V volt(15)=0.85125680V`.
    Trilhos só com tensão (EXT5V, BATT) ficam sem a chave "A".
    """
    trilhos: dict[str, dict[str, float]] = {}
    for linha in texto.splitlines():
        m = _RE_PMIC.match(linha)
        if not m:
            continue
        nome, sufixo, _tipo, valor, unidade = m.groups()
        if sufixo != unidade:
            raise ValueError(f"linha incoerente do PMIC: {linha!r}")
        trilhos.setdefault(nome, {})[sufixo] = float(valor)
    if not trilhos:
        raise ValueError("nenhuma leitura reconhecida no pmic_read_adc")
    return trilhos


def pmic_potencia_w(trilhos: dict[str, dict[str, float]]) -> float:
    """Soma V × A dos trilhos com as duas leituras (estimativa; D19)."""
    return sum(t["V"] * t["A"] for t in trilhos.values() if "A" in t and "V" in t)


# ---------------------------------------------------------------- execução no Pi

def _vcgencmd(*args: str, timeout: float = 2.0) -> str:
    r = subprocess.run(["vcgencmd", *args], capture_output=True, text=True, timeout=timeout, check=True)
    return r.stdout


def ler_temp_c(caminho: str = "/sys/class/thermal/thermal_zone0/temp") -> float:
    return int(Path(caminho).read_text().strip()) / 1000.0


def ler_freq_mhz() -> float:
    return parse_measure_clock(_vcgencmd("measure_clock", "arm"))


def ler_throttled() -> int:
    return parse_get_throttled(_vcgencmd("get_throttled"))


def ler_pmic() -> dict[str, dict[str, float]]:
    return parse_pmic_read_adc(_vcgencmd("pmic_read_adc"))


def caminho_fan_rpm() -> Path | None:
    """Primeiro `fan1_input` do hwmon (Active Cooler), se existir."""
    for p in sorted(Path("/sys/class/hwmon").glob("hwmon*/fan1_input")):
        return p
    return None
