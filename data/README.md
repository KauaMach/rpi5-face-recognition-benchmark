# data/

Esta pasta guarda só **índices e somas de verificação** (texto). Nenhuma imagem, vídeo, modelo ou *embedding* entra no repositório: as bases ficam fora dele (por padrão em `~/tcc-dados`, configurável em `configs/caminhos.yaml`) e seguem os termos de uso de cada uma.

| Arquivo | O que é |
| --- | --- |
| `celeba.SHA256SUMS` | SHA-256 do zip do CelebA (versão alinhada) e das anotações |
| `lfw.SHA256SUMS` | SHA-256 do `pairs.txt` e de todas as imagens do LFW |
| `chokepoint.SHA256SUMS` | SHA-256 dos arquivos P1E_S1 a S4 e do *groundtruth* do ChokePoint |
| `recortes_lfw.csv`, `recortes_celeba.csv.gz` | Índice dos recortes de referência (caixa, pontos, escore, falhas de detecção); os PNG ficam fora do repositório |

## Onde baixar (páginas oficiais; aceite os termos de cada base)

| Base | Uso no estudo | Conferência |
| --- | --- | --- |
| CelebA (versão `img_align_celeba`, com `Anno/` e `Eval/`) | galeria 1:N, desconhecidos, atributo *Male*, calibração do INT8 | `python -m frpi.io.celeba --raiz <pasta> --checar --testar-zip` |
| LFW (imagens originais e `pairs.txt`) | acurácia de verificação 1:1 | `python -m frpi.io.lfw --raiz <pasta> --checar` |
| ChokePoint (P1E_S1 a S4 e *groundtruth*, `.tar.xz`) | vídeo: rastreamento, FPS e energia | `python -m frpi.io.chokepoint --raiz <pasta> --checar` |

Dado facial é dado pessoal sensível (LGPD). O estudo só usa bases públicas distribuídas para pesquisa e não coleta imagens de pessoas.
