# Tabelas preliminares

Preliminar (protocolo curto, D23): IC com o número real de execuções válidas.

## Tab. 3 — E1: latência por configuração (ms)

p50/p95 = mediana das medianas/p95 das execuções válidas; IC95% por bootstrap das execuções. Pi 5, CPU.

| config | modelo | motor | precisao | threads | entrada | execucoes_validas | p50_total_ms | ic95_lo | ic95_hi | meia_largura_pct | p95_total_ms | p50_ext_inf_ms | p50_det_inf_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| edgeface_xs_ort_fp32_t1 | edgeface_xs | ort | fp32 | 1 | 112x112 | 10 | 16.63 | 16.5 | 16.78 | 0.8164 | 16.83 | 16.36 |  |
| edgeface_xs_ort_fp32_t2 | edgeface_xs | ort | fp32 | 2 | 112x112 | 10 | 10.53 | 10.47 | 10.6 | 0.6191 | 10.62 | 10.25 |  |
| edgeface_xs_ort_fp32_t4 | edgeface_xs | ort | fp32 | 4 | 112x112 | 10 | 7.826 | 7.76 | 7.853 | 0.5908 | 7.939 | 7.539 |  |
| edgeface_xs_ort_int8_t1 | edgeface_xs | ort | int8 | 1 | 112x112 | 10 | 13.93 | 13.86 | 13.99 | 0.4658 | 14.07 | 13.58 |  |
| edgeface_xs_ort_int8_t2 | edgeface_xs | ort | int8 | 2 | 112x112 | 10 | 10.23 | 10.18 | 10.33 | 0.7207 | 10.35 | 9.925 |  |
| edgeface_xs_ort_int8_t4 | edgeface_xs | ort | int8 | 4 | 112x112 | 10 | 8.743 | 8.709 | 8.76 | 0.2913 | 8.922 | 8.442 |  |
| facedetectoryn_ocv_fp32_t1 | facedetectoryn | ocv | fp32 | 1 | 640x640 | 10 | 62.73 | 62.43 | 63.25 | 0.6529 | 63.23 |  | 61.95 |
| facedetectoryn_ocv_fp32_t2 | facedetectoryn | ocv | fp32 | 2 | 640x640 | 10 | 40.32 | 40 | 40.8 | 0.9892 | 40.79 |  | 39.81 |
| o1_facedetectoryn_160x120_t4 | facedetectoryn | ocv | fp32 | 4 | 160x120 | 10 | 1.505 | 1.498 | 1.513 | 0.4865 | 1.545 |  | 1.352 |
| o1_facedetectoryn_320x240_t4 | facedetectoryn | ocv | fp32 | 4 | 320x240 | 10 | 5.682 | 5.644 | 5.714 | 0.6201 | 5.768 |  | 5.444 |
| o1_facedetectoryn_480x360_t4 | facedetectoryn | ocv | fp32 | 4 | 480x360 | 10 | 13.97 | 13.91 | 14.03 | 0.4233 | 14.15 |  | 13.68 |
| o1_facedetectoryn_640x480_t4 | facedetectoryn | ocv | fp32 | 4 | 640x480 | 10 | 26.49 | 26.4 | 26.63 | 0.4245 | 26.95 |  | 26.15 |
| facedetectoryn_ocv_fp32_t4 | facedetectoryn | ocv | fp32 | 4 | 640x640 | 10 | 37.37 | 37.15 | 37.59 | 0.5971 | 38.05 |  | 36.99 |
| mbf_ncnn_fp32_t1 | mbf | ncnn | fp32 | 1 | 112x112 | 10 | 33.94 | 33.9 | 33.96 | 0.08601 | 34.11 | 33.68 |  |
| mbf_ncnn_fp32_t2 | mbf | ncnn | fp32 | 2 | 112x112 | 10 | 22.16 | 22.13 | 22.24 | 0.263 | 22.32 | 21.92 |  |
| mbf_ncnn_fp32_t4 | mbf | ncnn | fp32 | 4 | 112x112 | 10 | 17.83 | 17.74 | 17.93 | 0.5309 | 18.38 | 17.57 |  |
| mbf_ncnn_int8_t1 | mbf | ncnn | int8 | 1 | 112x112 | 10 | 24.89 | 24.78 | 25.63 | 1.717 | 25.09 | 24.63 |  |
| mbf_ncnn_int8_t2 | mbf | ncnn | int8 | 2 | 112x112 | 10 | 17.11 | 17.09 | 17.13 | 0.09877 | 17.28 | 16.85 |  |
| mbf_ncnn_int8_t4 | mbf | ncnn | int8 | 4 | 112x112 | 10 | 15.54 | 15.47 | 15.68 | 0.6698 | 15.97 | 15.26 |  |
| mbf_ort_fp32_t1 | mbf | ort | fp32 | 1 | 112x112 | 10 | 43.93 | 43.85 | 44.1 | 0.2823 | 44.34 | 43.67 |  |
| mbf_ort_fp32_t2 | mbf | ort | fp32 | 2 | 112x112 | 10 | 25.24 | 25.21 | 25.28 | 0.1382 | 25.47 | 24.96 |  |
| mbf_ort_fp32_t4 | mbf | ort | fp32 | 4 | 112x112 | 10 | 16.71 | 16.67 | 16.75 | 0.2588 | 17.1 | 16.42 |  |
| mbf_ort_int8_t1 | mbf | ort | int8 | 1 | 112x112 | 10 | 43.33 | 43.28 | 43.45 | 0.1947 | 43.71 | 43.06 |  |
| mbf_ort_int8_t2 | mbf | ort | int8 | 2 | 112x112 | 10 | 27.8 | 27.72 | 28.57 | 1.523 | 27.97 | 27.52 |  |
| mbf_ort_int8_t4 | mbf | ort | int8 | 4 | 112x112 | 10 | 24.06 | 24.01 | 24.29 | 0.5727 | 24.49 | 23.77 |  |
| scrfd500m_ncnn_fp32_t1 | scrfd500m | ncnn | fp32 | 1 | 640x640 | 10 | 91.05 | 90.86 | 91.39 | 0.2931 | 92.28 |  | 82.47 |
| scrfd500m_ncnn_fp32_t2 | scrfd500m | ncnn | fp32 | 2 | 640x640 | 10 | 83.9 | 83.75 | 83.99 | 0.1418 | 85.44 |  | 75.24 |
| scrfd500m_ncnn_fp32_t4 | scrfd500m | ncnn | fp32 | 4 | 640x640 | 10 | 83.36 | 83.04 | 83.55 | 0.3079 | 86.37 |  | 74.71 |
| scrfd500m_ncnn_int8_t1 | scrfd500m | ncnn | int8 | 1 | 640x640 | 10 | 48.59 | 48.34 | 48.96 | 0.6343 | 48.94 |  | 40.04 |
| scrfd500m_ncnn_int8_t2 | scrfd500m | ncnn | int8 | 2 | 640x640 | 10 | 42.11 | 42 | 42.28 | 0.3388 | 42.72 |  | 33.47 |
| scrfd500m_ncnn_int8_t4 | scrfd500m | ncnn | int8 | 4 | 640x640 | 10 | 42.09 | 41.9 | 42.2 | 0.3586 | 42.92 |  | 33.49 |
| scrfd500m_ort_fp32_t1 | scrfd500m | ort | fp32 | 1 | 640x640 | 10 | 100.5 | 100.4 | 100.8 | 0.1556 | 101 |  | 91.96 |
| scrfd500m_ort_fp32_t2 | scrfd500m | ort | fp32 | 2 | 640x640 | 10 | 62.2 | 62.12 | 62.28 | 0.1324 | 62.87 |  | 53.6 |
| o1_scrfd500m_ort_fp32_160x120_t4 | scrfd500m | ort | fp32 | 4 | 160x120 | 10 | 3.123 | 3.099 | 3.132 | 0.518 | 3.199 |  | 2.401 |
| o1_scrfd500m_ort_fp32_320x240_t4 | scrfd500m | ort | fp32 | 4 | 320x240 | 10 | 9.068 | 9.042 | 9.134 | 0.507 | 9.379 |  | 7.31 |
| o1_scrfd500m_ort_fp32_480x360_t4 | scrfd500m | ort | fp32 | 4 | 480x360 | 10 | 22.2 | 22.1 | 22.4 | 0.691 | 23.82 |  | 17.93 |
| o1_scrfd500m_ort_fp32_640x480_t4 | scrfd500m | ort | fp32 | 4 | 640x480 | 10 | 38.27 | 38.18 | 38.34 | 0.2046 | 41.65 |  | 31.34 |
| scrfd500m_ort_fp32_t4 | scrfd500m | ort | fp32 | 4 | 640x640 | 10 | 52.29 | 52.14 | 52.36 | 0.2059 | 56.54 |  | 43.08 |
| scrfd500m_ort_int8_t1 | scrfd500m | ort | int8 | 1 | 640x640 | 10 | 55.5 | 55.25 | 56.21 | 0.873 | 56.01 |  | 46.73 |
| scrfd500m_ort_int8_t2 | scrfd500m | ort | int8 | 2 | 640x640 | 10 | 39.07 | 38.91 | 39.2 | 0.3807 | 39.53 |  | 30.3 |
| o1_scrfd500m_ort_int8_160x120_t4 | scrfd500m | ort | int8 | 4 | 160x120 | 10 | 1.973 | 1.96 | 1.986 | 0.6599 | 2.07 |  | 1.297 |
| o1_scrfd500m_ort_int8_320x240_t4 | scrfd500m | ort | int8 | 4 | 320x240 | 10 | 5.946 | 5.928 | 5.967 | 0.3283 | 6.046 |  | 4.063 |
| o1_scrfd500m_ort_int8_480x360_t4 | scrfd500m | ort | int8 | 4 | 480x360 | 10 | 14.54 | 14.49 | 14.61 | 0.4121 | 15.15 |  | 10.27 |
| o1_scrfd500m_ort_int8_640x480_t4 | scrfd500m | ort | int8 | 4 | 640x480 | 10 | 25.76 | 25.71 | 25.87 | 0.2987 | 27.4 |  | 18.7 |
| scrfd500m_ort_int8_t4 | scrfd500m | ort | int8 | 4 | 640x640 | 10 | 35.67 | 35.51 | 35.92 | 0.5693 | 38.28 |  | 26.44 |
| yunet_ncnn_fp32_t1 | yunet | ncnn | fp32 | 1 | 640x640 | 10 | 59.01 | 58.68 | 59.16 | 0.407 | 59.81 |  | 57.29 |
| yunet_ncnn_fp32_t2 | yunet | ncnn | fp32 | 2 | 640x640 | 10 | 54.72 | 54.59 | 54.86 | 0.2478 | 55.95 |  | 52.98 |
| yunet_ncnn_fp32_t4 | yunet | ncnn | fp32 | 4 | 640x640 | 10 | 56.46 | 56.33 | 56.71 | 0.3347 | 58.84 |  | 54.72 |
| yunet_ncnn_int8_t1 | yunet | ncnn | int8 | 1 | 640x640 | 10 | 69.86 | 69.71 | 71.68 | 1.408 | 70.24 |  | 68.13 |
| yunet_ncnn_int8_t2 | yunet | ncnn | int8 | 2 | 640x640 | 10 | 52.19 | 52.05 | 52.78 | 0.702 | 53.06 |  | 50.44 |
| yunet_ncnn_int8_t4 | yunet | ncnn | int8 | 4 | 640x640 | 10 | 47.65 | 47.32 | 48.02 | 0.7272 | 49.28 |  | 45.86 |
| yunet_ort_fp32_t1 | yunet | ort | fp32 | 1 | 640x640 | 10 | 60.15 | 59.72 | 60.35 | 0.5247 | 60.96 |  | 58.41 |
| yunet_ort_fp32_t2 | yunet | ort | fp32 | 2 | 640x640 | 10 | 40.86 | 40.81 | 41.15 | 0.4218 | 41.61 |  | 39.04 |
| yunet_ort_fp32_t4 | yunet | ort | fp32 | 4 | 640x640 | 10 | 40.37 | 40.11 | 40.7 | 0.7217 | 44.55 |  | 38.13 |
| yunet_ort_int8_t1 | yunet | ort | int8 | 1 | 640x640 | 10 | 39.3 | 39.13 | 39.36 | 0.2876 | 39.64 |  | 37.49 |
| yunet_ort_int8_t2 | yunet | ort | int8 | 2 | 640x640 | 10 | 27.47 | 27.42 | 27.54 | 0.2203 | 27.85 |  | 25.62 |
| yunet_ort_int8_t4 | yunet | ort | int8 | 4 | 640x640 | 10 | 26.32 | 26.25 | 26.36 | 0.2113 | 27.8 |  | 23.98 |
| o1_scrfd500m_ncnn_fp32_160x128_t4 | scrfd500m | ncnn | fp32 | 4 | 160x128 | 10 | 3.047 | 3.027 | 3.067 | 0.6674 | 3.118 |  | 2.387 |
| o1_scrfd500m_ncnn_fp32_320x256_t4 | scrfd500m | ncnn | fp32 | 4 | 320x256 | 10 | 11.72 | 11.68 | 11.81 | 0.5429 | 11.98 |  | 10.01 |
| o1_scrfd500m_ncnn_fp32_480x384_t4 | scrfd500m | ncnn | fp32 | 4 | 480x384 | 10 | 32.59 | 32.5 | 32.66 | 0.2444 | 33.7 |  | 28.57 |
| o1_scrfd500m_ncnn_int8_160x128_t4 | scrfd500m | ncnn | int8 | 4 | 160x128 | 10 | 2.322 | 2.314 | 2.327 | 0.2811 | 2.392 |  | 1.681 |
| o1_scrfd500m_ncnn_int8_320x256_t4 | scrfd500m | ncnn | int8 | 4 | 320x256 | 10 | 6.968 | 6.94 | 6.988 | 0.3431 | 7.084 |  | 5.262 |
| o1_scrfd500m_ncnn_int8_480x384_t4 | scrfd500m | ncnn | int8 | 4 | 480x384 | 10 | 17.38 | 17.3 | 17.46 | 0.4618 | 17.91 |  | 13.41 |

## H1 — ANOVA sobre log(mediana da execução)

η² parcial do motor, da precisão e da interação, por modelo e número de threads (só 640×640/112×112, ORT e NCNN).

| modelo | threads | eta2p_motor | eta2p_precisao | eta2p_interacao | motor_maior_que_precisao |
| --- | --- | --- | --- | --- | --- |
| mbf | 1 | 0.9981 | 0.9877 | 0.9852 | True |
| mbf | 2 | 0.9977 | 0.9641 | 0.9933 | True |
| mbf | 4 | 0.9925 | 0.9806 | 0.9958 | True |
| scrfd500m | 1 | 0.9668 | 0.9988 | 0.3954 | False |
| scrfd500m | 2 | 0.9983 | 0.9998 | 0.9953 | False |
| scrfd500m | 4 | 0.9973 | 0.9991 | 0.9887 | False |
| yunet | 1 | 0.9932 | 0.9649 | 0.994 | True |
| yunet | 2 | 0.999 | 0.9957 | 0.9935 | True |
| yunet | 4 | 0.9992 | 0.998 | 0.9893 | True |

## Tab. 4 — E2: LFW (10 partições)

Pares com detecção nas duas imagens (D27); embeddings gerados no Pi; INT8 calibrados no LFW (D25).

| extrator | motor | precisao | acuracia_pct | acuracia_desvio | publicado_pct | n_pares | pares_excluidos_sem_deteccao |
| --- | --- | --- | --- | --- | --- | --- | --- |
| edgeface_xs | ort | fp32 | 99.3 | 0.003512 | 99.73 | 5885 | 115 |
| edgeface_xs | ort | int8 | 98.78 | 0.005044 | 99.73 | 5885 | 115 |
| mbf | ncnn | fp32 | 99.3 | 0.004176 | 99.7 | 5885 | 115 |
| mbf | ncnn | int8 | 99.3 | 0.003667 | 99.7 | 5885 | 115 |
| mbf | ort | fp32 | 99.3 | 0.004176 | 99.7 | 5885 | 115 |
| mbf | ort | int8 | 99.25 | 0.003895 | 99.7 | 5885 | 115 |

## Tab. 5 — E3: conjunto aberto no CelebA (D31)

Média e desvio entre os 5 sorteios; τ pelo quantil dos escores não cadastrados; INT8 oficiais (CelebA, D33).

| extrator | motor | precisao | calibracao | n_galeria | k | fpir_alvo | fnir_media | fnir_desvio | tpir_rank1_media | fpir_obtido_media | limiar_medio | sorteios | n_nao_cadastradas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| edgeface_xs | ort | fp32 | - | 100 | 1 | 0.001 | 0.143 | 0.03403 | 0.9534 | 0.001009 | 0.4666 | 5 | 8.424e+04 |
| edgeface_xs | ort | fp32 | - | 100 | 1 | 0.01 | 0.0861 | 0.02746 | 0.9534 | 0.01001 | 0.3934 | 5 | 8.424e+04 |
| edgeface_xs | ort | fp32 | - | 100 | 5 | 0.001 | 0.05168 | 0.008788 | 0.9796 | 0.001009 | 0.4899 | 5 | 8.424e+04 |
| edgeface_xs | ort | fp32 | - | 100 | 5 | 0.01 | 0.03339 | 0.008508 | 0.9796 | 0.01001 | 0.4109 | 5 | 8.424e+04 |
| edgeface_xs | ort | fp32 | - | 1000 | 1 | 0.001 | 0.6965 | 0.07981 | 0.9302 | 0.00101 | 0.6986 | 5 | 7.601e+04 |
| edgeface_xs | ort | fp32 | - | 1000 | 1 | 0.01 | 0.1503 | 0.01264 | 0.9302 | 0.01001 | 0.4652 | 5 | 7.601e+04 |
| edgeface_xs | ort | fp32 | - | 1000 | 5 | 0.001 | 0.5918 | 0.1005 | 0.9695 | 0.00101 | 0.7762 | 5 | 7.601e+04 |
| edgeface_xs | ort | fp32 | - | 1000 | 5 | 0.01 | 0.05294 | 0.004289 | 0.9695 | 0.01001 | 0.4838 | 5 | 7.601e+04 |
| edgeface_xs | ort | fp32 | - | 5000 | 1 | 0.001 | 0.9267 | 0.002058 | 0.9073 | 0.001016 | 0.8008 | 5 | 3.938e+04 |
| edgeface_xs | ort | fp32 | - | 5000 | 1 | 0.01 | 0.4736 | 0.0316 | 0.9073 | 0.01002 | 0.6256 | 5 | 3.938e+04 |
| edgeface_xs | ort | fp32 | - | 5000 | 5 | 0.001 | 0.9156 | 0.01757 | 0.9623 | 0.001016 | 0.8639 | 5 | 3.938e+04 |
| edgeface_xs | ort | fp32 | - | 5000 | 5 | 0.01 | 0.377 | 0.05131 | 0.9623 | 0.01002 | 0.7195 | 5 | 3.938e+04 |
| edgeface_xs | ort | int8 | celeba | 100 | 1 | 0.001 | 0.3794 | 0.03083 | 0.9116 | 0.001009 | 0.465 | 5 | 8.424e+04 |
| edgeface_xs | ort | int8 | celeba | 100 | 1 | 0.01 | 0.2339 | 0.03471 | 0.9116 | 0.01001 | 0.3999 | 5 | 8.424e+04 |
| edgeface_xs | ort | int8 | celeba | 100 | 5 | 0.001 | 0.1247 | 0.003694 | 0.9732 | 0.001009 | 0.496 | 5 | 8.424e+04 |
| edgeface_xs | ort | int8 | celeba | 100 | 5 | 0.01 | 0.06798 | 0.008094 | 0.9732 | 0.01001 | 0.4236 | 5 | 8.424e+04 |
| edgeface_xs | ort | int8 | celeba | 1000 | 1 | 0.001 | 0.7199 | 0.04593 | 0.8259 | 0.00101 | 0.5714 | 5 | 7.601e+04 |
| edgeface_xs | ort | int8 | celeba | 1000 | 1 | 0.01 | 0.4078 | 0.01062 | 0.8259 | 0.01001 | 0.4643 | 5 | 7.601e+04 |
| edgeface_xs | ort | int8 | celeba | 1000 | 5 | 0.001 | 0.5933 | 0.0994 | 0.9494 | 0.00101 | 0.6684 | 5 | 7.601e+04 |
| edgeface_xs | ort | int8 | celeba | 1000 | 5 | 0.01 | 0.1368 | 0.006236 | 0.9494 | 0.01001 | 0.4903 | 5 | 7.601e+04 |
| edgeface_xs | ort | int8 | celeba | 5000 | 1 | 0.001 | 0.9288 | 0.004293 | 0.7597 | 0.001016 | 0.6746 | 5 | 3.938e+04 |
| edgeface_xs | ort | int8 | celeba | 5000 | 1 | 0.01 | 0.5799 | 0.01224 | 0.7597 | 0.01002 | 0.5256 | 5 | 3.938e+04 |
| edgeface_xs | ort | int8 | celeba | 5000 | 5 | 0.001 | 0.9015 | 0.0208 | 0.9283 | 0.001016 | 0.7637 | 5 | 3.938e+04 |
| edgeface_xs | ort | int8 | celeba | 5000 | 5 | 0.01 | 0.3776 | 0.04007 | 0.9283 | 0.01002 | 0.6051 | 5 | 3.938e+04 |
| mbf | ncnn | fp32 | - | 100 | 1 | 0.001 | 0.1131 | 0.02831 | 0.9568 | 0.001009 | 0.3587 | 5 | 8.424e+04 |
| mbf | ncnn | fp32 | - | 100 | 1 | 0.01 | 0.06994 | 0.02506 | 0.9568 | 0.01001 | 0.2968 | 5 | 8.424e+04 |
| mbf | ncnn | fp32 | - | 100 | 5 | 0.001 | 0.04219 | 0.008173 | 0.9824 | 0.001009 | 0.3872 | 5 | 8.424e+04 |
| mbf | ncnn | fp32 | - | 100 | 5 | 0.01 | 0.02832 | 0.008698 | 0.9824 | 0.01001 | 0.3196 | 5 | 8.424e+04 |
| mbf | ncnn | fp32 | - | 1000 | 1 | 0.001 | 0.7021 | 0.0601 | 0.9389 | 0.00101 | 0.6079 | 5 | 7.601e+04 |
| mbf | ncnn | fp32 | - | 1000 | 1 | 0.01 | 0.1259 | 0.01134 | 0.9389 | 0.01001 | 0.3563 | 5 | 7.601e+04 |
| mbf | ncnn | fp32 | - | 1000 | 5 | 0.001 | 0.598 | 0.09103 | 0.9722 | 0.00101 | 0.7062 | 5 | 7.601e+04 |
| mbf | ncnn | fp32 | - | 1000 | 5 | 0.01 | 0.04327 | 0.0048 | 0.9722 | 0.01001 | 0.3818 | 5 | 7.601e+04 |
| mbf | ncnn | fp32 | - | 5000 | 1 | 0.001 | 0.9335 | 0.004523 | 0.9215 | 0.001016 | 0.7289 | 5 | 3.938e+04 |
| mbf | ncnn | fp32 | - | 5000 | 1 | 0.01 | 0.4649 | 0.03155 | 0.9215 | 0.01002 | 0.5271 | 5 | 3.938e+04 |
| mbf | ncnn | fp32 | - | 5000 | 5 | 0.001 | 0.9189 | 0.01976 | 0.9663 | 0.001016 | 0.809 | 5 | 3.938e+04 |
| mbf | ncnn | fp32 | - | 5000 | 5 | 0.01 | 0.357 | 0.05219 | 0.9663 | 0.01002 | 0.6333 | 5 | 3.938e+04 |
| mbf | ncnn | int8 | celeba | 100 | 1 | 0.001 | 0.1556 | 0.03456 | 0.9521 | 0.001009 | 0.3725 | 5 | 8.424e+04 |
| mbf | ncnn | int8 | celeba | 100 | 1 | 0.01 | 0.0993 | 0.0273 | 0.9521 | 0.01001 | 0.314 | 5 | 8.424e+04 |
| mbf | ncnn | int8 | celeba | 100 | 5 | 0.001 | 0.05165 | 0.008011 | 0.9822 | 0.001009 | 0.4068 | 5 | 8.424e+04 |
| mbf | ncnn | int8 | celeba | 100 | 5 | 0.01 | 0.03335 | 0.006559 | 0.9822 | 0.01001 | 0.3403 | 5 | 8.424e+04 |
| mbf | ncnn | int8 | celeba | 1000 | 1 | 0.001 | 0.6987 | 0.05434 | 0.9264 | 0.00101 | 0.5846 | 5 | 7.601e+04 |
| mbf | ncnn | int8 | celeba | 1000 | 1 | 0.01 | 0.1738 | 0.01164 | 0.9264 | 0.01001 | 0.3717 | 5 | 7.601e+04 |
| mbf | ncnn | int8 | celeba | 1000 | 5 | 0.001 | 0.5895 | 0.09131 | 0.9715 | 0.00101 | 0.6855 | 5 | 7.601e+04 |
| mbf | ncnn | int8 | celeba | 1000 | 5 | 0.01 | 0.05456 | 0.005325 | 0.9715 | 0.01001 | 0.4004 | 5 | 7.601e+04 |
| mbf | ncnn | int8 | celeba | 5000 | 1 | 0.001 | 0.929 | 0.007751 | 0.9013 | 0.001016 | 0.7061 | 5 | 3.938e+04 |
| mbf | ncnn | int8 | celeba | 5000 | 1 | 0.01 | 0.4714 | 0.03713 | 0.9013 | 0.01002 | 0.5071 | 5 | 3.938e+04 |
| mbf | ncnn | int8 | celeba | 5000 | 5 | 0.001 | 0.918 | 0.02358 | 0.9636 | 0.001016 | 0.7945 | 5 | 3.938e+04 |
| mbf | ncnn | int8 | celeba | 5000 | 5 | 0.01 | 0.3585 | 0.05801 | 0.9636 | 0.01002 | 0.6142 | 5 | 3.938e+04 |
| mbf | ort | fp32 | - | 100 | 1 | 0.001 | 0.1131 | 0.02831 | 0.9568 | 0.001009 | 0.3587 | 5 | 8.424e+04 |
| mbf | ort | fp32 | - | 100 | 1 | 0.01 | 0.06994 | 0.02506 | 0.9568 | 0.01001 | 0.2968 | 5 | 8.424e+04 |
| mbf | ort | fp32 | - | 100 | 5 | 0.001 | 0.04219 | 0.008173 | 0.9824 | 0.001009 | 0.3872 | 5 | 8.424e+04 |
| mbf | ort | fp32 | - | 100 | 5 | 0.01 | 0.02832 | 0.008698 | 0.9824 | 0.01001 | 0.3196 | 5 | 8.424e+04 |
| mbf | ort | fp32 | - | 1000 | 1 | 0.001 | 0.7021 | 0.06011 | 0.9389 | 0.00101 | 0.6079 | 5 | 7.601e+04 |
| mbf | ort | fp32 | - | 1000 | 1 | 0.01 | 0.1259 | 0.01134 | 0.9389 | 0.01001 | 0.3563 | 5 | 7.601e+04 |
| mbf | ort | fp32 | - | 1000 | 5 | 0.001 | 0.598 | 0.09103 | 0.9722 | 0.00101 | 0.7062 | 5 | 7.601e+04 |
| mbf | ort | fp32 | - | 1000 | 5 | 0.01 | 0.04327 | 0.0048 | 0.9722 | 0.01001 | 0.3818 | 5 | 7.601e+04 |
| mbf | ort | fp32 | - | 5000 | 1 | 0.001 | 0.9335 | 0.004523 | 0.9215 | 0.001016 | 0.7289 | 5 | 3.938e+04 |
| mbf | ort | fp32 | - | 5000 | 1 | 0.01 | 0.4649 | 0.03155 | 0.9215 | 0.01002 | 0.5271 | 5 | 3.938e+04 |
| mbf | ort | fp32 | - | 5000 | 5 | 0.001 | 0.9189 | 0.01976 | 0.9663 | 0.001016 | 0.809 | 5 | 3.938e+04 |
| mbf | ort | fp32 | - | 5000 | 5 | 0.01 | 0.357 | 0.05219 | 0.9663 | 0.01002 | 0.6333 | 5 | 3.938e+04 |
| mbf | ort | int8 | celeba | 100 | 1 | 0.001 | 0.1393 | 0.02516 | 0.9565 | 0.001009 | 0.3618 | 5 | 8.424e+04 |
| mbf | ort | int8 | celeba | 100 | 1 | 0.01 | 0.08316 | 0.02863 | 0.9565 | 0.01001 | 0.2996 | 5 | 8.424e+04 |
| mbf | ort | int8 | celeba | 100 | 5 | 0.001 | 0.04635 | 0.009834 | 0.981 | 0.001009 | 0.3908 | 5 | 8.424e+04 |
| mbf | ort | int8 | celeba | 100 | 5 | 0.01 | 0.03133 | 0.008512 | 0.981 | 0.01001 | 0.3243 | 5 | 8.424e+04 |
| mbf | ort | int8 | celeba | 1000 | 1 | 0.001 | 0.6923 | 0.06486 | 0.9325 | 0.00101 | 0.5768 | 5 | 7.601e+04 |
| mbf | ort | int8 | celeba | 1000 | 1 | 0.01 | 0.1532 | 0.0109 | 0.9325 | 0.01001 | 0.3575 | 5 | 7.601e+04 |
| mbf | ort | int8 | celeba | 1000 | 5 | 0.001 | 0.5734 | 0.1028 | 0.9711 | 0.00101 | 0.6765 | 5 | 7.601e+04 |
| mbf | ort | int8 | celeba | 1000 | 5 | 0.01 | 0.04975 | 0.005115 | 0.9711 | 0.01001 | 0.3858 | 5 | 7.601e+04 |
| mbf | ort | int8 | celeba | 5000 | 1 | 0.001 | 0.9324 | 0.005881 | 0.9087 | 0.001016 | 0.6988 | 5 | 3.938e+04 |
| mbf | ort | int8 | celeba | 5000 | 1 | 0.01 | 0.4699 | 0.03429 | 0.9087 | 0.01002 | 0.5024 | 5 | 3.938e+04 |
| mbf | ort | int8 | celeba | 5000 | 5 | 0.001 | 0.9152 | 0.02407 | 0.9645 | 0.001016 | 0.7863 | 5 | 3.938e+04 |
| mbf | ort | int8 | celeba | 5000 | 5 | 0.01 | 0.3537 | 0.04211 | 0.9645 | 0.01002 | 0.6103 | 5 | 3.938e+04 |

## Tab. 5b — E3 por grupo (Male), N = 10³, FPIR global de 1%

FNIR e FPIR de cada grupo no τ global (plano, F7-T3).

| extrator | motor | precisao | k | grupo | fnir_media | fnir_desvio | fpir_obtido_media |
| --- | --- | --- | --- | --- | --- | --- | --- |
| edgeface_xs | ort | fp32 | 1 | female | 0.1863 | 0.01342 | 0.01417 |
| edgeface_xs | ort | fp32 | 1 | male | 0.0983 | 0.01092 | 0.004537 |
| edgeface_xs | ort | fp32 | 5 | female | 0.06953 | 0.006388 | 0.01416 |
| edgeface_xs | ort | fp32 | 5 | male | 0.02968 | 0.002335 | 0.004555 |
| edgeface_xs | ort | int8 | 1 | female | 0.4855 | 0.00974 | 0.01428 |
| edgeface_xs | ort | int8 | 1 | male | 0.2957 | 0.01044 | 0.004396 |
| edgeface_xs | ort | int8 | 5 | female | 0.1756 | 0.008199 | 0.01467 |
| edgeface_xs | ort | int8 | 5 | male | 0.08222 | 0.002672 | 0.003873 |
| mbf | ncnn | fp32 | 1 | female | 0.1602 | 0.01226 | 0.01458 |
| mbf | ncnn | fp32 | 1 | male | 0.07641 | 0.01068 | 0.004 |
| mbf | ncnn | fp32 | 5 | female | 0.05787 | 0.006438 | 0.01439 |
| mbf | ncnn | fp32 | 5 | male | 0.02282 | 0.003545 | 0.004245 |
| mbf | ncnn | int8 | 1 | female | 0.2187 | 0.01036 | 0.01454 |
| mbf | ncnn | int8 | 1 | male | 0.1089 | 0.0142 | 0.004049 |
| mbf | ncnn | int8 | 5 | female | 0.07193 | 0.006826 | 0.01424 |
| mbf | ncnn | int8 | 5 | male | 0.0302 | 0.003724 | 0.004446 |
| mbf | ort | fp32 | 1 | female | 0.1602 | 0.01226 | 0.01458 |
| mbf | ort | fp32 | 1 | male | 0.07641 | 0.01068 | 0.004 |
| mbf | ort | fp32 | 5 | female | 0.05787 | 0.006438 | 0.01439 |
| mbf | ort | fp32 | 5 | male | 0.02282 | 0.003545 | 0.004245 |
| mbf | ort | int8 | 1 | female | 0.1933 | 0.01182 | 0.01467 |
| mbf | ort | int8 | 1 | male | 0.09537 | 0.01004 | 0.003878 |
| mbf | ort | int8 | 5 | female | 0.06552 | 0.00702 | 0.01433 |
| mbf | ort | int8 | 5 | male | 0.02764 | 0.002885 | 0.004324 |

## Tab. 5c — Sensibilidade do INT8 à calibração (E3, N = 10³, FPIR de 1%)

FNIR médio com os INT8 calibrados no CelebA (oficiais) e no LFW (arquivados, D33). Os embeddings dos INT8 do LFW foram calculados no notebook (x86); onde o E3 oficial usa os do Pi (EdgeFace-XS INT8 e MBF NCNN INT8, D34), a comparação mistura plataformas e mede também a diferença entre kernels.

| extrator | motor | k | fnir_media_celeba | fnir_media_lfw |
| --- | --- | --- | --- | --- |
| edgeface_xs | ort | 1 | 0.4078 | 0.4079 |
| edgeface_xs | ort | 5 | 0.1368 | 0.1325 |
| mbf | ncnn | 1 | 0.1738 | 0.165 |
| mbf | ncnn | 5 | 0.05456 | 0.05248 |
| mbf | ort | 1 | 0.1532 | 0.1433 |
| mbf | ort | 5 | 0.04975 | 0.04689 |

## H2 — INT8 × FP32 no extrator

Redução do p50 (E1, 4 threads, IC95% combinado de forma conservadora) e perda de TPIR a FPIR de 1% (E3, N = 10³, k = 1). Regra da §7.4. Fonte do E3: resultados/E3pi_20261129. Se for o E3 do notebook, EdgeFace-XS INT8 e MBF NCNN INT8 são provisórios (paridade reprovada, D34); o definitivo usa os embeddings do Pi (E3pi).

| extrator | motor | p50_fp32_ms | p50_int8_ms | reducao_pct | reducao_ic95 | tpir_fp32 | tpir_int8 | perda_pp | reducao_abaixo_30 | perda_ate_1pp | h2_sustentada |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mbf | ort | 16.71 | 24.06 | -44.03 | [-45.7; -43.3] | 0.8741 | 0.8468 | 2.727 | True | False | False |
| mbf | ncnn | 17.83 | 15.54 | 12.87 | [11.7; 13.7] | 0.8741 | 0.8262 | 4.785 | True | False | False |
| edgeface_xs | ort | 7.826 | 8.743 | -11.73 | [-12.9; -10.9] | 0.8497 | 0.5922 | 25.75 | True | False | False |

## Tab. E2det — detectores: taxa de detecção, concordância e tempo (D3, D36)

Taxa contra as anotações (erro de Jesorsky ≤ 0,25): CelebA alinhado e ChokePoint S2–S4 (1.000 cada), 640×640; concordância com a referência (IoU ≥ 0,9); p50 do E1 a 4 threads.

| detector | motor | precisao | celeba | chokepoint | rostos_casados_iou09 | erro_medio_pontos_px | p50_total_ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| facedetectoryn | ocv | fp32 | 0.975 | 0.71 |  |  | 37.37 |
| scrfd500m | ncnn | fp32 | 0.994 | 0.989 | 1 | 0 | 83.36 |
| scrfd500m | ncnn | int8 | 0.993 | 0.987 | 0.998 | 0.779 | 42.09 |
| scrfd500m | ort | fp32 | 0.994 | 0.989 |  |  | 52.29 |
| scrfd500m | ort | int8 | 0.993 | 0.942 | 0.995 | 0.459 | 35.67 |
| yunet | ncnn | fp32 | 0.975 | 0.71 | 1 | 0 | 56.46 |
| yunet | ncnn | int8 | 0.975 | 0.664 | 0.9888 | 0.482 | 47.65 |
| yunet | ort | fp32 | 0.975 | 0.71 | 1 | 0 | 40.37 |
| yunet | ort | int8 | 0.976 | 0.6 | 0.9767 | 0.708 | 26.32 |

## Tab. O1 — taxa de detecção no ChokePoint × entrada do detector (F8-T3)

Regra: a menor entrada com taxa a até 2 p.p. da cheia. SCRFD-500M no NCNN em formas estáticas (D36): tempo das formas reduzidas no E1o1ncnn (tab3_e1_o1ncnn.csv).

| detector | motor | precisao | entrada | taxa_deteccao | p50_total_ms |
| --- | --- | --- | --- | --- | --- |
| facedetectoryn | ocv | fp32 | 640x480 | 0.904 | 26.49 |
| scrfd500m | ort | fp32 | 640x480 | 0.99 | 38.27 |
| scrfd500m | ort | int8 | 640x480 | 0.942 | 25.76 |
| facedetectoryn | ocv | fp32 | 480x360 | 0.863 | 13.97 |
| scrfd500m | ort | fp32 | 480x360 | 0.988 | 22.2 |
| scrfd500m | ort | int8 | 480x360 | 0.668 | 14.54 |
| facedetectoryn | ocv | fp32 | 320x240 | 0.608 | 5.682 |
| scrfd500m | ort | fp32 | 320x240 | 0.967 | 9.068 |
| scrfd500m | ort | int8 | 320x240 | 0.263 | 5.946 |
| facedetectoryn | ocv | fp32 | 160x120 | 0.128 | 1.505 |
| scrfd500m | ort | fp32 | 160x120 | 0.652 | 3.123 |
| scrfd500m | ort | int8 | 160x120 | 0.005 | 1.973 |
| scrfd500m | ncnn | fp32 | 640x640 | 0.989 | 83.36 |
| scrfd500m | ncnn | int8 | 640x640 | 0.987 | 42.09 |
| scrfd500m | ncnn | fp32 | 480x384 | 0.988 | 32.59 |
| scrfd500m | ncnn | int8 | 480x384 | 0.983 | 17.38 |
| scrfd500m | ncnn | fp32 | 320x256 | 0.967 | 11.72 |
| scrfd500m | ncnn | int8 | 320x256 | 0.958 | 6.968 |
| scrfd500m | ncnn | fp32 | 160x128 | 0.652 | 3.047 |
| scrfd500m | ncnn | int8 | 160x128 | 0.61 | 2.322 |

## Tab. O1-LFW — taxa de detecção × resolução (LFW, complementar; D26/D32)

Regra do plano: menor resolução a até 2 p.p. da cheia.

| detector | resolucao_equivalente | taxa_deteccao | largura_mediana_rosto_px_entrada | escolhida_pela_regra |
| --- | --- | --- | --- | --- |
| facedetectoryn | 640x480 | 1 | 92.9 | False |
| facedetectoryn | 480x360 | 0.996 | 69.7 | False |
| facedetectoryn | 320x240 | 0.991 | 46.5 | True |
| facedetectoryn | 160x120 | 0.6315 | 23.2 | False |
| scrfd500m_ort_fp32 | 640x480 | 1 | 92.9 | False |
| scrfd500m_ort_fp32 | 480x360 | 1 | 69.7 | False |
| scrfd500m_ort_fp32 | 320x240 | 1 | 46.5 | False |
| scrfd500m_ort_fp32 | 160x120 | 0.9995 | 23.2 | True |
