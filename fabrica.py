# -*- coding: utf-8 -*-
"""Fábrica de «Superación360»: elige los siguientes guiones del banco, y deja listo guiones/frases.json.
  python fabrica.py preparar N   -> escribe guiones/frases.json con los N guiones que toquen (los menos usados primero)
                                   e imprime LISTA=id1 id2 ...
Apunta lo usado en estado-bot.json (lo guarda subir.py al subir, o 'preparar' con --reservar)."""
import json, sys
from pathlib import Path

AQUI = Path(__file__).parent
ESTADO = AQUI / "estado-bot.json"


def leer_estado():
    return json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {"usados": [], "shorts": []}


def guardar_estado(e):
    ESTADO.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")


def cierre(base, b):
    """La frase final cambia según el formato y el guion (siempre la misma para el mismo guion)."""
    ops = base.get("ctas", {}).get(b.get("formato", "frase")) or [base["cta"]]
    return ops[sum(map(ord, b["id"])) % len(ops)]


def preparar(n):
    banco = json.loads((AQUI / "guiones" / "banco.json").read_text(encoding="utf-8"))
    est = leer_estado()
    libres = [b for b in banco if b["id"] not in est["usados"]]
    if len(libres) < n:
        print(f"::warning::Quedan solo {len(libres)} guiones sin usar en guiones/banco.json: ¡hay que escribir más!", file=sys.stderr)
    elegidos = libres[:n]
    if not elegidos:
        raise SystemExit("No quedan guiones nuevos en guiones/banco.json")
    base = json.loads((AQUI / "guiones" / "base.json").read_text(encoding="utf-8"))
    base["videos"] = [{"id": b["id"], "texto": b["texto"], "formato": b.get("formato", "frase"),
                       "cta": cierre(base, b)} for b in elegidos]
    (AQUI / "guiones" / "frases.json").write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding="utf-8")
    hoy = AQUI / "guiones" / "hoy"
    hoy.mkdir(exist_ok=True)
    for b in elegidos:
        (hoy / f"{b['id']}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print("LISTA=" + " ".join(b["id"] for b in elegidos))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "preparar":
        preparar(int(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
