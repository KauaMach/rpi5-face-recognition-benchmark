# frpi — identificação facial 1:N no Raspberry Pi 5

Código dos experimentos do TCC II *Pipeline de Reconhecimento Facial Otimizado para o Raspberry Pi 5: Avaliação de Desempenho, Acurácia e Energia* (Ciência da Computação, UFPI).

> **Estado em 29/11/2026:** pipeline implementado e medido no Raspberry Pi 5, com resultados **preliminares** (protocolo curto: 10 execuções no E1 e 5 por nível no vídeo). Energia sempre **estimada pelo PMIC**. Ambiente de 35 °C.

## Objetivo

Medir, no Raspberry Pi 5, o custo da identificação facial 1:N em conjunto aberto (com rejeição de desconhecidos) e recomendar uma configuração. As medidas são tempo por etapa, vazão, energia estimada pelo PMIC, temperatura e erro com desconhecidos.

**Regra:** todo número do TCC sai de um script deste repositório e de um CSV em `resultados/`. CSV bruto nunca é editado à mão.

## Máquinas

| Máquina | Papel |
| --- | --- |
| Raspberry Pi 5 (8 GB), ventoinha PWM com tacômetro (Active Cooler oficial: [PREENCHER: autor]), fonte que negocia 5 A (modelo: [PREENCHER: autor]), Ethernet | Toda medição (tempo, energia estimada, temperatura) e parte dos embeddings usados nas métricas de acurácia |
| Notebook x86-64 (Linux) | Desenvolvimento, testes, conversão e quantização dos modelos, análise e figuras |

Python 3.13 nas duas máquinas. As dependências ficam travadas em `requirements-*.txt`, gerados a partir de `requirements-*.in` com `uv pip compile`:

| Arquivo | Uso |
| --- | --- |
| `requirements-dev.txt` | Notebook (x86-64), com PyTorch só para CPU (exportação do EdgeFace-XS e dependência do `pnnx`) |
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

## Experimentos e resultados (preliminares)

| ID | O que mede | Saída | Resultado principal |
| --- | --- | --- | --- |
| E1 | Latência por modelo × motor (ONNX Runtime, NCNN) × precisão (FP32, INT8) × threads | `resultados/E1_20261129`, `analise/tabelas/tab3_e1.csv` | INT8 nem sempre acelera (MBF ORT: 16,7 → 24,1 ms); SCRFD-500M INT8 no NCNN: 42,1 ms |
| E2 | LFW 1:1 e detecção (CelebA, ChokePoint) | `resultados/E2_LFW_20261129`, `E2det_*.csv` | MBF e EdgeFace-XS FP32: 99,30% (5.885 pares) |
| E3 | FNIR a FPIR de 1% e 0,1% × N (CelebA, conjunto aberto), por grupo | `resultados/E3pi_20261129` | MBF FP32, N = 1.000, k = 1: 0,126; mulheres 0,160 × homens 0,076 |
| E4 / E4i | Pipeline completo sem otimizações (vídeo do ChokePoint / imagens) | `resultados/E4_*`, `E4i_*`, `analise_video_20261129` | Referência 12,2 FPS e 52,3 J/pessoa (vídeo) |
| E5 | Ablação nenhuma → O1 → O1+O2 → O1+O2+O3 | `resultados/E5_*`, `analise_video_20261129` | 14,3 → 53,6 FPS e 35,6 → 8,7 J/pessoa (MBF) |
| H5 | Filtro por gênero (custo da busca e N\*) | `resultados/H5_*` | N\* = 19,7 mil / 12,0 mil / 9,0 mil (classificador com 1/2/4 threads) |
| E6 | 30 min contínuos com a ventoinha (estabilidade; H7 não testada, D39) | `resultados/E6_*` | ver `docs/PROGRESSO.md` |

Vereditos e recomendação: `docs/HIPOTESES.md`. Limitações: `docs/LIMITACOES.md`. Decisões: `docs/DECISOES.md`.

**Configuração recomendada (regra do protocolo):** SCRFD-500M INT8 no NCNN (480×384) + MBF FP32 no ONNX Runtime, rastreamento com extração a cada 15 quadros e detecção/extração em processos separados (3:1 núcleos).

## Como reproduzir

Passo a passo completo em `REPRODUCAO.md`: ambiente travado, dados com SHA-256, modelos, filas de medição no Pi, análise e um teste mínimo de reprodução. Em resumo:

```bash
uv venv --python 3.13 --seed .venv && .venv/bin/pip install --no-deps -r requirements-dev.txt && .venv/bin/pip install --no-deps -e .
.venv/bin/pytest -q tests/unit
```

## Dados, modelos e licenças

- Imagens, recortes, embeddings e modelos ficam fora do Git (`~/tcc-dados` e `~/tcc-modelos`), com o SHA-256 registrado. Nenhuma imagem de pessoa entra neste repositório.
- Bases: CelebA, LFW e ChokePoint, cada uma com seus termos de uso.
- Modelos: YuNet (OpenCV Zoo), SCRFD-500M e MBF (InsightFace `buffalo_sc`), EdgeFace-XS (repositório oficial) e `genderage` (InsightFace `buffalo_s`); origens e licenças em `configs/modelos.yaml`.
- Código: licença MIT (`LICENSE`). Ela não muda as licenças dos modelos nem das bases.
