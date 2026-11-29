# frpi — identificação facial 1:N no Raspberry Pi 5

Código dos experimentos do TCC II *Pipeline de Reconhecimento Facial Otimizado para o Raspberry Pi 5: Avaliação de Desempenho, Acurácia e Energia* (Ciência da Computação, UFPI).

> **Rascunho (F0-T3, 28/11/2026).** O pipeline ainda não foi implementado nem medido. Este README é completado no F10-T5.

## Objetivo

Medir, no Raspberry Pi 5, o custo da identificação facial 1:N em conjunto aberto (com rejeição de desconhecidos) e recomendar uma configuração. As medidas são tempo por etapa, vazão, energia estimada pelo PMIC, temperatura e erro com desconhecidos.

**Regra:** todo número do TCC sai de um script deste repositório e de um CSV em `resultados/`. CSV bruto nunca é editado à mão.

## Máquinas

| Máquina | Papel |
| --- | --- |
| Raspberry Pi 5 (8 GB), Active Cooler, fonte de 27 W, Ethernet | Toda medição (tempo, energia estimada, temperatura) e os embeddings usados nas métricas de acurácia |
| Notebook x86-64 (Linux) | Desenvolvimento, testes, conversão e quantização dos modelos, análise e figuras |

Python 3.13 nas duas máquinas. As dependências ficam travadas em `requirements-*.txt`, gerados a partir de `requirements-*.in` com `uv pip compile`:

| Arquivo | Uso |
| --- | --- |
| `requirements-dev.txt` | Notebook (x86-64) |
| `requirements-export.txt` | Notebook, só para exportar o EdgeFace-XS (PyTorch para CPU) |
| `requirements-pi.txt` | Raspberry Pi 5 (aarch64) |

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `src/frpi/` | Pacote: detecção, alinhamento, extração, galeria e busca, rastreamento, pipelines, *runners*, avaliação, telemetria e leitores |
| `configs/` | YAML por experimento, modelos com SHA-256 e *splits* (só IDs e nomes de arquivo) |
| `tools/` | Utilitários: `check_env.py`, `sync_pi.sh` e, mais tarde, conversão e quantização |
| `tests/` | Testes unitários (sem modelos nem bases) e de integração (`pytest -m integracao`) |
| `resultados/` | CSV brutos, manifestos, logs de comandos e relatórios de teste |
| `analise/` | Scripts que geram todas as tabelas e figuras a partir dos CSV |
| `docs/` | `PROGRESSO.md`, `DECISOES.md`, `AMBIENTE.md`, `PROTOCOLO.md` e `LIMITACOES.md` |

## Experimentos planejados

| ID | O que mede | Hipótese |
| --- | --- | --- |
| E1 | Latência por etapa e memória: modelo × motor (ONNX Runtime, NCNN) × precisão (FP32, INT8) × *threads* | H1, H2 |
| E2 | Acurácia no LFW por configuração do extrator; concordância dos detectores | Portão, H2 |
| E3 | FNIR a FPIR de 1% e 0,1% × tamanho da galeria (CelebA) | H2 |
| E4 | Pipeline de ponta a ponta no ChokePoint: tempo por etapa, FPS e energia estimada | Linha de base |
| E5 | Ablação nenhuma → O1 → O1+O2 → O1+O2+O3 e teste do filtro por gênero (até 10⁶ vetores) | H3, H5 |
| E6 | 30 min contínuos com e sem refrigeração ativa | H7 |

## Como reproduzir (rascunho)

1. Notebook:
   ```bash
   uv venv --python 3.13 --seed .venv
   .venv/bin/pip install --no-deps -r requirements-dev.txt
   .venv/bin/pip install --no-deps -r requirements-export.txt   # só para exportar o EdgeFace-XS
   .venv/bin/pip install -e .
   .venv/bin/pytest -q tests/unit
   ```
   O `--no-deps` instala exatamente o lock. Sem ele, o `pip` traria o `opencv-python` declarado pelo `insightface`, que conflita com o `opencv-python-headless` (ver `overrides-dev.txt`). Para regenerar os locks: `tools/gerar_locks.sh`.
2. Copiar `configs/caminhos.exemplo.yaml` para `configs/caminhos.yaml` e ajustar os caminhos.
3. Raspberry Pi 5: `tools/sync_pi.sh` envia o código (exige árvore Git limpa e grava o commit em `GIT_COMMIT`); no Pi, instalar `requirements-pi.txt` e o pacote num venv em `~/tcc/.venv`.

## Dados, modelos e licenças

- Imagens, recortes, embeddings e modelos ficam fora do Git (`~/tcc-dados` e `~/tcc-modelos`), com o SHA-256 registrado. Nenhuma imagem de pessoa entra neste repositório.
- Bases: CelebA, LFW e ChokePoint, cada uma com seus termos de uso.
- Modelos: as licenças de cada modelo são conferidas no F3-T1 e registradas em `configs/modelos.yaml`.
- Código: licença MIT (`LICENSE`). Ela não muda as licenças dos modelos nem das bases.
