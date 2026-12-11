"""Deja cada canción siempre al mismo volumen (muy por debajo de la voz) -> public/musica/<nombre>.wav
Uso: python nivelar.py   (hace todas las de pistas/)"""
import av, numpy as np, wave
from pathlib import Path

AQUI = Path(__file__).parent
SR = 48000
OBJETIVO_DB = -41  # bajada pedida por Haniel (antes -37 y, antes, -34)


def nivelar(mp3):
    r = av.AudioResampler(format="fltp", layout="stereo", rate=SR)
    c = av.open(str(mp3))
    x = np.concatenate([o.to_ndarray() for f in c.decode(audio=0) for o in r.resample(f)], axis=1)
    x = x[:, SR * 10: SR * 10 + SR * 75]  # sin la intro, 75 s
    w = SR // 2
    rms = np.array([np.sqrt((x[:, i:i + w] ** 2).mean()) + 1e-9 for i in range(0, x.shape[1], w)])
    gan = np.minimum(10 ** (OBJETIVO_DB / 20) / rms, 8.0)
    gan = np.convolve(np.pad(gan, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    y = np.clip(x * np.interp(np.arange(x.shape[1]), np.arange(len(gan)) * w + w / 2, gan), -1, 1)
    with wave.open(str(AQUI / "public" / "musica" / (mp3.stem.split("--")[-1] + ".wav")), "wb") as s:
        s.setnchannels(2); s.setsampwidth(2); s.setframerate(SR)
        s.writeframes((y.T * 32767).astype("<i2").tobytes())


import subprocess
for m in sorted((AQUI / "pistas").glob("*.mp3")):
    nivelar(m)
    n = m.stem.split("--")[-1]
    w = AQUI / "public" / "musica" / (n + ".wav")
    subprocess.run(["npx", "remotion", "ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-b:a", "160k", str(w.with_suffix(".mp3"))], check=True, shell=True)
    w.unlink()
    print("ok", m.stem)
