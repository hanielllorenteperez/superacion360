# -*- coding: utf-8 -*-
r"""Sube un Short de «Superación360» a YouTube (API oficial, gratis) y lo apunta en la libreta.
  python subir.py guiones/hoy/<id>.json salida/<id>.mp4 privado|programado
- privado    -> se sube en PRIVADO (para revisar).
- programado -> privado con hora de publicación: YouTube lo hace PÚBLICO solo en la siguiente hora libre de config.json.
Necesita YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Si se acaba el cupo del día, sale con código 3."""
import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from fabrica import guardar_estado, leer_estado  # noqa: E402

FMT = "%Y-%m-%dT%H:%M:%S.000Z"
CREDITOS = {
    "rumination": "Rumination", "midnight-tale": "Midnight Tale", "teller-of-the-tales": "Teller of the Tales", "rising-tide": "Rising Tide",
    "almost-in-f": "Almost in F",
    "clean-soul": "Clean Soul",
    "dreams-become-real": "Dreams Become Real",
    "healing": "Healing",
    "inspired": "Inspired",
    "meditation-impromptu-01": "Meditation Impromptu 01",
    "reawakening": "Reawakening",
    "windswept": "Windswept",
}


def youtube():
    cred = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                       client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token",
                       scopes=["https://www.googleapis.com/auth/youtube.upload"])
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


def siguiente_hora(estado, ahora=None):
    cfg = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
    ahora = ahora or datetime.now(timezone.utc)
    ocupadas = {s.get("publica") for s in estado["shorts"] if s.get("publica")}
    huecos = []
    for dia in range(0, 8):
        base = (ahora + timedelta(days=dia)).replace(second=0, microsecond=0)
        for h in cfg["horas_utc"]:
            hh, mm = (int(x) for x in h.split(":"))
            huecos.append(base.replace(hour=hh, minute=mm))
    for t in sorted(huecos):
        if t - ahora > timedelta(minutes=20) and t.strftime(FMT) not in ocupadas:
            return t.strftime(FMT)
    raise SystemExit("No hay horas libres en los próximos 7 días")


def descripcion(receta):
    musica = ""
    p = AQUI / "public" / "frases" / f"{receta['id']}.json"
    if p.exists():
        m = json.loads(p.read_text(encoding="utf-8")).get("musica", "")
        if m and m not in CREDITOS:
            raise SystemExit(f"Falta el crédito de la música {m} en CREDITOS (licencia CC BY)")
        if m in CREDITOS:
            musica = f"\n\nMúsica: «{CREDITOS[m]}» de Kevin MacLeod (incompetech.com), licencia CC BY 4.0."
    cierres = ["Suscríbete a Superación360 y comparte este vídeo con alguien que lo necesite.",
               "¿Con qué frase te quedas? Escríbela en los comentarios.",
               "Guarda este vídeo para el día que lo necesites.",
               "Envíaselo a alguien que hoy lo necesite escuchar.",
               "¿Te pasó algo así? Cuéntanoslo abajo."]
    cierre = cierres[sum(map(ord, receta["id"])) % len(cierres)]
    return (f"{receta['texto']}\n\n{cierre}\n\n"
            f"#motivacion #superacion #crecimientopersonal #frasesinspiradoras #shorts{musica}\nVídeos de fondo: Pexels.")


def main():
    receta_p, mp4, modo = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    receta = json.loads(receta_p.read_text(encoding="utf-8"))
    estado = leer_estado()
    publica = siguiente_hora(estado) if modo == "programado" else None
    cuerpo = {"snippet": {"title": (receta["titulo"] + " #shorts")[:100], "description": descripcion(receta)[:4990],
                          "tags": ["motivación", "superación", "crecimiento personal", "frases", "frases motivadoras", "shorts"],
                          "categoryId": "22", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
              "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}}
    if publica:
        cuerpo["status"]["publishAt"] = publica
        print(f"Se hará público solo el {publica} (UTC)", flush=True)
    try:
        media = MediaFileUpload(mp4, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
        pet = youtube().videos().insert(part="snippet,status", body=cuerpo, media_body=media)
        resp = None
        while resp is None:
            st, resp = pet.next_chunk()
            if st:
                print(f"  subido {int(st.progress() * 100)} %", flush=True)
    except HttpError as e:
        if e.resp.status in (403, 429) and (b"quotaExceeded" in e.content or b"uploadLimitExceeded" in e.content):
            print("YouTube no deja subir más hoy (cupo agotado).")
            sys.exit(3)
        raise
    url = f"https://youtube.com/shorts/{resp['id']}"
    print("Subido:", url, flush=True)
    estado = leer_estado()
    estado["usados"] = sorted(set(estado["usados"]) | {receta["id"]})
    estado["shorts"].append({"nombre": receta["id"], "fecha": datetime.now(timezone.utc).strftime(FMT), "titulo": receta["titulo"],
                             "url": url, "modo": modo, "publica": publica})
    guardar_estado(estado)
    Path("salida").mkdir(exist_ok=True)
    with open("salida/subidos.txt", "a", encoding="utf-8") as f:
        f.write(f"- {receta['titulo']} → {url} ({'público el ' + publica + ' UTC' if publica else 'PRIVADO'})\n")


if __name__ == "__main__":
    main()
