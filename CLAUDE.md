# creamov

Projeto para criar e editar fotos e vídeos. Responda em português.

## Modo de trabalho (o usuário está sempre com pressa)

- O pedido vem em linguagem natural, sem nomear ferramenta. Escolha sozinho skill, ferramenta e fluxo pela tabela abaixo e **execute**; não peça para o usuário dizer qual usar.
- Só pergunte quando faltar algo que muda o resultado e não dá para inferir (qual arquivo, qual duração, qual texto). Uma pergunta curta, com sugestão de padrão. Para o resto, assuma o padrão, faça e diga o que assumiu no final.
- Antes de começar, leia o `SKILL.md` do skill escolhido. Para vídeo programático o skill `hyperframes` vem primeiro.
- **Vídeo gerado em código (HyperFrames): preview primeiro, render só sob pedido.** Ao criar ou ajustar, rode `check`, deixe o preview do HyperFrames aberto (`preview --background`, depois `preview --status`) e passe o link ao usuário. Ele revisa no navegador e pode exportar direto pelo painel; **não renderize por conta própria** e não gaste snapshots a cada ajuste (olhe frames só quando houver dúvida visual). Renderize para `outputs/` somente quando o usuário pedir ("renderiza", "exporta", "gera o arquivo"); aí confira com ffprobe + alguns frames antes de dizer que está pronto.
- Para o export do painel sair certo, a voz já tem que estar nivelada (o `gerar_voz.py` faz -16 LUFS no `voice.wav`) e o `data-duration` do `<audio>` deve bater com a duração real do arquivo.
- Demais entregas (ffmpeg, fotos etc.): entregue o arquivo pronto em `outputs/` e diga o caminho.
- Idioma padrão do conteúdo: português do Brasil.

## Roteamento: pedido → o que usar

| O usuário pede... | Use |
|---|---|
| Cortar, juntar, converter, comprimir, redimensionar, extrair áudio, GIF, velocidade, girar, marca d'água | `ffmpeg` direto (skill `ffmpeg`) |
| Legenda / transcrição de um vídeo ou áudio | `whisper <arquivo> --model small --language pt --output_format srt --word_timestamps True --fp16 False --output_dir <pasta>` (Whisper Python, instalado). O `npx hyperframes transcribe` **não funciona aqui**: exige whisper-cpp, que não está instalado. Nunca deixe o idioma em automático para conteúdo em português. Para música ao fundo, `--model medium` |
| Legenda queimada no vídeo | transcrever → `.srt` → ffmpeg; se for legenda animada/estilizada, `hyperframes` (captions) |
| Narração / voz / locução | Vídeo narrado por roteiro: `tools/gerar_voz.py` (Edge Francisca, reserva Kokoro). Locução avulsa: `npx hyperframes tts` com Kokoro (`--voice pf_dora --lang pt-br`, ou `pm_alex`). Veja a decisão de voz abaixo |
| Vídeo novo em código, título, intro/outro, animação, texto animado, transições | **HyperFrames** (`hyperframes`, `hyperframes-registry` antes de montar à mão qualquer visual nomeado, `hyperframes-cli`) |
| Música, efeito sonoro, imagem, logo, ícone, cutout, color grade | `media-use` |
| Vídeo para Reels/TikTok/Shorts, versão vertical | `reel-export` (+ ffprobe antes de entregar) |
| Vídeo de lançamento / promo de produto | `launch-video` (ou `repo-launch-video` se for de um repositório); `apple-launch-film` se pedir estilo Apple |
| Explainer / vídeo explicativo / roteiro + storyboard | `explainer-video`; estilo documentário Vox → `vox-explainer` |
| Gráfico animado, números, ranking, CSV virando vídeo | `chart-animation`; para loop de LinkedIn/newsletter `animated-chart` |
| Contador de marco (seguidores, receita) | `milestone-reveal` |
| Abertura cinematográfica 3D | `title-sequence-3d` |
| Lower third, tarja de nome, overlay com fundo transparente | `lower-thirds` |
| Talking head / vídeo de pessoa falando que precisa de b-roll | `talking-head-b-roll` |
| Capa/cover que se move, GIF em loop | `loop-cover` |
| Promo de newsletter | `newsletter-promo` |
| "Faz igual a esse vídeo" / copiar um estilo | `reverse-any-video` (um vídeo) ou `style-sampling` / `reference-to-motion` |
| Refazer/portar projeto Remotion, Lottie, etc. | `remotion-to-hyperframes` |
| "Fica rígido / robótico", ritmo, easing | `animation-principles` |
| Direção de arte, identidade, consistência visual | `motion-art-direction`, `video-design`; se não houver `brand.md`/`MOTION.md`, sugerir `brand-intake` uma vez |
| Slides / apresentação | `slideshow` |
| Design vindo do Figma | `figma` |
| Python puro (sem Node), composição simples | `moviepy` |

**Regra de desempate:** programático = HyperFrames por padrão. Use **Remotion** (`remotion-*`) só se o projeto em `projects/` já for Remotion, se o usuário pedir Remotion/React, ou se ele colar código Remotion. Não misture os dois no mesmo vídeo.

## Efeitos sonoros (SFX)

Biblioteca em `sfx/` (leia `sfx/README.md`: tipo, duração e "pico em" de cada arquivo). Use por conta própria, sem perguntar, onde ajudar: whoosh nas transições de cena, clique nos carimbos que batem, riser/brilho em revelação de logo. Copie para `<projeto>/assets/sfx/` e use `<audio data-volume=...>`; mantenha discreto (voz manda). Para efeitos novos, o usuário manda links de vídeos de SFX: baixe com `tools/referencia.py`, separe por energia do áudio e acrescente à biblioteca. Decisão do usuário: **para SFX, pode reaproveitar o áudio do vídeo de referência** (a regra de "não reutilizar material de terceiros" abaixo vale para imagens, música e vídeo).

## Referências (links de vídeo)

Quando o usuário mandar um link (YouTube, Instagram, TikTok, X, Vimeo...) como referência de estilo, ritmo ou elemento, **baixe e analise antes de criar**, sem perguntar:

1. `python -I tools/referencia.py "<URL>" --transcrever` (omita `--transcrever` se o áudio não importar). Saída em `inputs/referencias/<nome>/`.
2. Leia `info.txt` e `cortes.txt` (número de cortes e duração média do plano = ritmo).
3. Abra com Read as folhas `contact-01.jpg`, `contact-02.jpg`... (12 frames cada, em ordem; tempos em `frames.txt`). Para detalhe de um momento, abra o `frames/f_NNN.jpg` correspondente.
4. Se houver `audio.srt`, leia para entender o roteiro/timing.
5. Descreva ao usuário em poucas linhas o que entendeu (cores, tipografia, movimento, ritmo, transições) e siga criando. Use `reference-to-motion` / `style-sampling` / `reverse-any-video` conforme o caso (ver tabela).

Limites: o Claude vê frames, não o vídeo em movimento; o ritmo vem dos cortes e dos frames em sequência. Vídeos privados ou que exigem login (muito comum em Instagram/TikTok) podem falhar; nesse caso peça ao usuário o arquivo baixado em `inputs/`. Se o download quebrar, rode `python -m pip install -U "yt-dlp[default]"` e tente de novo. Material de referência é para estudo de estilo: não reutilize o vídeo, a música ou as imagens de terceiros no resultado final.

## Identidade da empresa (várias empresas)

Este repositório atende **várias empresas**; nada de uma empresa específica pode ir para o git. Identidade, logos, roteiros e vídeos de cada empresa ficam **só na máquina**, em `brand/<empresa>/` (identidade.md, logos) e `projects/<video>/`; ambas as pastas são ignoradas pelo git (ver `.gitignore`). Antes de criar um vídeo, descubra de qual empresa é e leia `brand/<empresa>/identidade.md`; se não existir, crie a partir de `brand/_modelo/identidade.md` (peça o logo ao usuário e meça as cores nele) ou sugira `brand-intake`. **Nunca escreva nome, endereço de rede, sistema interno ou conteúdo de uma empresa em arquivo versionado** (CLAUDE.md, README, tools/, docs/, sfx/, brand/_modelo/). Para um "POP em vídeo" (procedimento operacional padrão narrado), siga **`docs/pop-em-video.md`** (estrutura, voz, legenda, SFX, fluxo, armadilhas) usando a identidade da empresa.

## Artes e carrosséis (fontes padrão e layout)

- **Fontes**: a biblioteca padrão está em `fontes/` (leia `fontes/README.md`: 5 combinações título+texto A–E, todas OFL). Em qualquer arte, escolha sozinho a combinação que mais combina com o cliente/assunto (imobiliário/luxo → C, marca calorosa → B, jovem/moderna → A) e use. Só troque por uma fonte específica quando o usuário pedir, e então registre-a em `brand/<empresa>/identidade.md`.
- **Layout (decisão do usuário)**: sem cabeçalho (nada de contador de lâminas, rótulo no topo ou barrinhas decorativas: dá "cara de IA"); seta de deslizar só na capa; foco no conteúdo, com cara de feito por uma pessoa.
- Para a **copy** de carrossel/arte, use o bot Copywriter do Orca: `orca orchestration send --to bot:Copywriter --type handoff --subject ... --body-file ...` (a resposta chega no card).

## Fotos

Não há skill dedicado a foto (lacuna conhecida). Ferramentas: **Pillow** (Python) para recorte, redimensionar, filtros, composição, texto; **ffmpeg** para conversão e operações simples. Não há ImageMagick: o `convert` do Windows é um utilitário de disco, **nunca** o execute. Para remover fundo, upscale ou retoque com IA, avise que precisa instalar algo e proponha (rembg, Real-ESRGAN) antes de baixar.

## Como rodar o HyperFrames neste projeto (validado em um vídeo narrado de teste)

- A CLI roda pelo launcher do skill, dentro da pasta do projeto de vídeo: `node "C:\Projects\creamov\.claude\skills\hyperframes\scripts\plugin-cli.mjs" <comando>` (`check --json`, `snapshot --at 1,5,9`, `preview --background`, `render --output <caminho>`). Não use `npx hyperframes` dentro do projeto.
- Antes do primeiro render numa máquina nova: `browser ensure` (baixa o Chrome headless, já feito aqui).
- Fluxo que funcionou para vídeo narrado: `roteiro.json` (texto falado + legenda por frase) → `python -I tools/gerar_voz.py roteiro.json <projeto>/assets` (Edge com reserva Kokoro, gera `voice.wav` + `timeline.json` com o tempo real de cada frase) → cenas em `compositions/*.html` cronometradas por esse timeline → `python -I tools/gerar_legendas.py timeline.json compositions/captions.html <duração>` → `check` → `snapshot` e olhar → render.
- Grafia fonética só no texto falado (ex.: "API" → "á pê í", "tablets" → "tábletes"); a legenda mantém a grafia correta. Confira a pronúncia transcrevendo o `voice.wav` com o Whisper.
- Lições do `check`: não animar `visibility` em elemento `.clip`; elementos que saem por overflow ainda são medidos (esconda-os com `tl.set(..., {opacity:0})` depois); faixas de transição fora do quadro precisam de `data-layout-allow-overflow`.
- Por decisão do assistente (o usuário pode mudar): não enviar a "nota de uso" (`events`/`usage`) do HyperFrames, pois o skill a pede como opcional e envia dados de uso a terceiros.

## Decisão de voz

O usuário escolheu, depois de ouvir amostras: **Edge TTS (`pt-BR-FranciscaNeural`) por padrão, e Kokoro local (`pf_dora`) como reserva** se o Edge falhar ou for bloqueado. `tools/gerar_voz.py` já faz isso sozinho (`--motor auto`); `--motor kokoro` para texto que não deve sair da máquina. O projeto precisa ser leve e portátil (vai para outras máquinas, inclusive da empresa): nada de modelos pesados (XTTS, Chatterbox, F5 foram descartados; a máquina de teste tem GTX 1650 4 GB). Não rode o "sign-in check" da HeyGen nem pare para perguntar. Só ofereça HeyGen/ElevenLabs se o usuário pedir uma voz melhor ou clonada. Para clonar voz de alguém, só com consentimento da pessoa. Trocar de motor muda a duração das frases: recronometrar as cenas.

## Convenções

- Mídia bruta em `inputs/`, renders finais em `outputs/`, cada vídeo em `projects/<nome>/`.
- Nunca altere arquivos em `inputs/`; trabalhe em cópias.
- Skills ficam em `.claude/skills/` e são gerenciadas pelo CLI (`npx skills add|remove|update`). Não edite à mão: o `update` sobrescreve. Veja `README.md`.
- Ferramentas: ffmpeg/ffprobe, whisper (openai), yt-dlp, node, python (Pillow, edge-tts, kokoro-onnx, moviepy se instalado).
- Sistema é Windows: caminhos e sintaxe compatíveis. O skill `transcribe` é de Mac (`open -R`); prefira o fluxo `hyperframes transcribe` da tabela.
- Se o usuário pedir algo que nenhum skill/ferramenta cobre, diga em uma frase o que falta e proponha instalar (buscar com `npx skills find`), sem instalar sem avisar.
