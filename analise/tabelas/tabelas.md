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
