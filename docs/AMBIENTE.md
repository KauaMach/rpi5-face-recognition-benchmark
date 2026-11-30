# Ambiente de medição

Resumo do ambiente em que as medições foram feitas. Os manifestos de cada execução (`results/*/manifest/`) trazem o detalhe por execução: versões de *software*, SHA-256 dos modelos, estado térmico e variáveis de paralelismo. As versões exatas dos pacotes estão em `requirements-pi.txt` e `requirements-dev.txt`.

## Raspberry Pi 5 (todas as medições de tempo, energia e temperatura)

| Item | Valor |
| --- | --- |
| Placa | Raspberry Pi 5 Model B Rev 1.0, 8 GB (revisão `d04170`); um único exemplar |
| Fonte | Fonte oficial Raspberry Pi, informada pelo autor como de 25 W; negocia 5 A (`max_current` = 5000 mA); EXT5V entre 5,14 e 5,15 V |
| Refrigeração | Active Cooler oficial (ventoinha PWM com tacômetro) |
| Rede | Ethernet a 1 Gb/s; Wi-Fi e Bluetooth desligados |
| Sistema | Raspberry Pi OS (Debian 13, *trixie*), modo console; *kernel* 6.18.60+rpt-rpi-2712; *bootloader* de 30/10/2026 |
| Governador de CPU | `performance` (fixo, também após reiniciar) |
| Python | 3.13 (gerenciado com `uv`); ONNX Runtime 1.32.0; NCNN 1.0.20261020 |
| Temperatura ambiente | 35 °C, informada pelo autor em 29/11/2026; sem controle de clima |

## Telemetria e energia

- **Energia estimada pelo PMIC** (`vcgencmd pmic_read_adc`, soma de V×A), integrada por trapézios. O PMIC **não mede a corrente total de entrada**; os valores servem para comparar configurações, não como consumo absoluto. Todo valor de energia no projeto é rotulado "estimado pelo PMIC".
- Potência ociosa estimada: 2,699 W; sob carga de estresse: 5,697 W. Estresse térmico de 10 min: temperatura máxima de 74,35 °C, sem *throttling*.
- Monitor de telemetria (`sysmon`) a 1 Hz (temperatura, frequência, bits de `get_throttled`, uso de CPU, ventoinha e potência estimada), com custo medido de cerca de 0,3% de um núcleo.
- Toda medição de desempenho espera a temperatura voltar ao limiar de partida do protocolo, lê o `get_throttled` antes e depois, e roda sem outra carga no Pi.

## Notebook (desenvolvimento, conversão, quantização, análise e *embeddings* do E3)

Linux x86-64 (Fedora), 16 *threads* de CPU e cerca de 15 GiB de RAM; Python 3.13. Os *embeddings* do E3 foram calculados nele e conferidos contra o Pi em 1.000 recortes por configuração; as duas configurações que não passaram na paridade foram recalculadas no Pi (ver `docs/LIMITACOES.md`).
