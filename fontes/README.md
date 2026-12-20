# fontes/

Biblioteca de fontes padrão para **qualquer arte** (carrossel, post, capa, thumbnail). Todas do Google Fonts, licença OFL (uso comercial livre; o `OFL.txt` de cada uma está na pasta). Amostra visual: `especimen-combinacoes.png`.

## Regra
Ao fazer uma arte, **escolha uma das combinações abaixo** conforme o tom do cliente/assunto, sem perguntar. Só use fonte diferente quando o usuário pedir uma fonte específica para uma marca; aí ela vai em `brand/<empresa>/identidade.md` (e o arquivo da fonte em `brand/<empresa>/fontes/`).

Regras de layout que valem sempre: sem cabeçalho (contador, rótulo, barras), seta de deslizar só na capa, foco no conteúdo. A palavra de ênfase do título vai em itálico da fonte do título.

## Combinações (título + texto)
| | Título | Texto | Quando usar |
|---|---|---|---|
| **A** | Instrument Serif | Inter | Moda, lifestyle, marca pessoal moderna; é a mais atual no Instagram |
| **B** | Fraunces | DM Sans | Marca humana, calorosa, acolhedora (saúde, bem-estar, serviço próximo) |
| **C** | Playfair Display | Source Sans 3 | Luxo clássico, imobiliário, consultoria, autoridade. Muito legível; a mais segura |
| **D** | Cormorant Garamond | Jost | Joalheria, estética, casamento, delicado e elegante (usar título grande) |
| **E** | Bodoni Moda | Manrope | Moda e editorial de alto contraste, ousado |

Sem pedido específico, o padrão é **C** para imobiliário/luxo/autoridade, **B** para marcas próximas e calorosas, **A** para marcas jovens e modernas.

## Arquivos
Fontes variáveis (um arquivo cobre todos os pesos). No Pillow, `ImageFont.truetype(...)` + `set_variation_by_axes([peso])`; Inter/DM Sans/Fraunces/Bodoni têm também eixo `opsz` (veja `get_variation_axes()`). Bodoni e Fraunces: use `opsz` baixo em tamanho pequeno, senão o traço fino some.

| Família | Pasta | Itálico |
|---|---|---|
| Instrument Serif | `instrumentserif/` | arquivos Regular e Italic separados |
| Inter | `inter/` | `Inter-Italic[...]` |
| Fraunces | `fraunces/` | `Fraunces-Italic[...]` |
| DM Sans | `dmsans/` | `DMSans-Italic[...]` |
| Playfair Display | `playfairdisplay/` | `PlayfairDisplay-Italic[wght]` |
| Source Sans 3 | `sourcesans3/` | `SourceSans3-Italic[wght]` |
| Cormorant Garamond | `cormorantgaramond/` | `CormorantGaramond-Italic[wght]` |
| Jost | `jost/` | `Jost-Italic[wght]` |
| Bodoni Moda | `bodonimoda/` | `BodoniModa-Italic[...]` |
| Manrope | `manrope/` | (sem itálico) |

Obs.: o Pillow daqui não tem raqm, então não aplica o kerning (GPOS) das fontes. Confira pares como "Va", "To" nos títulos grandes e ajuste à mão se houver vão.
