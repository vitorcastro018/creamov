"""Baixa um vídeo de referência e prepara material para o Claude "ver".

Uso:
    python -I tools/referencia.py <URL> [--nome slug] [--transcrever] [--max-altura 1080]

Saída em inputs/referencias/<nome>/:
    video.mp4            vídeo baixado
    info.txt             título, autor, duração, resolução, fps, descrição
    frames/f_NNN.jpg     frames espaçados (640 px de largura)
    frames.txt           índice do frame -> tempo em segundos
    contact-NN.jpg       folhas de contato (12 frames cada, em ordem)
    cortes.txt           tempos dos cortes de cena e duração média dos planos
    audio.srt            (com --transcrever) transcrição do áudio
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = RAIZ / "inputs" / "referencias"


def rodar(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def slug(texto):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", texto).strip("-").lower()
    return s[:50] or "referencia"


def baixar(url, pasta, max_altura):
    pasta.mkdir(parents=True, exist_ok=True)
    cmd = [
        "yt-dlp", "--no-playlist", "--js-runtimes", "node",
        "-f", f"bv*[height<={max_altura}]+ba/b[height<={max_altura}]/b",
        "--merge-output-format", "mp4",
        "--write-info-json", "--no-progress",
        "-o", str(pasta / "video.%(ext)s"),
        url,
    ]
    r = rodar(cmd)
    if r.returncode != 0:
        sys.exit("Falha no download:\n" + (r.stderr or r.stdout)[-1500:])
    video = pasta / "video.mp4"
    if not video.exists():
        achados = [p for p in pasta.glob("video.*") if p.suffix not in (".json", ".part")]
        if not achados:
            sys.exit("Download terminou mas nenhum arquivo de vídeo foi encontrado.")
        video = achados[0]
    return video


def sonda(video):
    r = rodar(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    num, _, den = v.get("r_frame_rate", "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    return {
        "duracao": float(d["format"].get("duration", 0)),
        "largura": v.get("width"), "altura": v.get("height"), "fps": round(fps, 2),
        "tem_audio": any(s["codec_type"] == "audio" for s in d["streams"]),
    }


def escrever_info(pasta, meta):
    info = {}
    f = pasta / "video.info.json"
    if f.exists():
        info = json.loads(f.read_text(encoding="utf-8"))
        f.unlink()  # só precisamos de poucos campos; evita um JSON gigante na pasta
    linhas = [
        f"url: {info.get('webpage_url', '')}",
        f"titulo: {info.get('title', '')}",
        f"autor: {info.get('uploader', '')}",
        f"duracao_s: {meta['duracao']:.1f}",
        f"resolucao: {meta['largura']}x{meta['altura']} @ {meta['fps']} fps",
        f"audio: {'sim' if meta['tem_audio'] else 'não'}",
        "descricao:", (info.get("description") or "")[:1500],
    ]
    (pasta / "info.txt").write_text("\n".join(linhas), encoding="utf-8")


def extrair_frames(video, pasta, duracao):
    fr = pasta / "frames"
    if fr.exists():
        shutil.rmtree(fr)
    fr.mkdir()
    n = max(8, min(36, round(duracao)))  # ~1 frame/s em vídeos curtos, no máx. 36
    fps = n / max(duracao, 0.1)
    r = rodar(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"fps={fps:.5f},scale=640:-2", "-q:v", "3", str(fr / "f_%03d.jpg")])
    if r.returncode != 0:
        sys.exit("Falha ao extrair frames:\n" + r.stderr[-800:])
    arquivos = sorted(fr.glob("f_*.jpg"))
    linhas = [f"{a.name}\t{(i + 0.5) / fps:.2f}s" for i, a in enumerate(arquivos)]
    (pasta / "frames.txt").write_text("\n".join(linhas), encoding="utf-8")
    return arquivos


def folhas_de_contato(pasta, arquivos):
    por_folha = 12
    for k in range(0, len(arquivos), por_folha):
        grupo = arquivos[k:k + por_folha]
        lista = pasta / "_lista.txt"
        lista.write_text("".join(f"file '{a.as_posix()}'\nduration 1\n" for a in grupo), encoding="utf-8")
        linhas = math.ceil(len(grupo) / 4)
        saida = pasta / f"contact-{k // por_folha + 1:02d}.jpg"
        r = rodar(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                   "-vf", f"scale=400:-2,tile=4x{linhas}:padding=6:color=black", "-frames:v", "1", "-q:v", "3", str(saida)])
        lista.unlink(missing_ok=True)
        if r.returncode != 0:
            print("aviso: folha de contato falhou:", r.stderr[-300:])


def cortes(video, pasta, duracao):
    r = rodar(["ffmpeg", "-v", "info", "-i", str(video), "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"])
    tempos = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    n = len(tempos) + 1
    media = duracao / n if n else duracao
    texto = [f"cortes_detectados: {len(tempos)}", f"duracao_media_do_plano_s: {media:.2f}",
             "tempos_s: " + ", ".join(f"{t:.2f}" for t in tempos)]
    (pasta / "cortes.txt").write_text("\n".join(texto), encoding="utf-8")
    return len(tempos), media


def transcrever(video, pasta):
    r = rodar(["whisper", str(video), "--model", "small", "--task", "transcribe", "--output_format", "srt", "--output_dir", str(pasta)])
    if r.returncode != 0:
        print("aviso: transcrição falhou:", r.stderr[-300:])
        return
    srt = pasta / (video.stem + ".srt")
    if srt.exists():
        srt.replace(pasta / "audio.srt")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--nome")
    ap.add_argument("--transcrever", action="store_true")
    ap.add_argument("--max-altura", type=int, default=1080)
    a = ap.parse_args()

    nome = slug(a.nome) if a.nome else None
    if not nome:
        r = rodar(["yt-dlp", "--no-playlist", "--js-runtimes", "node", "--print", "%(title)s", a.url])
        nome = slug(r.stdout.strip().splitlines()[0]) if r.returncode == 0 and r.stdout.strip() else "referencia"
    pasta = BASE / nome

    video = baixar(a.url, pasta, a.max_altura)
    meta = sonda(video)
    escrever_info(pasta, meta)
    arquivos = extrair_frames(video, pasta, meta["duracao"])
    folhas_de_contato(pasta, arquivos)
    n_cortes, media = cortes(video, pasta, meta["duracao"])
    if a.transcrever and meta["tem_audio"]:
        transcrever(video, pasta)

    print(f"PRONTO: {pasta}")
    print(f"  {meta['largura']}x{meta['altura']} @ {meta['fps']}fps, {meta['duracao']:.1f}s, áudio: {'sim' if meta['tem_audio'] else 'não'}")
    print(f"  {len(arquivos)} frames, {len(list(pasta.glob('contact-*.jpg')))} folha(s) de contato, {n_cortes} cortes (plano médio {media:.2f}s)")


if __name__ == "__main__":
    main()
