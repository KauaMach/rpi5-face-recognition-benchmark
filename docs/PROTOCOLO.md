# Protocolo de medição (PROTOCOLO.md) — CONGELADO (F6-T2, 29/11/2026; protocolo curto, D23)

**Estado:** congelado no F6-T2 em 29/11/2026, com os valores do piloto curto (`analysis/piloto.md`; D23, D29). Antes era o rascunho do F0-T4 (28/11/2026). Os valores foram definidos no F6-T1 e congelados no F6-T2, com o commit `F6-T2: protocolo congelado` e a aprovação do autor no `DECISOES.md`. Depois do congelamento, qualquer mudança exige registro no `DECISOES.md` e aprovação do autor; resultados de antes e de depois da mudança não se misturam (plano, §0, regra 10).

## 1. Condições fixas (RNF5; plano, §3.1 e F1-T2)

- Raspberry Pi 5 de 8 GB, com o mesmo cartão em todo o estudo (D16).
- Sistema em modo console (`multi-user.target`).
- Fonte de 27 W; Active Cooler na condição padrão (a condição sem refrigeração ativa do E6 segue a D8).
- Ethernet, com Wi-Fi e Bluetooth desligados.
- Governador `performance` em todas as políticas da CPU.
- **Nada mais roda no Pi durante uma medição:** sem SSH em laço, `htop`, cópias ou `pip`. O término é conferido no máximo a cada 10 min, pelo arquivo `FIM` (plano, §0, regra 7).
- Medição só com a árvore Git limpa; o manifesto registra o commit (`GIT_COMMIT`).
- Temperatura ambiente anotada no início de cada sessão (obrigatória no E6).

## 2. Parâmetros fixados no piloto (F6-T1)

| Parâmetro | Como fixar (plano, F6-T1) | Valor |
| --- | --- | --- |
| W (aquecimento) | 5 execuções × 1.000 iterações; W = primeira iteração em que a mediana móvel (janela de 20) fica a ±2% da mediana final, mais 50% de folga | **29 iterações** (W da execução = 19 em todas; ⌈1,5 × 19⌉) |
| M (iterações medidas por execução) | menor M que dá IC95% da mediana da execução dentro de ±1% | **200 iterações** (mínimo pela regra: 20; D29) |
| Repetições | 30; se o IC95% da mediana entre execuções passar de ±5%, 50 | **10** (D23, protocolo curto; P1 reprovado até as 30 repetições) |
| T₀ | temperatura ociosa estável + 5 °C, medida | **63 °C** (ociosa média 57,9 °C no F1-T6 + 5 °C) |
| Espera entre execuções | até a temperatura voltar a T₀ | **até T₀, no máximo 300 s; acima disso a execução roda e fica inválida** |
| Custo do sysmon (P4) | mediana com e sem sysmon; diferença < 1% | **+0,78%** (MBF ORT FP32, 4 threads): ok |
| `allow_spinning` do ONNX Runtime | 0 ou 1: menor p50 com acurácia LFW igual | **1** (p50 16,75 ms contra 17,27 ms com 0) |
| Ativação INT8 do ONNX Runtime | `QUInt8` ou `QInt8`: menor p50 com acurácia LFW igual | **QUInt8** (saídas idênticas às do QInt8 no Pi, I5; D29) |
| Energia estimada (PMIC) | potência ociosa; janela ≥ 60 s; intervalo real de amostragem (I10) | **ociosa 2,699 W (estimada pelo PMIC, F1-T6); janela ≥ 60 s; 1,01 amostra/s** |
| Duração de E1–E6 | estimada com os valores acima, para revisar o cronograma | **E1: 57 configurações × 10 = 570 execuções; cerca de 5 h** |

## 3. Execução

- Cada execução roda em processo novo: carrega o modelo, descarta W iterações e mede M iterações sobre `bench_inputs.json`, em ciclo.
- A ordem das execuções é sorteada com semente registrada.
- Antes de cada execução, espera até T₀; o `get_throttled` é lido antes e depois.
- O *runner* retoma de onde parou (não repete `run_id` concluído) e grava `FIM` ao terminar.
- O manifesto registra as variáveis de ambiente e as opções dos motores:
  - `OMP_NUM_THREADS` e `OPENBLAS_NUM_THREADS` (= 1 na busca, F5-T2);
  - ONNX Runtime: `intra_op_num_threads` = n, `inter_op_num_threads` = 1, execução sequencial, otimização de grafo `ORT_ENABLE_ALL`, `allow_spinning` = 1;
  - NCNN: `num_threads` = n, Vulkan desligado, FP16 desligado em todas as condições (armazenamento, aritmética e *packed*), `use_int8_inference` conforme a precisão.

## 4. Descarte

Toda execução descartada fica registrada, com o motivo, em `execucoes.csv`:

- bit atual de *throttling* (bits 0–3) ou bit novo de "ocorreu" (bits 16–19) durante a execução;
- temperatura inicial acima de T₀;
- exceção ou interrupção (refeita no máximo 1 vez, S3);
- atividade de *swap* (C1).

Nenhuma execução sai da análise sem registro. Medianas de execução a mais de 3 MAD da mediana do grupo são sinalizadas e investigadas (plano, §7.6).

## 5. Energia estimada pelo PMIC (D19)

- `pmic_w` = soma de tensão × corrente dos trilhos do `vcgencmd pmic_read_adc`, lida pelo sysmon a cerca de 1 Hz.
- E = Σ P·Δt, por trapézios, com Δt medido; janela ≥ 60 s, com corte de 5 s em cada borda. Energia incremental = E − P ociosa · T.
- Sempre rotulada "estimada pelo PMIC". Serve para comparar configurações entre si, não como consumo absoluto (RC7).
- Potência ociosa medida no início de cada sessão; variação ≤ 5% entre sessões (C4).

## 6. Estatística (plano, §7.3)

- Unidade de análise: a mediana de cada execução.
- IC95% por *bootstrap* percentil, com 10.000 reamostragens e semente registrada.
- Comparações: Mann–Whitney com correção de Holm por família; tamanho de efeito pelo delta de Cliff e pela razão das medianas.
- H1: ANOVA sobre log(mediana da execução), com motor, precisão e interação.
- Acurácia: diferença INT8 − FP32 por *bootstrap* pareado de identidades.

## 7. Regras de decisão (propostas; D10; congelar no F6-T2)

| Hipótese | Sustentada se |
| --- | --- |
| H1 | O η² parcial do motor é maior que o da precisão em todos os modelos (E1). Se não for em todos, relatar por modelo |
| H2 | A redução de latência do extrator fica abaixo de 30% (IC relatado; ganho nulo ou negativo também conta) e a perda de TPIR a FPIR de 1% (N = 10³) fica ≤ 1 p.p. (E1 + E3) |
| H3 | De O1+O2 para O1+O2+O3, o FPS aumenta (Holm, p < 0,05) e o p95 por quadro fica ≤ 1,20 × o de O1+O2 (E5) |
| H5 | N\* > 10⁴, com c medido e tₐ medido (D6 = b). Complemento, sem veredito: em 10⁶, relatar se o filtro compensa com busca exaustiva e com HNSW |
| H7 | Sem refrigeração ativa (D8): bit de *throttling* em todas as repetições e FPS dos 5 min finais menor que o dos 2 min iniciais (IC95% sem sobreposição). Com cooler: sem *throttling* e FPS estável (±5%) |
| Recomendação | Entre as configurações do E5 com O1+O2+O3, a de menor J/pessoa estimado cujo FNIR a FPIR de 1% (E3, N = 10³) fique a até 1 p.p. do melhor; empate decidido pelo maior FPS |

Resultado contrário também é resultado ("não sustentada"); sem dado suficiente, "inconclusiva", com o motivo.
