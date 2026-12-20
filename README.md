# creamov

Projeto de criação e edição de fotos e vídeos, usado via chat com o Claude Code.

## Estrutura

```
.claude/skills/     Skills instaladas (gerenciadas pelo CLI `skills`, não edite à mão)
skills-lock.json    Registro de versões: é o que permite reinstalar tudo em outra máquina
inputs/             Mídia bruta (vídeos, fotos, áudios)  — fora do git
outputs/            Renders finais                        — fora do git
projects/           Um subdiretório por vídeo/projeto (Hyperframes, Remotion, etc.) — fora do git (conteúdo de cliente)
sfx/                Biblioteca de efeitos sonoros (whoosh, clique, riser...) — VAI no git, para todo mundo usar
brand/              Identidade de cada empresa (brand/<empresa>/) — fora do git; só brand/_modelo/ é versionado
docs/               Guias reutilizáveis (ex.: docs/pop-em-video.md)
tools/              Scripts do projeto (voz, legendas, referências)
logs/               Logs de instalação                    — fora do git
```

## Ferramentas da máquina

| Ferramenta | Uso |
|---|---|
| ffmpeg / ffprobe 9.1 | cortes, conversão, legenda embutida, áudio |
| whisper (openai) | transcrição e legendas `.srt` |
| node 24 / npm | Hyperframes, Remotion |
| python 3.13 | moviepy, whisper |

## Referências em vídeo

`yt-dlp` (atualizado, com `yt-dlp[default]` para o YouTube) + `tools/referencia.py`. Baixa o vídeo, tira frames, monta folhas de contato, detecta cortes e (opcional) transcreve:

```powershell
python -I tools/referencia.py "<URL>" --transcrever
```

Tudo vai para `inputs/referencias/<nome>/`. Se o download falhar: `python -m pip install -U "yt-dlp[default]"`.

## Voz (TTS): Edge por padrão, Kokoro como reserva

Para vídeos narrados, `tools/gerar_voz.py` usa **Microsoft Edge TTS** (`pt-BR-FranciscaNeural`, mais natural) e, se o Edge falhar ou estiver bloqueado (sem internet, firewall da empresa), refaz **o vídeo inteiro** no **Kokoro** local (`pf_dora`), sem misturar as duas vozes.

```powershell
pip install edge-tts kokoro-onnx soundfile        # em cada máquina nova (ffmpeg também precisa estar no PATH)
python -I tools/gerar_voz.py roteiro.json <pasta>                 # auto: Edge, com reserva Kokoro
python -I tools/gerar_voz.py roteiro.json <pasta> --motor kokoro  # só offline (texto não sai da máquina)
```

- O Edge precisa de internet e envia o texto de cada frase à Microsoft; é um serviço não oficial e pode mudar. Para conteúdo sensível, use `--motor kokoro`.
- O Kokoro (modelo ~340 MB, baixa sozinho no primeiro uso) é grátis, offline e leve; roda sem GPU.
- `roteiro.json` aceita `voice_edge` (padrão Francisca) e `tts_edge` por frase, se o Edge precisar de grafia diferente da do Kokoro.
- O `timeline.json` registra qual motor foi usado (`engine`). Trocar de motor muda a duração das frases, então as cenas precisam ser recronometradas.

O comando solto do Kokoro continua valendo para locuções avulsas:

```powershell
npx hyperframes tts "Seu texto" --voice pf_dora --lang pt-br --output outputs/voz.wav   # feminina PT-BR
npx hyperframes tts roteiro.txt --voice pm_alex --lang pt-br --speed 1.0 -o outputs/voz.wav   # masculina, texto de arquivo
npx hyperframes tts --list                                                              # todas as vozes
```

Vozes PT-BR: `pf_dora` (F), `pm_alex` (M), `pm_santa` (M). Amostras de teste em `outputs/teste-voz/`.

## Efeitos sonoros (SFX)

A pasta `sfx/` está versionada: quem clonar o projeto já tem os efeitos (9 arquivos `.wav`, ~1,3 MB). `sfx/README.md` lista cada um (tipo, duração, instante do pico e uso sugerido). Para usar num vídeo, o Claude copia o arquivo para `projects/<video>/assets/sfx/` e o coloca no `index.html` com `<audio data-start data-volume>`. Para acrescentar efeitos novos, mande o link de um vídeo de SFX: ele é baixado com `tools/referencia.py` e os efeitos são separados e adicionados à biblioteca.

## Skills instaladas

| Origem | Skills | Para quê |
|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | hyperframes, hyperframes-cli, hyperframes-registry, media-use, remotion-to-hyperframes, reverse-any-video, style-sampling, slideshow, agent-wrapped, figma | Vídeo a partir de HTML/CSS: composição, legendas, TTS, transições, render |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | remotion-best-practices (router), remotion-create, -render, -studio, -captions, -markup, -multimedia, -elements, -interactivity, -maps, -saas, -docs, -upgrade, -license | Vídeo em React |
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) | animation-principles, motion-art-direction, chart-animation, animated-infographic, explainer-video, javascript-animation, lower-thirds, talking-head-b-roll, remotion-video, repo-launch-video | Direção de arte e técnicas de motion graphics |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | ffmpeg, moviepy, video-design | Edição com ffmpeg, composição em Python, design visual de vídeo |
| [bholmesdev/skills](https://github.com/bholmesdev/skills) | transcribe | Legenda `.srt` com Whisper |
| [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | brand-intake, motion-brief-writer, motion-prompt-writer, reference-to-motion, motion-effects, launch-video, apple-launch-film, vox-explainer, title-sequence-3d, animated-chart, milestone-reveal, newsletter-promo, loop-cover, model-showdown, reel-export | Templates prontos de motion (launch, explainer, loops para redes) e exportação vertical 9:16 |

Observação: o `brand-intake` (charlie947) cria `brand.md` e `MOTION.md` e acrescenta uma regra no `CLAUDE.md` quando rodado. É o passo inicial recomendado dos outros skills desse pacote.

Observação: o `transcribe` foi escrito para Mac. O passo final `open -R` (abrir no Finder) não existe no Windows; o resto funciona.

## Acrescentar, tirar e atualizar (dia a dia)

Rode na raiz do projeto:

```powershell
npx skills find <palavra>                          # buscar skills
npx skills add <dono>/<repo> --list                # ver o que um repo contém, sem instalar
npx skills add <dono>/<repo> --project --agent claude-code --skill <nome> -y   # instalar um skill
npx skills add <dono>/<repo> --project --agent claude-code --skill '*' -y      # instalar todos do repo
npx skills list --project                          # o que está instalado
npx skills remove <nome>                           # remover
npx skills update                                  # atualizar tudo
npx skills install                                 # restaurar tudo a partir do skills-lock.json
```

Skills são instruções que o Claude segue. Antes de instalar um repo novo, veja o conteúdo com `--list` e leia o `SKILL.md`.

## Candidatos para depois

- [affaan-m/ecc](https://github.com/affaan-m/ecc) skill `video-editing`: pipeline captura → ffmpeg → Remotion → polimento.
- [ThePlasmak/faster-whisper](https://github.com/ThePlasmak/faster-whisper): transcrição mais rápida, diarização, VTT.
- [zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) e [iart-ai/awesome-motion-skills](https://github.com/iart-ai/awesome-motion-skills): listas curadas para garimpar.
