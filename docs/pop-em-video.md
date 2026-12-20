# POP em vídeo — guia de produção (qualquer empresa)

Guia para transformar um **POP (procedimento operacional padrão)** em vídeo narrado, com legenda, motion e efeitos sonoros, usando HyperFrames. A **identidade visual vem da empresa** (`brand/<empresa>/identidade.md`, só na máquina, fora do git); este guia cobre estrutura, tempo, voz, som e fluxo, que valem para todas.

> **Como pedir:** "Faça um POP em vídeo do processo X, da empresa Y. O POP está em <caminho do .md>." A sessão lê este guia e `brand/Y/identidade.md`.

---

## 1. Preparar uma máquina nova (uma vez)

```powershell
git clone <repo> ; cd creamov
pip install -r requirements.txt          # edge-tts, kokoro-onnx, soundfile, numpy, Pillow, yt-dlp
# precisa também: ffmpeg/ffprobe no PATH, node 20+, python 3.11+
node ".claude\skills\hyperframes\scripts\plugin-cli.mjs" browser ensure   # Chrome headless do render
pip install openai-whisper               # só para conferir a pronúncia da voz (opcional)
```

- A CLI do HyperFrames roda **dentro da pasta do vídeo**, pelo launcher: `node "<raiz>\.claude\skills\hyperframes\scripts\plugin-cli.mjs" <comando>` (`check --json`, `snapshot --at 1,5`, `preview --background`, `render --output <arquivo> --quiet`). Não use `npx hyperframes` dentro do projeto.
- A voz Edge precisa de internet; sem ela o `gerar_voz.py` cai sozinho no Kokoro local (§6).
- Identidade, logos e projetos das empresas **não vêm no git**: copie `brand/<empresa>/` para a máquina nova por outro meio (pendrive, pasta da empresa, repositório privado à parte).

## 2. Regras de trabalho

1. **Preview primeiro, render só sob pedido.** Edite, rode `check`, deixe `preview --background` aberto e passe o link. O usuário revisa no navegador e exporta pelo painel. Só renderize se ele pedir.
2. **Só entra o que o POP afirma.** O que o POP lista como "A validar"/pendente fica fora do vídeo. Números de exemplo vão marcados **"exemplo ilustrativo"**.
3. **Nada de empresa específica em arquivo versionado.** Nome, sistemas internos, endereços de rede, roteiros e vídeos ficam em `brand/<empresa>/` e `projects/` (ignorados pelo git).
4. Português do Brasil. Antes de entregar: `check` limpo e, se renderizar, ffprobe + alguns frames.
5. Se já existir um vídeo anterior da mesma empresa em `projects/`, **copie-o como base** (`Copy-Item projects\<anterior> projects\<novo> -Recurse`; ajuste `meta.json`, `package.json`, `roteiro.json`, cenas, `SPEC.md`). Senão, crie do zero com a estrutura abaixo.

## 3. Estrutura do vídeo (16:9, 1920×1080, 30 fps)

| Bloco | Duração | O que é |
|---|---|---|
| **Abertura** | 3,6 s | "POP EM VÍDEO" + nome do processo + código do POP |
| **Cenas** (6 a 8) | = fala + folga | uma ideia por cena (§5) |
| **Cartão final** | 3,8 s | logo da empresa + "<código do POP> · nome do processo" |

- A **voz é o relógio**: ela começa em 3,6 s (depois da abertura). Cada cena tem `data-start`/`data-duration` calculados do `timeline.json`.
- Cena *i* (exceto a primeira) começa **0,25 s antes** da primeira frase dela e vai até 0,25 s antes da primeira frase da seguinte. A última vai até o fim da voz (+1 s de cauda). O cartão final começa quando a última cena acaba; duração total do `index.html` = 3,6 + duração da voz + 3,8.
- Escolha as cenas pelas etapas do processo (1 ideia = 1 cena) e feche com uma cena curta de mensagem final.
- `index.html`: root `id="main"` com `data-duration` total; um `<div data-composition-src="compositions/X.html" data-start data-duration data-track-index="1">` por cena; `captions` (track 2, `z-index:100`); `<audio id="voz">` (track 3); efeitos `<audio id="sfx-NN">` (tracks 4 e 5).

## 4. Linguagem visual (adapte às cores da empresa)

As cores, a fonte e a logo vêm de `brand/<empresa>/identidade.md` (modelo em `brand/_modelo/`). A linguagem de forma que funcionou:

- Fundo liso (claro), tinta escura da marca, **no máximo uma cor de ênfase e uma de "ok"**; vermelho/amarelo só se forem da marca.
- Cartões em cor de painel clara com **borda de ~4 px na cor de tinta** e **sombra dura** (`14px 14px 0 <cor neutra>`), sem desfoque.
- Títulos e números em fonte display geométrica (peso 800), corpo em Inter; rótulos pequenos em **caixa alta** com `letter-spacing .14em`.
- Carimbos: retângulo cheio com texto claro que "bate" (escala 2.2 → 1, rotação leve, `power4.in`, 0,22 s) e fica parado. Títulos pousam e ficam parados; entrada longa (`power4.out` ~0,4 s), saída curta (`power3.in` ~0,3 s).
- **Evite:** fundo escuro com coisas pequenas flutuando, brilho/neon/partículas, gradientes, logo no canto, numeração de passos, barra de legenda de largura total, três cartões iguais em fileira.
- Cada cena: `compositions/<nome>.html` como `<template>` com `#root`, prefixo único de ids (`#e-`, `#a-`...) e `window.__timelines["<nome>"]`.

**Abertura (`abertura.html`).** O título **"POP EM VÍDEO"** (display, ~200 px) **já está na tela no primeiro quadro**. Por cima entram: barrinha das 3 cores da marca → rótulo "Procedimento operacional padrão" → bloco de ênfase com o nome do processo (revelado da esquerda, sombra dura) → linha "<código> · Área · Setor". Sai com a transição de faixas aos ~3,16 s.

**Cartão final (`marca.html`).** A logo aparece **uma vez**: o símbolo sobe da base (clip-path, 0,8 s), a marca/wordmark abre da esquerda, depois a linha do código. Logos em `assets/` do vídeo (vêm de `brand/<empresa>/`).

**Transição entre cenas.** Três faixas de tela cheia, nas 3 cores da marca, que varrem a tela. Em cada cena, um bloco `*-wipe` com `data-layout-allow-overflow`:

```html
<div id="e-wipe" data-layout-allow-overflow>
  <div class="wp" style="background:COR_1"></div><div class="wp" style="background:COR_2"></div><div class="wp" style="background:COR_3"></div>
</div>
```
```js
// entrada: as faixas saem para a direita
tl.fromTo("#e-wipe .wp", { xPercent: 0 }, { xPercent: 100, duration: 0.38, ease: "power3.inOut", stagger: { each: 0.07, from: "end" } }, 0);
tl.set("#e-wipe .wp", { xPercent: -100 }, 0.6);           // reposiciona fora do quadro
// saída: as faixas cobrem a tela, 0,44 s antes do fim da cena
tl.to("#e-wipe .wp", { xPercent: 0, duration: 0.3, ease: "power3.in", stagger: 0.07 }, DURACAO_DA_CENA - 0.44);
```

**Legenda.** Retângulo na cor de tinta da marca, texto claro Inter 900 46 px, centralizado, a 92 px da base, **até 38 caracteres por grupo**. Gerada por `tools/gerar_legendas.py` (§7).

## 5. Padrões de cena

- **Contraste de números:** número gigante (até 400 px) em cartão com rótulo caixa-alta + "exemplo ilustrativo" em corpo pequeno.
- **Lista que aparece com a fala:** cada linha entra (`clipPath inset(0 100% 0 0)` → aberta) quando a voz diz o item; o visto desenha logo depois.
- **Algo excluído:** linha tracejada + risco que cresce (`scaleX`) + carimbo.
- **Estado bloqueado/parado:** planta do local com faixa zebrada + carimbo.
- **Grade de itens:** quadrados "ok" com visto; os divergentes viram cor de ênfase cheia.
- **Comparação:** cartões lado a lado com um sinal (≠, →) entre eles.
- **Encerramento:** carimbo "ok" e a frase final em letra grande, parada.
- **Sincronia:** a animação de cada elemento começa quando a **palavra correspondente** é dita (`timeline.json`: `start` da frase + deslocamento da palavra). Comente cada bloco com a frase falada.

## 6. Voz

- **Padrão: Microsoft Edge TTS, `pt-BR-FranciscaNeural`** (natural; precisa de internet e envia o texto à Microsoft). **Reserva automática: Kokoro `pf_dora`** (local, offline) se o Edge falhar ou for bloqueado; nunca mistura as vozes no mesmo vídeo. `--motor kokoro` força o modo offline (use para conteúdo sensível ou confidencial da empresa).
- `roteiro.json`: `{voice:"pf_dora", voice_edge, lang:"pt-br", speed, lead_in:0.4, gap_phrase:0.22, gap_scene:0.6, scenes:[{id, phrases:[{id, tts, cap}]}]}`. `cap` = legenda (grafia correta); `tts` = fala do Kokoro (pode ter grafia fonética); `tts_edge` opcional (senão usa `cap`).
- Escreva para o ouvido: frases curtas (≤ ~12 palavras), números por extenso no `tts`, siglas com grafia fonética no Kokoro (ex.: "API" → "á pê í"). Confira a pronúncia transcrevendo o `voice.wav` com o Whisper (`--model small --language pt`), principalmente siglas e termos em inglês.
- Trocar de motor muda a duração das frases: **recronometrar as cenas** (mesmo cálculo de §3 sobre o novo `timeline.json`).
- O `gerar_voz.py` já nivela o `voice.wav` em ~ -16 LUFS. O `data-duration` do `<audio id="voz">` deve ser a duração real do arquivo (ffprobe) ou um pouco menos.

## 7. Fluxo de produção

Da raiz do repositório, com `<proj>` = `projects/<novo-nome>`:

```powershell
# 1. roteiro (fala + legenda por frase) -> <proj>/roteiro.json
python -I tools/gerar_voz.py <proj>/roteiro.json <proj>/assets          # 2. voz + tempos reais
# 3. cenas em <proj>/compositions/*.html, cronometradas pelo <proj>/assets/timeline.json; hosts no index.html
python -I tools/gerar_legendas.py <proj>/assets/timeline.json <proj>/compositions/captions.html <duracao_da_voz> "<cor_tinta>"   # 4. legendas
# 5. dentro de <proj>:
node "<raiz>\.claude\skills\hyperframes\scripts\plugin-cli.mjs" check --json
node "<raiz>\.claude\skills\hyperframes\scripts\plugin-cli.mjs" preview --background
# 6. SOMENTE se o usuário pedir:
node "<raiz>\.claude\skills\hyperframes\scripts\plugin-cli.mjs" render --output "<raiz>\outputs\<nome>.mp4" --quiet
```

Depois do render: `ffprobe` (1920×1080, 30 fps, duração esperada) e alguns frames.

## 8. Efeitos sonoros

Biblioteca em `sfx/` (versionada; `sfx/README.md` lista cada arquivo, duração e "pico em"). Copie os usados para `<proj>/assets/sfx/` e use `<audio data-start data-duration data-track-index data-volume>`. Receita:

| Momento | Efeito | Volume | Alinhamento |
|---|---|---|---|
| Troca de cena (faixas varrendo) | whoosh (alterne 02, 03, 04, 05, longo) | 0,55 | pico do whoosh ≈ 0,1 s antes do fim da cena |
| Bloco do processo entrando na abertura | `whoosh-04` | 0,50 | começa em 0,5 s |
| Carimbo que bate | `clique-01` | 0,45 | pico do clique no fim da animação do carimbo (início + 0,22 s) |
| Logo aparecendo | `riser-01` (sobe) + `brilho-01` na linha final | 0,50 / 0,35 | o pico do riser cai na revelação da marca |

Dois efeitos sobrepostos precisam de `data-track-index` diferentes (whoosh/riser na 4, clique/brilho na 5). Não coloque efeito em cima de palavra importante. Sem música de fundo (não há fonte local).

## 9. Armadilhas já resolvidas (`check`)

- Nunca animar `visibility` em elemento `.clip` (use `opacity` num `span` interno).
- Elementos que saem por overflow ainda são medidos: depois que saírem, `tl.set(sel, {opacity:0}, t)`.
- Faixas de transição fora do quadro precisam de `data-layout-allow-overflow`.
- Use `fromTo` (não `from`); sem `Date.now()` nem `Math.random()`.
- `gsap_repeated_fromto_without_baseline` nas faixas: `tl.set` de linha de base e `tl.to` na saída.
- `content_overlap`: nota de texto não pode cair sobre outra linha; mova a nota ou o elemento.
- Aviso `timeline_track_too_dense` com ~40 legendas é esperado.
- Aviso de duração do áudio: `data-duration` maior que o arquivo.
- O `.gitignore` bloqueia `*.wav`/`*.mp4` e todo `projects/*` e `brand/*` (conteúdo de empresa); só `sfx/*.wav` e `brand/_modelo/` vão para o git.
