"""Manifesto de cada execução (plano, Anexo C; F3-T4).

`coletar(...)` junta execução, sistema, software, dados e modelos, configuração, paralelismo, condições físicas e
estado térmico. Em modo de medição (`medicao=True`), recusa rodar sem o `GIT_COMMIT` ou com SHA-256 divergente.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

from frpi.config import RAIZ_REPO, sha256

VARS_PARALELISMO = ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_WAIT_POLICY"]
CHAVES = ["execucao", "sistema", "software", "dados_modelos", "configuracao", "paralelismo", "condicoes_fisicas", "estado_termico", "observacoes"]


class RecusaMedicao(RuntimeError):
    """Medição recusada: falta o GIT_COMMIT ou um SHA-256 não confere."""


def _cmd(*args: str) -> str:
    try:
        return subprocess.run(list(args), capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def git_commit(raiz: Path = RAIZ_REPO) -> str | None:
    """Commit do código. No notebook (há .git): o HEAD, só com a árvore limpa. No Pi (sem .git): o GIT_COMMIT
    gravado pelo sync_pi.sh. Sem um deles, None (o modo de medição recusa)."""
    if (raiz / ".git").exists():
        if _cmd("git", "-C", str(raiz), "status", "--porcelain", "--untracked-files=no"):
            return None
        return _cmd("git", "-C", str(raiz), "rev-parse", "HEAD") or None
    arq = raiz / "GIT_COMMIT"
    if arq.exists():
        return arq.read_text().strip() or None
    return None


def coletar(run_id: str, exp_id: str, config: dict, modelos: dict[str, tuple[str, str]] | None = None,
            splits: list[str] | None = None, condicoes: dict | None = None, medicao: bool = True,
            raiz: Path = RAIZ_REPO) -> dict:
    """modelos: {nome: (caminho, sha256 registrado)}. Levanta RecusaMedicao em modo de medição se algo não conferir."""
    commit = git_commit(raiz)
    if medicao and not commit:
        raise RecusaMedicao("falta o GIT_COMMIT (rode scripts/sync_pi.sh com a árvore limpa)")
    modelos_info = {}
    for nome, (caminho, esperado) in (modelos or {}).items():
        real = sha256(caminho)
        modelos_info[nome] = {"arquivo": str(caminho), "sha256": real, "confere": real == esperado}
        if medicao and real != esperado:
            raise RecusaMedicao(f"SHA-256 de {nome} não confere ({caminho})")
    freeze = _cmd(sys.executable, "-m", "pip", "freeze", "--disable-pip-version-check")
    governadores = sorted({p.read_text().strip() for p in Path("/sys/devices/system/cpu/cpufreq").glob("policy*/scaling_governor")})
    return {
        "execucao": {"run_id": run_id, "exp_id": exp_id, "inicio_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit},
        "sistema": {"os_release": Path("/etc/os-release").read_text() if Path("/etc/os-release").exists() else "",
                    "uname": " ".join(platform.uname()), "vcgencmd_version": _cmd("vcgencmd", "version"),
                    "bootloader": _cmd("vcgencmd", "bootloader_version"), "governador": governadores,
                    "ram_kb": next((l.split()[1] for l in open("/proc/meminfo") if l.startswith("MemTotal")), None)},
        "software": {"python": sys.version.split()[0], "pip_freeze": freeze.splitlines(),
                     "pip_freeze_sha256": hashlib.sha256(freeze.encode()).hexdigest()},
        "dados_modelos": {"modelos": modelos_info,
                          "splits": {s: sha256(s) for s in (splits or [])}},
        "configuracao": config,
        "paralelismo": {v: os.environ.get(v) for v in VARS_PARALELISMO},
        "condicoes_fisicas": condicoes or {},
        "estado_termico": {"throttled": _cmd("vcgencmd", "get_throttled"), "temp": _cmd("vcgencmd", "measure_temp")},
        "observacoes": "",
    }


def gravar(manifesto: dict, pasta: Path) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    p = pasta / f"{manifesto['execucao']['run_id']}.json"
    p.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")
    return p
