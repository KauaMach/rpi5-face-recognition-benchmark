# Tabelas preliminares

Preliminar (protocolo curto, D23): IC com o número real de execuções válidas.

## Tab. 3 — E1: latência por configuração (ms)

p50/p95 = mediana das medianas/p95 das execuções válidas; IC95% por bootstrap das execuções. Pi 5, CPU.

| config | modelo | motor | precisao | threads | entrada | execucoes_validas | p50_total_ms | ic95_lo | ic95_hi | meia_largura_pct | p95_total_ms | p50_det_inf_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| o1_scrfd500m_ncnn_fp32_160x128_t4 | scrfd500m | ncnn | fp32 | 4 | 160x128 | 10 | 3.047 | 3.027 | 3.067 | 0.6674 | 3.118 | 2.387 |
| o1_scrfd500m_ncnn_fp32_320x256_t4 | scrfd500m | ncnn | fp32 | 4 | 320x256 | 10 | 11.72 | 11.68 | 11.81 | 0.5429 | 11.98 | 10.01 |
| o1_scrfd500m_ncnn_fp32_480x384_t4 | scrfd500m | ncnn | fp32 | 4 | 480x384 | 10 | 32.59 | 32.5 | 32.66 | 0.2444 | 33.7 | 28.57 |
| o1_scrfd500m_ncnn_int8_160x128_t4 | scrfd500m | ncnn | int8 | 4 | 160x128 | 10 | 2.322 | 2.314 | 2.327 | 0.2811 | 2.392 | 1.681 |
| o1_scrfd500m_ncnn_int8_320x256_t4 | scrfd500m | ncnn | int8 | 4 | 320x256 | 10 | 6.968 | 6.94 | 6.988 | 0.3431 | 7.084 | 5.262 |
| o1_scrfd500m_ncnn_int8_480x384_t4 | scrfd500m | ncnn | int8 | 4 | 480x384 | 10 | 17.38 | 17.3 | 17.46 | 0.4618 | 17.91 | 13.41 |

## H1 — ANOVA sobre log(mediana da execução)

η² parcial do motor, da precisão e da interação, por modelo e número de threads (só 640×640/112×112, ORT e NCNN).

|  |
|  |
