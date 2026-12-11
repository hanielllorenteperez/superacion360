"""Cambia SOLO el sonido de un vídeo ya montado (voz + música nivelada), sin volver a montar la imagen.
Uso: python mezclar_audio.py <video.mp4> <id>   (lee public/frases/<id>.json y .wav)"""
import av, json, subprocess, sys, wave
import numpy as np
from pathlib import Path

AQUI = Path(__file__).parent
SR = 48000


def leer(f):
    r = av.AudioResampler(format="fltp", layout="stereo", rate=SR)
    return np.concatenate([o.to_ndarray() for fr in av.open(str(f)).decode(audio=0) for o in r.resample(fr)], axis=1)


video, vid = sys.argv[1], sys.argv[2]
d = json.loads((AQUI / "public" / "frases" / f"{vid}.json").read_text(encoding="utf-8"))
largo = int(av.open(video).duration / 1e6 * SR)
voz = leer(AQUI / "public" / "frases" / f"{vid}.wav")
mus = leer(AQUI / "public" / "musica" / f"{d['musica']}.mp3")
mus = np.tile(mus, (1, largo // mus.shape[1] + 1))[:, :largo]
rampa = np.ones(largo)
a, b = int(SR * 20 / 30), int(SR * 30 / 30)
rampa[:a] = np.linspace(0, 1, a); rampa[-b:] = np.linspace(1, 0, b)
mix = mus * rampa
n = min(voz.shape[1], largo)
mix[:, :n] += voz[:, :n]
mix = np.clip(mix, -1, 1)
tmp = AQUI / f"_mix_{vid}.wav"
with wave.open(str(tmp), "wb") as s:
    s.setnchannels(2); s.setsampwidth(2); s.setframerate(SR); s.writeframes((mix.T * 32767).astype("<i2").tobytes())
salida = Path(video).with_suffix(".nuevo.mp4")
subprocess.run(["npx", "remotion", "ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", str(tmp), "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(salida)], check=True, shell=True)
tmp.unlink()
salida.replace(Path(video).with_name(Path(video).stem.replace("frase", "musica-baja") + ".mp4"))
print("ok", salida)
