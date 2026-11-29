# Vídeo (E4, E5a, E5) — preliminar (D23); energia estimada pelo PMIC (D19)

## E4_20261129: por configuração (mediana das execuções)

| config | otimizacoes | extrator | execucoes | fps | fps_ic95 | p50_quadro_ms | p50_quadro_ms_ic95 | p95_quadro_ms | p95_quadro_ms_ic95 | p_media_w | p_media_w_ic95 | j_quadro | j_quadro_ic95 | j_identificacao | j_identificacao_ic95 | j_pessoa | j_pessoa_ic95 | temp_max_c | temp_max_c_ic95 | rss_mb | rss_mb_ic95 | ext_inf_ms_extracao | ext_inf_ms_extracao_ic95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32 | nenhuma | edgeface_xs | 5 | 15.56 | [15.23; 15.61] | 67.71 | [67.59; 69.35] | 84.74 | [83.56; 85.72] | 5.907 | [5.819; 5.993] | 0.3785 | [0.3746; 0.3871] | 0.5403 | [0.5358; 0.5582] | 31.79 | [31.32; 32.27] | 75.45 | [74.9; 75.45] | 1258 | [1258; 1259] | 9.567 | [9.377; 9.9] |
| scrfd500m_ncnn_int8+mbf_ort_fp32 | nenhuma | mbf | 5 | 14.2 | [14.05; 14.29] | 76.37 | [76.16; 78.16] | 95.69 | [94.02; 98.09] | 5.943 | [5.819; 6.17] | 0.4184 | [0.4132; 0.4315] | 0.6027 | [0.5943; 0.6197] | 34.65 | [33.94; 35.99] | 74.9 | [74.9; 76.55] | 1266 | [1266; 1267] | 19.01 | [18.88; 19.09] |
| scrfd500m_ort_fp32+mbf_ort_fp32 | nenhuma | mbf | 5 | 12.19 | [12.08; 12.23] | 94.35 | [94.02; 95.97] | 115.2 | [113.7; 116.5] | 7.467 | [7.332; 7.601] | 0.6138 | [0.5992; 0.623] | 0.8745 | [0.8517; 0.8867] | 52.29 | [51.36; 53.2] | 78.75 | [78.75; 80.4] | 1255 | [1255; 1255] | 41.37 | [41.08; 41.58] |

## E4_20261129: tempo médio por quadro de cada etapa (ms; mediana das execuções)

| config | det_pre_ms_quadro | det_inf_ms_quadro | det_pos_ms_quadro | rastreio_ms_quadro | alinh_ms_quadro | fila_ms_quadro | ext_pre_ms_quadro | ext_inf_ms_quadro | ext_pos_ms_quadro | busca_ms_quadro | decisao_ms_quadro | soma_etapas_ms_quadro | quadro_medio_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32 | 8.266 | 47.58 | 0.229 | 0.074 | 0.279 | 0 | 0.134 | 6.702 | 0.066 | 0.328 | 0.003 | 63.77 | 64.05 |
| scrfd500m_ncnn_int8+mbf_ort_fp32 | 6.93 | 48.91 | 0.223 | 0.064 | 0.269 | 0 | 0.129 | 13.18 | 0.06 | 0.311 | 0.003 | 70.15 | 70.2 |
| scrfd500m_ort_fp32+mbf_ort_fp32 | 5.556 | 45.88 | 0.233 | 0.066 | 0.299 | 0 | 0.135 | 29.07 | 0.06 | 0.32 | 0.003 | 81.74 | 81.8 |

## E5a_20261129: por configuração (mediana das execuções)

| config | otimizacoes | extrator | execucoes | fps | fps_ic95 | p50_quadro_ms | p50_quadro_ms_ic95 | p95_quadro_ms | p95_quadro_ms_ic95 | p_media_w | p_media_w_ic95 | j_quadro | j_quadro_ic95 | j_identificacao | j_identificacao_ic95 | j_pessoa | j_pessoa_ic95 | temp_max_c | temp_max_c_ic95 | rss_mb | rss_mb_ic95 | ext_inf_ms_extracao | ext_inf_ms_extracao_ic95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_1x3 | O3 | edgeface_xs | 3 | 19.35 | [19.29; 19.42] | 67 | [66.24; 67.43] | 71.01 | [70.8; 71.53] | 5.474 | [5.459; 5.565] | 0.2827 | [0.2809; 0.2883] | 0.4554 | [0.4515; 0.4648] | 25.53 | [25.46; 27.82] | 74.9 | [74.35; 74.9] | 2306 | [2306; 2307] | 13.05 | [12.96; 13.05] |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_2x2 | O3 | edgeface_xs | 3 | 21.48 | [21.44; 21.9] | 67.93 | [66.69; 68.98] | 72.45 | [71.76; 72.66] | 5.742 | [5.621; 5.787] | 0.2676 | [0.2565; 0.2692] | 0.4169 | [0.4044; 0.419] | 25.12 | [23.14; 25.32] | 74.35 | [73.8; 76] | 2306 | [2305; 2306] | 17.88 | [17.88; 18.24] |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_3x1 | O3 | edgeface_xs | 3 | 21.67 | [21.45; 21.75] | 77.49 | [77.4; 78.72] | 82.57 | [82.39; 83.17] | 5.48 | [5.302; 5.619] | 0.2528 | [0.247; 0.2582] | 0.3953 | [0.3847; 0.4053] | 23.96 | [23.2; 24.57] | 73.8 | [73.25; 73.8] | 2306 | [2306; 2307] | 27.99 | [27.93; 28.04] |

## E5a_20261129: tempo médio por quadro de cada etapa (ms; mediana das execuções)

| config | det_pre_ms_quadro | det_inf_ms_quadro | det_pos_ms_quadro | rastreio_ms_quadro | alinh_ms_quadro | fila_ms_quadro | ext_pre_ms_quadro | ext_inf_ms_quadro | ext_pos_ms_quadro | busca_ms_quadro | decisao_ms_quadro | soma_etapas_ms_quadro | quadro_medio_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_1x3 | 9.717 | 41.21 | 0.211 | 0.064 | 0.217 | 0.615 | 0.231 | 8.102 | 0.087 | 0.63 | 0.007 | 60.47 | 61.35 |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_2x2 | 9.665 | 35.99 | 0.208 | 0.066 | 0.228 | 0.596 | 0.223 | 11.48 | 0.268 | 1.229 | 0.01 | 59.54 | 60.42 |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_o3_3x1 | 9.475 | 35.83 | 0.208 | 0.066 | 0.229 | 0.627 | 0.196 | 17.93 | 0.248 | 1.18 | 0.012 | 65.41 | 66.34 |

## E5_20261129: por configuração (mediana das execuções)

| config | otimizacoes | extrator | execucoes | fps | fps_ic95 | p50_quadro_ms | p50_quadro_ms_ic95 | p95_quadro_ms | p95_quadro_ms_ic95 | p_media_w | p_media_w_ic95 | j_quadro | j_quadro_ic95 | j_identificacao | j_identificacao_ic95 | j_pessoa | j_pessoa_ic95 | temp_max_c | temp_max_c_ic95 | rss_mb | rss_mb_ic95 | ext_inf_ms_extracao | ext_inf_ms_extracao_ic95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1 | O1 | edgeface_xs | 5 | 22.21 | [22; 22.29] | 52.3 | [51.9; 52.42] | 73.6 | [73.13; 74.2] | 5.922 | [5.784; 5.973] | 0.2666 | [0.26; 0.2684] | 0.4132 | [0.4016; 0.4148] | 23.03 | [22.49; 23.23] | 75.45 | [74.9; 76] | 1236 | [1236; 1236] | 9.997 | [9.901; 10.03] |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1O2 | O1+O2 | edgeface_xs | 5 | 50.06 | [49.5; 51.93] | 17.37 | [16.69; 17.6] | 38.85 | [37.3; 39.35] | 5.574 | [5.421; 5.604] | 0.1113 | [0.1044; 0.113] | 2.179 | [2.108; 2.217] | 9.484 | [9.034; 9.571] | 74.9 | [74.9; 75.45] | 1236 | [1236; 1236] | 9.873 | [9.377; 10.05] |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1O2O3 | O1+O2+O3 | edgeface_xs | 5 | 55.37 | [55.05; 55.87] | 17.97 | [17.84; 18.11] | 40.95 | [36.48; 44.28] | 5.471 | [5.31; 5.645] | 0.09921 | [0.09501; 0.1019] | 2.015 | [1.916; 2.058] | 8.51 | [8.259; 8.78] | 73.25 | [72.7; 73.8] | 2283 | [2282; 2283] | 26.51 | [26.14; 26.79] |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_nenhuma | nenhuma | edgeface_xs | 5 | 15.61 | [15.58; 15.67] | 67.7 | [67.55; 67.83] | 84.07 | [82.85; 84.72] | 5.947 | [5.789; 6.024] | 0.3805 | [0.3692; 0.3864] | 0.5421 | [0.5258; 0.5517] | 32.04 | [31.18; 32.43] | 75.45 | [74.35; 75.45] | 1258 | [1258; 1258] | 9.539 | [9.395; 9.835] |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1 | O1 | mbf | 5 | 19.53 | [19.43; 19.61] | 62.22 | [61.57; 62.67] | 85.12 | [84.85; 87.39] | 6.174 | [5.84; 6.365] | 0.3147 | [0.299; 0.3263] | 0.4976 | [0.474; 0.5177] | 27.02 | [25.57; 27.86] | 76 | [75.45; 76.55] | 1243 | [1243; 1243] | 19.07 | [18.91; 19.41] |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2 | O1+O2 | mbf | 5 | 48.89 | [48.71; 48.98] | 17.49 | [17.37; 17.53] | 39.86 | [39.73; 40.6] | 5.578 | [5.527; 5.741] | 0.1145 | [0.1132; 0.1174] | 2.257 | [2.223; 2.309] | 9.761 | [9.671; 10.05] | 75.45 | [75.45; 76] | 1243 | [1243; 1243] | 18.53 | [18.45; 18.99] |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3 | O1+O2+O3 | mbf | 5 | 53.59 | [53.45; 53.75] | 18.12 | [18.01; 18.17] | 82.77 | [80.51; 87.58] | 5.461 | [5.334; 5.512] | 0.1017 | [0.09975; 0.1025] | 2.066 | [2.026; 2.085] | 8.688 | [8.517; 8.909] | 73.8 | [73.8; 73.8] | 2291 | [2290; 2291] | 71.81 | [70.73; 72.37] |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma | nenhuma | mbf | 5 | 14.31 | [14.28; 14.36] | 76.2 | [76.19; 76.51] | 95.86 | [94.58; 96.58] | 6.107 | [5.898; 6.313] | 0.4257 | [0.4129; 0.4394] | 0.6105 | [0.5932; 0.6296] | 35.61 | [34.41; 36.83] | 76 | [75.45; 76] | 1266 | [1266; 1267] | 18.87 | [18.66; 18.94] |

## E5_20261129: tempo médio por quadro de cada etapa (ms; mediana das execuções)

| config | det_pre_ms_quadro | det_inf_ms_quadro | det_pos_ms_quadro | rastreio_ms_quadro | alinh_ms_quadro | fila_ms_quadro | ext_pre_ms_quadro | ext_inf_ms_quadro | ext_pos_ms_quadro | busca_ms_quadro | decisao_ms_quadro | soma_etapas_ms_quadro | quadro_medio_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1 | 3.4 | 33.84 | 0.206 | 0.061 | 0.26 | 0 | 0.124 | 6.465 | 0.06 | 0.3 | 0.003 | 44.76 | 44.8 |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1O2 | 3.402 | 15.54 | 0.21 | 0.062 | 0.019 | 0 | 0.01 | 0.498 | 0.005 | 0.019 | 0 | 19.73 | 19.76 |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_O1O2O3 | 4.071 | 13.53 | 0.204 | 0.066 | 0.019 | 0.601 | 0.012 | 1.309 | 0.01 | 0.045 | 0.001 | 19.27 | 20.02 |
| scrfd500m_ncnn_int8+edgeface_xs_ort_fp32_nenhuma | 8.176 | 47.41 | 0.229 | 0.074 | 0.278 | 0 | 0.134 | 6.682 | 0.065 | 0.327 | 0.003 | 63.53 | 63.82 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1 | 3.407 | 34.47 | 0.203 | 0.061 | 0.251 | 0 | 0.12 | 12.06 | 0.055 | 0.279 | 0.003 | 50.95 | 50.99 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2 | 3.404 | 15.55 | 0.211 | 0.062 | 0.019 | 0 | 0.01 | 0.945 | 0.004 | 0.019 | 0 | 20.22 | 20.25 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3 | 4.152 | 14.09 | 0.206 | 0.067 | 0.019 | 4.406 | 0.012 | 3.53 | 0.009 | 0.044 | 0 | 22.08 | 26.59 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma | 6.907 | 48.43 | 0.224 | 0.064 | 0.272 | 0 | 0.13 | 13.17 | 0.06 | 0.313 | 0.003 | 69.6 | 69.65 |

## H3 (E5_20261129)

| extrator | fps_O1O2 | fps_O1O2O3 | p_mw | p95_razao | p_holm | h3_sustentada |
| --- | --- | --- | --- | --- | --- | --- |
| edgeface_xs | 50.06 | 55.37 | 0.003968 | 1.054 | 0.007937 | True |
| mbf | 48.89 | 53.59 | 0.003968 | 2.076 | 0.007937 | False |
