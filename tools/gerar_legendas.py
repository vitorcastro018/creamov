"""Gera a composição de legendas do HyperFrames a partir do timeline.json da narração.

Uso:
    python -I tools/gerar_legendas.py <timeline.json> <saida.html> <duracao_total> [cor_fundo]

cor_fundo: cor do retângulo da legenda (padrão #111; use a cor de tinta da empresa).

Cada frase vira 1 ou mais grupos de legenda (até ~38 caracteres), com o tempo
distribuído pelo número de caracteres dentro da janela real da frase.
"""
import json
import math
import sys
from html import escape
from pathlib import Path

MAX_CHARS = 38


def dividir(texto):
    palavras = texto.split()
    n = max(1, math.ceil(len(texto) / MAX_CHARS))
    if n == 1:
        return [texto]
    alvo = len(texto) / n
    grupos, atual, tam = [], [], 0
    for i, p in enumerate(palavras):
        atual.append(p)
        tam += len(p) + 1
        restantes_grupos = n - len(grupos) - 1
        restam = len(palavras) - i - 1
        fim_natural = p[-1] in ",.:;!?"
        if restantes_grupos > 0 and restam >= restantes_grupos and (tam >= alvo or (fim_natural and tam >= alvo * 0.7)):
            grupos.append(" ".join(atual))
            atual, tam = [], 0
    if atual:
        grupos.append(" ".join(atual))
    return grupos


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    tl = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    total = float(sys.argv[3])
    fundo = sys.argv[4] if len(sys.argv) == 5 else "#111"
    grupos = []
    for cena in tl["scenes"]:
        for fr in cena["phrases"]:
            partes = dividir(fr["cap"])
            pesos = [len(p) for p in partes]
            soma = sum(pesos)
            t = fr["start"]
            dur = fr["end"] - fr["start"]
            for i, p in enumerate(partes):
                d = dur * pesos[i] / soma
                grupos.append({"texto": p, "ini": t, "fim": t + d})
                t += d
    # abre um pouco antes, fecha um pouco depois, sem sobrepor o próximo
    for i, g in enumerate(grupos):
        prox = grupos[i + 1]["ini"] if i + 1 < len(grupos) else total
        g["abre"] = max(0.12, g["ini"] - 0.06)
        g["fecha"] = min(g["fim"] + 0.1, prox - 0.02) if i + 1 < len(grupos) else min(g["fim"] + 0.3, total - 0.05)
        if g["fecha"] <= g["abre"] + 0.3:
            g["fecha"] = g["abre"] + 0.3

    html = []
    html.append("<template>\n  <style>")
    html.append("    #root{position:absolute;inset:0;font-family:'Inter',sans-serif}")
    html.append("    #root *{box-sizing:border-box;margin:0;padding:0}")
    html.append("    #root .cap-g{position:absolute;left:0;right:0;bottom:92px;text-align:center}")
    html.append("    #root .cap-g span{display:inline-block;background:" + fundo + ";color:#fff;font-weight:900;font-size:46px;line-height:1.15;padding:12px 28px;opacity:0}")
    html.append("  </style>")
    html.append(f'  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">')
    for i, g in enumerate(grupos):
        html.append(f'    <div id="cap-{i:02d}" class="cap-g clip" data-start="{g["abre"]:.2f}" data-duration="{g["fecha"] - g["abre"]:.2f}"><span>{escape(g["texto"])}</span></div>')
    html.append("  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });")
    for i, g in enumerate(grupos):
        a, f = g["abre"], g["fecha"]
        # anima só o texto interno; a visibilidade do grupo é do framework (data-start/duration)
        html.append(f'    tl.fromTo("#cap-{i:02d} span", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1, ease: "power2.out" }}, {a:.2f});')
        html.append(f'    tl.to("#cap-{i:02d} span", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, {f - 0.08:.2f});')
        html.append(f'    tl.set("#cap-{i:02d} span", {{ opacity: 0 }}, {f:.2f});')
    html.append('    window.__timelines["captions"] = tl;\n  </script>\n</template>\n')
    Path(sys.argv[2]).write_text("\n".join(html), encoding="utf-8")
    print(f"{len(grupos)} grupos de legenda -> {sys.argv[2]}")
    for g in grupos[:6]:
        print(f"  {g['abre']:.2f}-{g['fecha']:.2f}  {g['texto']}")


if __name__ == "__main__":
    main()
