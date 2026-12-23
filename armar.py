"""Reparte fondos y música SIN repetir: cada vídeo coge los menos usados hasta ahora (memoria.json).
Uso: python armar.py   (después de voz.py) -> public/frases/<id>.json con fondos y música"""
import hashlib, json, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).parent
MEM = AQUI / "memoria.json"
mem = json.loads(MEM.read_text(encoding="utf-8")) if MEM.exists() else {}
for k in ("fondos", "musica", "subs", "gancho", "grade", "acento", "zoom", "barra"):
    mem.setdefault(k, {})
fondos = sorted(p.stem for p in (AQUI / "public" / "fondos").glob("*.mp4"))
musicas = sorted(p.stem for p in (AQUI / "public" / "musica").glob("*.mp3"))
TOMAS = 5
# lo recién añadido empieza un poco por debajo de lo ya usado: sale antes, pero mezclado con lo de siempre
for fam, lista in (("fondos", fondos), ("musica", musicas)):
    if mem[fam]:
        suelo = max(0, min(mem[fam].values()) - 1)
        for x in lista:
            mem[fam].setdefault(x, suelo)
ESTILOS = {  # cada vídeo coge, de cada familia, lo menos usado hasta ahora
    "subs": ["karaoke", "pildora", "caja", "cine"],
    "gancho": ["caja", "titular", "nota", "comillas"],
    "grade": ["natural", "calido", "frio", "dorado"],
    "acento": ["oro", "cian", "coral", "lila"],
    "zoom": ["entra", "sale"],
    "barra": ["arriba", "abajo"],
}


def dur(f):
    import av
    with av.open(str(AQUI / "public" / "fondos" / (f + ".mp4"))) as c:
        return round(c.duration / 1e6, 2)


def menos_usados(lista, uso, n):
    # menos usados primero; a igualdad, orden mezclado que cambia en cada vuelta (para no repetir las mismas combinaciones)
    total = sum(uso.values())
    orden = sorted(lista, key=lambda x: (uso.get(x, 0), hashlib.md5(f"{x}{total}".encode()).hexdigest()))
    return orden[:n]


usados_est = {k: set() for k in ESTILOS}
ya = set()  # fondos ya usados en esta tanda: no se repiten dentro de ella mientras queden libres
g = json.loads((AQUI / "guiones" / "frases.json").read_text(encoding="utf-8"))
for v in g["videos"]:
    p = AQUI / "public" / "frases" / f"{v['id']}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    libres = [f for f in fondos if f not in ya] or fondos
    sel = menos_usados(libres, mem["fondos"], min(TOMAS, len(libres)))
    ya.update(sel)
    for f in sel:
        mem["fondos"][f] = mem["fondos"].get(f, 0) + 1
    m = menos_usados(musicas, mem["musica"], 1)[0]
    mem["musica"][m] = mem["musica"].get(m, 0) + 1
    d["fondos"] = [{"f": f, "dur": dur(f)} for f in sel]
    d["musica"] = m
    est = {}
    for fam, opciones in ESTILOS.items():
        # el 1.º de una tanda no debe repetir lo de los demás de la misma tanda mientras queden opciones
        libres_e = [o for o in opciones if o not in usados_est[fam]] or opciones
        o = menos_usados(libres_e, mem[fam], 1)[0]
        usados_est[fam].add(o); mem[fam][o] = mem[fam].get(o, 0) + 1; est[fam] = o
    d["estilo"] = est
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    print(v["id"], sel, m, est)
MEM.write_text(json.dumps(mem, ensure_ascii=False, indent=1), encoding="utf-8")
