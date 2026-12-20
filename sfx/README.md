# Biblioteca de efeitos sonoros (SFX)

Efeitos de transição extraídos do vídeo "Efeitos Sonoros pra Edição de Vídeo Parte 05 - Transição" (Daniel Burlini, https://www.youtube.com/watch?v=TDTJz_YRkBQ). O autor oferece os efeitos para editores sonorizarem transições ("Use esses efeitos sonoros pra sonorizar suas Transições"). **A licença formal não está declarada**: para uso comercial/público, confirme com o autor ou troque por efeitos de licença livre.

Cortados do áudio do vídeo (AAC do YouTube, então qualidade de áudio comprimido), com fade de 4 ms na entrada e 40 ms na saída, pico normalizado em -3 dBFS, 48 kHz estéreo. O tipo foi classificado pela forma do som (ataque, brilho, duração), não de ouvido.

| Arquivo | Dur. | Pico em | Tipo | Uso sugerido |
|---|---|---|---|---|
| `whoosh-grave-01.wav` | 0,43 s | 0,15 s | whoosh médio-grave | transição pesada, elemento grande entrando |
| `whoosh-02.wav` | 0,48 s | 0,17 s | whoosh curto | troca de cena rápida |
| `whoosh-03.wav` | 0,49 s | 0,09 s | whoosh, ataque rápido | troca de cena, elemento que cruza a tela |
| `whoosh-04.wav` | 0,77 s | 0,35 s | whoosh médio | revelação de bloco/título |
| `whoosh-05.wav` | 0,80 s | 0,27 s | whoosh médio | troca de cena |
| `whoosh-longo-01.wav` | 0,82 s | 0,25 s | whoosh longo, estéreo largo | troca de cena importante |
| `clique-01.wav` | 0,22 s | 0,05 s | clique/pop seco | carimbo que bate, item que encaixa |
| `brilho-01.wav` | 0,79 s | 0,20 s | brilho agudo (shimmer) | revelação de logo/linha final |
| `riser-01.wav` | 1,75 s | 1,53 s | subida que termina em pico | build-up antes da logo ou de um número |

"Pico em" = instante mais forte dentro do arquivo: alinhe esse instante com o momento visual (ex.: o carimbo bater).

## Como usar no HyperFrames

Copie o arquivo para `<projeto>/assets/sfx/` e coloque no `index.html`:

```html
<audio id="sfx-01" src="assets/sfx/whoosh-03.wav" data-start="3.41" data-duration="0.49" data-track-index="4" data-volume="0.55"></audio>
```

`data-start` = momento do pico visual menos o "Pico em". Volumes de partida: whoosh 0.5-0.55, clique 0.45, brilho 0.35, riser 0.5 (a voz fica em -16 LUFS). Dois efeitos que se sobrepõem no tempo precisam de `data-track-index` diferentes. Não use efeito em cima de uma palavra importante da voz.
