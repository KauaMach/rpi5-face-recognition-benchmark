# Veredito das hipóteses (F10-T2) — preliminar (protocolo curto, D23)

Regras de decisão: `docs/PROTOCOLO.md` §7 (plano §7.4), fixadas antes das medições (D29). Numeração dos arquivos e do plano; no texto do TCC, H5 (filtro) = H4 e H7 (térmica) = H5 (D18). H0 saiu pela D22.

| Hipótese | Regra (§7.4) | Veredito | Evidência (CSV e figura) |
| --- | --- | --- | --- |
| H1: o motor pesa mais na latência que a precisão | η² parcial do motor > o da precisão em todos os modelos (E1) | **Não sustentada integralmente**: vale no MBF e no YuNet (1, 2 e 4 threads), não no SCRFD-500M | `analise/tabelas/h1_anova.csv`, `analise/tabelas/tab3_e1.csv`; `analise/figuras/fig1_e1_p50.pdf` |
| H2: o INT8 reduz a latência do extrator em < 30%, com perda ≤ 1 p.p. de TPIR (FPIR 1%, N = 10³) | as duas partes (E1 + E3) | **Não sustentada**: redução de −44,0% (MBF ORT), 12,9% (MBF NCNN) e −11,7% (EdgeFace-XS); perda de 2,73, 4,79 e 25,75 p.p. Com a calibração no LFW, a perda também passa de 1 p.p. | `analise/tabelas/h2.csv`, `resultados/E3pi_20261129/acuracia.csv`, `resultados/E3_20261129/acuracia_int8_lfw_D25.csv` |
| H3: etapas em núcleos separados dão mais vazão, com p95 ≤ 1,20 × o de O1+O2 | E5, O1+O2 → O1+O2+O3; Mann-Whitney com Holm, p < 0,05 | **Sustentada no EdgeFace-XS** (FPS 50,06 → 55,37; p95 × 1,054) e **não sustentada no MBF** (FPS 48,89 → 53,59, mas p95 × 2,076); p de Holm = 0,0079 | `resultados/analise_video_20261129/h3_E5_20261129.csv`, `tab_video_E5_20261129.csv` |
| H5: o filtro por gênero não compensa até 10⁴ identidades (N\* > 10⁴) | N\* = tₐ / ((1 − p)·c), tₐ medido (D6 = b) | **Depende do número de núcleos do classificador**: N\* = 19.738 (1 thread) e 11.996 (2), sustentada; 8.971 (4), não sustentada. Com o rótulo ideal, o filtro não muda a acurácia | `resultados/H5_resumo_20261129.json`, `resultados/H5_20261129.csv`, `resultados/H5acc_20261129.csv` |
| H7: sem refrigeração ativa há *throttling* e queda de vazão | duas condições no E6 | **Não testada**: a condição sem ventoinha foi retirada pelo autor (D39). O E6 mostrou estabilidade com o Active Cooler: 3 × 30 min, 76,0 °C no máximo, sem *throttling* novo e FPS final de −0,6% a −1,6% do inicial | `resultados/E6_20261129/e6_resumo.csv`, `e6_janelas.csv` |

## Recomendação (§7.4)

- **Configuração recomendada:** SCRFD-500M NCNN INT8 (480×384) + MBF ORT FP32, O1+O2+O3 (K = 15, O3 3:1).
- **Custo medido (E5):** 53,6 FPS; p50 18,1 ms e p95 82,8 ms por quadro; 8,69 J por pessoa (estimado pelo PMIC).
- **Acurácia (E3, N = 10³, k = 1):** FNIR a FPIR de 1% de 0,126.
- **Por que não o EdgeFace-XS:** gastou menos energia por pessoa (8,51 J), mas ficou 2,4 p.p. pior no FNIR, acima do limite de 1 p.p. (`resultados/recomendacao_20261129.json`).
- **Alternativa para latência de cauda:** O1+O2 sem O3, com 48,9 FPS e p95 de 39,9 ms.
