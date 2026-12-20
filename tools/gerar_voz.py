"""Gera a narração frase por frase e mede o tempo de cada uma.

Motor padrão: Microsoft Edge TTS (voz pt-BR-FranciscaNeural, precisa de internet).
Reserva automática: Kokoro (local, offline) se o Edge falhar ou estiver bloqueado.

Uso:
    python -I tools/gerar_voz.py <roteiro.json> <pasta_saida> [--motor auto|edge|kokoro]

    auto   (padrão) tenta o Edge; se qualquer frase falhar, refaz TUDO no Kokoro
           (nunca mistura as duas vozes no mesmo vídeo).
    edge   só Edge, falha se não conseguir.
    kokoro só Kokoro (offline; use para conteúdo que não deve sair da máquina).

roteiro.json: {voice, voice_edge, lang, speed, rate_edge, lead_in, gap_phrase, gap_scene,
               scenes:[{id, phrases:[{id, tts, tts_edge?, cap}]}]}
  voice       = voz do Kokoro (ex.: pf_dora)
  voice_edge  = voz do Edge (padrão pt-BR-FranciscaNeural)
  tts         = texto falado no Kokoro (pode ter grafia fonética)
  tts_edge    = texto falado no Edge, se precisar ser diferente (senão usa cap)
  cap         = texto da legenda (grafia correta)

Saída em <pasta_saida>/:
    voice.wav       narração completa (mono, 24 kHz), já nivelada em -16 LUFS
    timeline.json   início/fim de cada cena e frase, em segundos (+ "engine")

Dependências: ffmpeg no PATH; `pip install edge-tts` (Edge); kokoro-onnx (reserva).
"""
import asyncio
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

CACHE = Path.home() / ".cache" / "hyperframes" / "tts"
SR = 24000
VOZ_EDGE_PADRAO = "pt-BR-FranciscaNeural"


def aparar(audio, limiar=0.004, folga=0.03):
    """Tira silêncio das pontas (o mp3 do Edge traz um pouco), deixando 30 ms de folga."""
    idx = np.where(np.abs(audio) > limiar)[0]
    if len(idx) == 0:
        return audio
    ini = max(0, idx[0] - int(folga * SR))
    fim = min(len(audio), idx[-1] + int(folga * SR))
    return audio[ini:fim]


def frases_do_roteiro(roteiro):
    return [fr for c in roteiro["scenes"] for fr in c["phrases"]]


# ---------- motores: cada um devolve {id_da_frase: np.ndarray float32 @ 24 kHz} ----------

def motor_edge(roteiro):
    try:
        import edge_tts
    except ImportError as e:
        raise RuntimeError("edge-tts não instalado (pip install edge-tts)") from e

    voz = roteiro.get("voice_edge", VOZ_EDGE_PADRAO)
    taxa = roteiro.get("rate_edge", "+0%")

    async def uma(texto, destino):
        ultimo = None
        for tentativa in range(3):
            try:
                await asyncio.wait_for(edge_tts.Communicate(texto, voz, rate=taxa).save(str(destino)), timeout=45)
                if destino.exists() and destino.stat().st_size > 1000:
                    return
                ultimo = RuntimeError("áudio vazio")
            except Exception as e:  # rede, bloqueio, timeout, serviço fora
                ultimo = e
            await asyncio.sleep(1.5 * (tentativa + 1))
        raise RuntimeError(f"Edge TTS falhou: {ultimo!r}")

    saida = {}
    with tempfile.TemporaryDirectory() as tmp:
        for fr in frases_do_roteiro(roteiro):
            mp3 = Path(tmp) / f"{fr['id']}.mp3"
            wav = Path(tmp) / f"{fr['id']}.wav"
            asyncio.run(uma(fr.get("tts_edge", fr["cap"]), mp3))
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(wav)],
                check=True,
            )
            dados, taxa_lida = sf.read(str(wav), dtype="float32")
            assert taxa_lida == SR
            saida[fr["id"]] = aparar(dados)
    return saida, f"edge:{voz}"


def motor_kokoro(roteiro):
    from kokoro_onnx import Kokoro

    kokoro = Kokoro(str(CACHE / "models" / "kokoro-v1.0.onnx"), str(CACHE / "voices" / "voices-v1.0.bin"))
    saida = {}
    for fr in frases_do_roteiro(roteiro):
        amostras, taxa = kokoro.create(fr["tts"], voice=roteiro["voice"], speed=roteiro.get("speed", 1.0), lang=roteiro["lang"])
        assert taxa == SR, f"taxa inesperada {taxa}"
        saida[fr["id"]] = amostras.astype(np.float32)
    return saida, f"kokoro:{roteiro['voice']}"


def gerar_audios(roteiro, motor):
    if motor == "kokoro":
        return motor_kokoro(roteiro)
    if motor == "edge":
        return motor_edge(roteiro)
    try:
        return motor_edge(roteiro)
    except Exception as e:
        print(f"[aviso] Edge TTS indisponível ({e}). Usando Kokoro (local) no vídeo inteiro.")
        return motor_kokoro(roteiro)


def main():
    args = sys.argv[1:]
    motor = "auto"
    if "--motor" in args:
        i = args.index("--motor")
        motor = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2 or motor not in ("auto", "edge", "kokoro"):
        sys.exit(__doc__)
    roteiro = json.loads(Path(args[0]).read_text(encoding="utf-8-sig"))
    saida = Path(args[1])
    saida.mkdir(parents=True, exist_ok=True)

    audios, engine = gerar_audios(roteiro, motor)

    pos = 0  # em amostras
    pedacos = []

    def silencio(seg):
        nonlocal pos
        n = int(round(seg * SR))
        pedacos.append(np.zeros(n, dtype=np.float32))
        pos += n

    silencio(roteiro.get("lead_in", 0.4))
    linha = {"voice": engine, "engine": engine, "scenes": []}
    for si, cena in enumerate(roteiro["scenes"]):
        if si > 0:
            silencio(roteiro.get("gap_scene", 0.6))
        c = {"id": cena["id"], "start": pos / SR, "phrases": []}
        for pi, fr in enumerate(cena["phrases"]):
            if pi > 0:
                silencio(roteiro.get("gap_phrase", 0.22))
            amostras = audios[fr["id"]]
            ini = pos
            pedacos.append(amostras)
            pos += len(amostras)
            c["phrases"].append({"id": fr["id"], "cap": fr["cap"], "start": round(ini / SR, 3), "end": round(pos / SR, 3)})
            print(f"{fr['id']}: {(pos - ini) / SR:5.2f}s  {fr['cap'][:60]}")
        c["end"] = round(pos / SR, 3)
        c["start"] = round(c["start"], 3)
        linha["scenes"].append(c)
    silencio(1.0)  # cauda
    linha["total"] = round(pos / SR, 3)

    audio = np.concatenate(pedacos)
    pico = float(np.max(np.abs(audio)))
    if pico > 0:
        audio = audio * (0.89 / pico)  # pico em ~ -1 dBFS
    bruto = saida / "voice_bruto.wav"
    sf.write(str(bruto), audio, SR, subtype="PCM_16")
    # Nivela a voz em -16 LUFS já no arquivo, para qualquer export (Studio ou render) sair no volume certo.
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
         "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(saida / "voice.wav")],
        check=True,
    )
    bruto.unlink()
    (saida / "timeline.json").write_text(json.dumps(linha, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"MOTOR: {engine}")
    print(f"TOTAL: {linha['total']:.2f}s -> {saida}")


if __name__ == "__main__":
    main()
