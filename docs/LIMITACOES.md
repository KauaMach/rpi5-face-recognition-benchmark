# Limitações (LIMITACOES.md)

Começa com RC10, RC11 e RC15, como pede o F0-T4 do plano, mais as limitações já decididas (D19, D20) e o que o plano manda registrar aqui (§6.7). É atualizado no F10-T3.

| ID | Limitação | Efeito | Como é tratada |
| --- | --- | --- | --- |
| RC10 | Um único exemplar do Raspberry Pi 5 | Limita a validade externa: outro exemplar pode ter outra frequência sustentada ou outro comportamento térmico | Declarar como ameaça à validade externa [R2 §12.3] |
| RC11 | Celebridades do CelebA podem estar no treino dos extratores | Acurácia possivelmente otimista no E3 | Declarar [R2 §10.4] |
| RC15 | O1 é feito por software (redimensionamento na CPU), diferente do fluxo *lores* do ISP | O redimensionamento gasta CPU e entra no custo | Medir na etapa `det_pre` e declarar [R2 §5.1] |
| RC7 (D19) | A energia é estimada pelo PMIC, que não mede a corrente total de entrada | Potência absoluta subestimada; a ordem entre configurações tende a se manter | Rotular "estimada pelo PMIC"; comparar configurações só entre si; janelas ≥ 60 s; medidor USB-C externo em trabalhos futuros [R2 §12.3] |
| D20 | A linha de base é reproduzida a partir do relatório do projeto e de fontes públicas, não do código do projeto, que é sigiloso | Parâmetros da linha de base podem divergir do sistema real | Medir o SCRFD-10G a 480×384 e a 640×640 (F6-T1 e E1) e declarar (FN6) |
| §6.7 | Ataque de apresentação (*spoofing*) fica fora do escopo | O sistema não é avaliado contra fotos ou máscaras | Declarar |
