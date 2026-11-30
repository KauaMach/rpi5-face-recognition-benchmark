# Reprodução dos experimentos (frpi)

Passo a passo para refazer, do zero, os números do TCC. Todo número vem de um script deste repositório e de um CSV em `results/`.

Duas máquinas:
- notebook x86-64 com Linux: conversão, quantização, recortes, análise;
- Raspberry Pi 5 de 8 GB com o Active Cooler oficial e a fonte oficial Raspberry Pi (informada como de 25 W; negocia 5 A): toda medição de tempo, energia (estimada pelo PMIC) e temperatura.

Tempo total aproximado no Pi: 7 h.

## 1. Ambiente

Notebook (Python 3.13, `uv`):

```bash
uv venv --python 3.13 --seed .venv
.venv/bin/pip install --no-deps -r requirements-dev.txt   # lock exato; --no-deps evita o opencv-python do insightface
.venv/bin/pip install --no-deps -e .
.venv/bin/python scripts/check_env.py
.venv/bin/pytest -q tests/unit
cp configs/caminhos.exemplo.yaml configs/caminhos.yaml     # ajuste: dados em ~/tcc-dados, modelos em ~/tcc-modelos
```

Ferramentas do NCNN, só no notebook: compile `ncnnoptimize`, `ncnn2table` e `ncnn2int8` da tag 20261020 em `~/src/ncnn/build`.

Raspberry Pi 5 (Raspberry Pi OS / Debian 13, acesso por chave SSH; configuração em `configs/ssh_pi5.exemplo.conf`):

```bash
scp -F configs/ssh_pi5.conf scripts/pi_config_f1t2.sh pi5:~/      # governor performance, Wi-Fi/BT desligados, modo console (F1-T2)
scripts/pi.sh 'sudo -b setsid nohup bash ~/pi_config_f1t2.sh > ~/pi_config_f1t2.log 2>&1 < /dev/null'
scripts/sync_pi.sh                                                # envia o código (árvore Git limpa; grava GIT_COMMIT)
# no Pi: uv venv --python 3.13 ~/tcc/.venv && ~/tcc/.venv/bin/pip install --no-deps -r requirements-pi.txt && pip install --no-deps -e .
scripts/pi.sh 'cd ~/tcc/experimentos && ~/tcc/.venv/bin/pytest -q tests/unit'
```

Durante qualquer medição, nada mais roda no Pi. As filas usam uma trava (`~/tcc_fila.lock`), e o orquestrador usa uma trava por pasta de saída.

## 2. Dados (fora do Git, em `~/tcc-dados`)

Baixe cada base da página oficial e aceite os termos de uso.

| Base | O que baixar | Conferência |
| --- | --- | --- |
| CelebA | `img_align_celeba.zip`, `Anno/`, `Eval/` (versão alinhada) | `python -m frpi.io.celeba --raiz ~/tcc-dados/celeba --checar --testar-zip`; SHA-256 em `data/celeba.SHA256SUMS` |
| LFW | imagens originais e `pairs.txt` (ou `fetch_lfw_pairs(subset="10_folds", funneled=False)`, usando só os JPG) | `python -m frpi.io.lfw --raiz ~/tcc-dados/lfw_sk/lfw_home --checar`; `data/lfw.SHA256SUMS` |
| ChokePoint | `P1E_S1`–`P1E_S4` e `groundtruth` (`.tar.xz`), extraídos em `~/tcc-dados/chokepoint/ex/` (cada sessão traz um `.tar.xz` por câmera) | `python -m frpi.io.chokepoint --raiz ~/tcc-dados/chokepoint/ex --checar`; `data/chokepoint.SHA256SUMS` |

*Splits* (só IDs e nomes de arquivo, versionados; semente 20261129):

```bash
python scripts/make_splits.py --raiz ~/tcc-dados/lfw_sk/lfw_home                                   # LFW
python scripts/make_splits_celeba.py --celeba ~/tcc-dados/celeba --chokepoint ~/tcc-dados/chokepoint/ex
pytest -q tests/unit/test_splits.py                                                              # U12; os JSON regerados devem ser idênticos
```

Recortes de referência (FaceDetectorYN FP32; os índices versionados permitem conferir):

```bash
python scripts/gerar_recortes.py --raiz ~/tcc-dados/lfw_sk/lfw_home --saida ~/tcc-dados/recortes/lfw --modelo ~/tcc-modelos/orig/face_detection_yunet_2023mar.onnx
python scripts/gerar_recortes_celeba.py --raiz ~/tcc-dados/celeba --saida ~/tcc-dados/recortes/celeba --modelo ~/tcc-modelos/orig/face_detection_yunet_2023mar.onnx
```

## 3. Modelos (fora do Git, em `~/tcc-modelos`; SHA-256 conferido a cada carga, `configs/modelos.sha256`)

1. Baixe os originais nas origens de `configs/modelos.yaml`: YuNet 2023mar (OpenCV Zoo), `buffalo_sc` (SCRFD-500M e MBF) e `buffalo_s` (só o `genderage.onnx`, H5), todos da InsightFace v0.7; e o EdgeFace-XS γ = 0,6 (repositório oficial, commit ba95553).
2. Exporte o EdgeFace-XS: `python scripts/export_edgeface.py --repo ~/src/edgeface-gh --saida ~/tcc-modelos/onnx`.
3. Converta para NCNN FP32: `scripts/convert_ncnn.sh`. O EdgeFace-XS não converte (RC1). O SCRFD-500M sai em formas estáticas: 640×640 e, para o O1, 480×384, 320×256 e 160×128 (D36).
4. Gere o INT8:
   ```bash
   python scripts/preparar_calib.py        # 500 itens de calib.json (CelebA, D1 = a)
   python scripts/quantize_ort.py           # QDQ, por canal, MinMax; ativação QUInt8 (D29)
   bash scripts/quantize_ncnn.sh            # KL; SCRFD com imagens esticadas (D33)
   ```
   Os INT8 oficiais são os calibrados no CelebA (D33, D37). Os calibrados no LFW ficam em `~/tcc-modelos/int8_lfw_D25` (`configs/modelos_int8_lfw_D25.sha256`) e são usados com `FRPI_INT8=lfw_D25`.
5. Confira a matriz:
   ```bash
   python scripts/i4_ncnn.py
   python scripts/i5_int8.py --base celeba --json results/I5_<data>.json   # no Pi
   ```
6. Envie os modelos ao Pi (rsync de `~/tcc-modelos` sem `*/trabalho`).

## 4. Medições no Pi (filas; cada uma termina criando `results/FILA*_<data>/FIM`)

Lance cada fila no Pi, dentro de `~/tcc/experimentos`, com:

```bash
setsid nohup scripts/<fila>.sh <data> > ~/<fila>.out 2>&1 < /dev/null &
```

| Fila | Conteúdo | Saídas |
| --- | --- | --- |
| `fila_pi.sh` | embeddings do LFW (6 configurações) e E1 (`configs/e1.yaml`: 57 configurações × 10 execuções; W = 29, M = 200, T₀ = 63 °C; D29) | `results/E1_<data>/` |
| `fila3_pi.sh` | I5, paridade notebook × Pi, I7, tempo dos INT8 por amostra, E2 de detecção | `I5_pi_celeba_*`, `I7_pi_celeba_*`, `E2det_*` |
| `fila3b_pi.sh` | O1 no NCNN (taxa e tempo) e tempo do H5 | `E2det_o1ncnn_*`, `E1o1ncnn_*`, `H5_*.csv` |
| `fila3c_pi.sh` | embeddings do E3 no Pi das configurações reprovadas na paridade (D34) | `~/tcc-dados/emb_celeba_pi_completo` |
| `fila4a_pi.sh` | galerias do vídeo e I9 | `I9_*` |
| `fila4b_pi.sh` | E4 → E5a (O3, gerado de E4) → E5 (gerado de E4 e E5a) → E4i | `E4_*`, `E5a_*`, `E5_*`, `E4i_*` |

Antes da fila 4, gere no notebook a seleção e as configurações e envie-as ao Pi:

```bash
python analysis/selecao_f7t4.py --tab3 analysis/tables/tab3_e1.csv --e3 results/E3_<data>/acuracia.csv --e2det results/E2det_<data>.csv results/E2det_o1ncnn_<data>.csv --o2 results/E5a_O2_acc_<data>/resumo.csv --saida results/selecao_F7T4_<data>.json
python scripts/gerar_video.py e4 --selecao results/selecao_F7T4_<data>.json
```

O E6 (30 min contínuos, ventoinha padrão, partida pelo platô ocioso, D38/D39) roda por último.

## 5. Acurácia (notebook; D34, D35)

```bash
python scripts/emb_celeba.py --modelo mbf --motor ort --precisao fp32 --dir ~/tcc-dados/emb_celeba/oficial   # repetir por configuração
python scripts/paridade.py --csv results/paridade_notebook_pi_<data>.csv
python -m frpi.eval.e3_celeba --emb-dir <pasta> --saida results/E3_<data>
python scripts/acuracia_video.py --config "scrfd500m ncnn int8 mbf ort fp32" --entrada 640x640 --K 1 --tau <τ do E3> --saida results/E4acc_<data> --rotulo <rótulo>
python scripts/h5.py preparar|acuracia|analisar ...
```

## 6. Tabelas, figuras e checagens

```bash
python analysis/gerar_tudo.py --e1 results/E1_<data> results/E1o1ncnn_<data> --e2 results/E2_LFW_<data> --e3 results/E3pi_<data> \
    --e3-sens results/E3_<data>/acuracia_int8_lfw_D25.csv --e2det results/E2det_<data>.csv results/E2det_o1ncnn_<data>.csv --o1 results/O1_deteccao_<data>.csv
python analysis/figures.py --tabelas analysis/tables --e3 results/E3pi_<data>             # figuras em cor -> analysis/figures/
python analysis/figures.py --tabelas analysis/tables --e3 results/E3pi_<data> --estilo cinza   # versão em preto e branco -> analysis/figures_cinza/
python analysis/video.py results/E4_<data> results/E5a_<data> results/E5_<data>
python analysis/verificar_resultados.py --data <data>
```

## 7. Teste mínimo de reprodução (F10-T4)

Num clone limpo, com dados e modelos nos caminhos acima:

```bash
# E2: MBF, ONNX Runtime, FP32, no Pi (LFW, 10 partições)
python scripts/e2_lfw.py --modelo mbf --motor ort --precisao fp32 --threads 4 --exp E2repro --csv results/E2repro_<data>.csv --maquina pi
```

Compare com `results/E2piloto_20261129.csv` (mesmo script e mesma configuração). A acurácia precisa bater; os embeddings ORT FP32 são deterministas (I6).
