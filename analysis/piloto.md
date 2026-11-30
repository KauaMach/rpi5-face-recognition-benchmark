# Piloto curto (D23) — PILOTO_20261129_0720

Execuções: 15; válidas: 15; temperatura inicial: 56.8–74.3 °C

| Configuração | Execução | W da execução | M da execução | p50 (ms) após W | p95 (ms) após W |
| --- | --- | --- | --- | --- | --- |
| mbf_ort_fp32_t4 | mbf_ort_fp32_t4_r01 | 19 | 10 | 16.753 | 17.181 |
| mbf_ort_fp32_t4 | mbf_ort_fp32_t4_r02 | 19 | 10 | 16.676 | 17.232 |
| mbf_ort_fp32_t4 | mbf_ort_fp32_t4_r03 | 19 | 10 | 16.775 | 17.235 |
| mbf_ort_fp32_t4_spin0 | mbf_ort_fp32_t4_spin0_r01 | 19 | 20 | 17.367 | 17.828 |
| mbf_ort_fp32_t4_spin0 | mbf_ort_fp32_t4_spin0_r02 | 19 | 10 | 17.270 | 17.625 |
| mbf_ort_fp32_t4_spin0 | mbf_ort_fp32_t4_spin0_r03 | 19 | 10 | 17.164 | 17.612 |
| mbf_ort_int8_t4 | mbf_ort_int8_t4_r01 | 19 | 10 | 24.012 | 24.429 |
| mbf_ort_int8_t4 | mbf_ort_int8_t4_r02 | 19 | 10 | 24.953 | 25.358 |
| mbf_ort_int8_t4 | mbf_ort_int8_t4_r03 | 19 | 20 | 24.087 | 24.495 |
| yunet_ort_fp32_t4 | yunet_ort_fp32_t4_r01 | 19 | 10 | 40.671 | 44.016 |
| yunet_ort_fp32_t4 | yunet_ort_fp32_t4_r02 | 19 | 20 | 40.486 | 43.994 |
| yunet_ort_fp32_t4 | yunet_ort_fp32_t4_r03 | 19 | 20 | 40.519 | 43.985 |
| yunet_ort_int8_t4 | yunet_ort_int8_t4_r01 | 19 | 20 | 26.360 | 27.732 |
| yunet_ort_int8_t4 | yunet_ort_int8_t4_r02 | 19 | 20 | 26.361 | 28.643 |
| yunet_ort_int8_t4 | yunet_ort_int8_t4_r03 | 19 | 20 | 26.391 | 28.255 |

**W proposto = ⌈1,5 × 19⌉ = 29 iterações; M proposto = 20 iterações** (maiores valores entre as execuções).

Spinning (MBF, ORT FP32, 4 threads): p50 com allow_spinning=1: 16.753 ms; com 0: 17.270 ms.

P4 (custo do sysmon, MBF ORT FP32 4 threads): p50 com sysmon 16.753 ms; sem sysmon 16.623 ms; diferença +0.78% (critério < 1%).

Medianas por configuração (ms): {'mbf_ort_fp32_t4': 16.753, 'mbf_ort_fp32_t4_spin0': 17.27, 'mbf_ort_int8_t4': 24.087, 'yunet_ort_fp32_t4': 40.519, 'yunet_ort_int8_t4': 26.361}
