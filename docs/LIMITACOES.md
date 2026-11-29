# Limitações (LIMITACOES.md)

Começa com RC10, RC11 e RC15, como pede o F0-T4 do plano, mais a limitação já decidida pela D19 e o que o plano manda registrar aqui (§6.7). É atualizado no F10-T3.

| ID | Limitação | Efeito | Como é tratada |
| --- | --- | --- | --- |
| RC10 | Um único exemplar do Raspberry Pi 5 | Limita a validade externa: outro exemplar pode ter outra frequência sustentada ou outro comportamento térmico | Declarar como ameaça à validade externa [R2 §12.3] |
| RC11 | Celebridades do CelebA podem estar no treino dos extratores | Acurácia possivelmente otimista no E3 | Declarar [R2 §10.4] |
| RC15 | O1 é feito por software (redimensionamento na CPU), diferente do fluxo *lores* do ISP | O redimensionamento gasta CPU e entra no custo | Medir na etapa `det_pre` e declarar [R2 §5.1] |
| RC7 (D19) | A energia é estimada pelo PMIC, que não mede a corrente total de entrada | Potência absoluta subestimada; a ordem entre configurações tende a se manter | Rotular "estimada pelo PMIC"; comparar configurações só entre si; janelas ≥ 60 s; medidor USB-C externo em trabalhos futuros [R2 §12.3] |
| §6.7 | Ataque de apresentação (*spoofing*) fica fora do escopo | O sistema não é avaliado contra fotos ou máscaras | Declarar |
| D27 | A acurácia no LFW fica cerca de 0,4 p.p. abaixo dos valores publicados (MBF 99,70%; EdgeFace-XS 99,73%) | Comparação com a literatura não é direta | Relatar o protocolo (recortes do YuNet, alinhamento ArcFace 112×112, sem *flip test*), as 106 falhas de detecção e as duas acurácias (com e sem os 115 pares afetados) |
| L-CelebA (D31) | Só a versão alinhada e recortada do CelebA (`img_align_celeba`, 178×218) foi baixada, sem as imagens *in the wild* | Enquadramento e pose mais fáceis que o uso real: a detecção de referência e a acurácia do E3 tendem a ser otimistas | Declarar; a referência do F3-T6 confere a detecção com `list_landmarks_align_celeba.txt`; o vídeo do ChokePoint mede o caso realista |
