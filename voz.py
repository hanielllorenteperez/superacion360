"""Voz gratis (edge-tts) frase a frase, con pausas naturales y el momento de cada palabra.
Uso: python voz.py guiones/frases.json -> public/frases/<id>.wav + <id>.json
(cta = llamada final a suscribirse; se dice tras una pausa un poco más larga)"""
import asyncio, io, json, re, sys, wave
from pathlib import Path
import av
import numpy as np
import edge_tts

AQUI = Path(__file__).parent
g = json.loads((AQUI / sys.argv[1]).read_text(encoding="utf-8"))
OUT = AQUI / "public" / "frases"
OUT.mkdir(parents=True, exist_ok=True)
SR = 24000
# (ritmo, pausa): se prueba el primero y, si el vídeo queda de menos de 30 s, se habla más pausado y con pausas más largas
INTENTOS = [("-16%", 0.55), ("-20%", 0.7), ("-24%", 0.85), ("-26%", 1.0)]
MIN_SEG = 30.0


def decodificar(datos):
    c = av.open(io.BytesIO(datos))
    r = av.AudioResampler(format="fltp", layout="mono", rate=SR)
    x = np.concatenate([o.to_ndarray() for fr in c.decode(audio=0) for o in r.resample(fr)], axis=1)[0]
    a = np.abs(x) > 0.01  # quita el silencio que edge-tts deja al principio y al final
    i, j = (np.argmax(a), len(a) - np.argmax(a[::-1])) if a.any() else (0, len(x))
    return x[max(0, i - int(SR * 0.04)): j + int(SR * 0.08)], max(0, i - int(SR * 0.04))


async def frase(texto, ritmo):
    for intento in range(8):   # el servicio de voz a veces corta: más intentos y con más espera
        try:
            c = edge_tts.Communicate(texto, g["voz"], rate=ritmo, pitch=g.get("tono", "+0Hz"), boundary="WordBoundary")
            audio, marcas = b"", []
            async for t in c.stream():
                if t["type"] == "audio":
                    audio += t["data"]
                elif t["type"] == "WordBoundary":
                    marcas.append((t["offset"] / 1e7, (t["offset"] + t["duration"]) / 1e7))
            x, recorte = decodificar(audio)
            if len(x) > SR * 0.3 and len(marcas) == len(texto.split()):
                return x, [(a - recorte / SR, b - recorte / SR) for a, b in marcas]
        except Exception as e:
            print("reintento", intento + 1, e)
        await asyncio.sleep(3 * (intento + 1))
    raise SystemExit("No se pudo hacer la voz: " + texto)


async def hacer(v, ritmo, pausa_normal):
    cta = v.get("cta") or g["cta"]
    frases = [f for f in re.split(r"(?<=[.!?])\s+", v["texto"].strip()) if f] + [cta]
    trozos, palabras, t, cta_desde = [], [], 0.0, 0.0
    for k, f in enumerate(frases):
        x, marcas = await frase(f, ritmo)
        for w, (a, b) in zip(f.split(), marcas):
            palabras.append({"p": w, "a": round(t + max(0, a), 3), "b": round(t + max(0, b), 3)})
        if k == len(frases) - 1:
            cta_desde = palabras[-len(cta.split()):][0]["a"]
        pausa = 0 if k == len(frases) - 1 else (pausa_normal + 0.4 if k == len(frases) - 2 else pausa_normal)
        trozos.append(np.concatenate([x, np.zeros(int(SR * pausa))]))
        t += len(x) / SR + pausa
    return np.concatenate(trozos), palabras, t, cta_desde


async def main():
    for v in g["videos"]:
        for ritmo, pausa in INTENTOS:
            audio, palabras, t, cta_desde = await hacer(v, ritmo, pausa)
            if t + 1.3 >= MIN_SEG:
                break
        with wave.open(str(OUT / f"{v['id']}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
        dura = max(MIN_SEG, t + 1.3)
        (OUT / f"{v['id']}.json").write_text(json.dumps({"id": v["id"], "palabras": palabras, "dura": dura, "ctaDesde": cta_desde, "formato": v.get("formato", "frase")}, ensure_ascii=False), encoding="utf-8")
        print(v["id"], ritmo, pausa, round(dura, 1), "s")


asyncio.run(main())
