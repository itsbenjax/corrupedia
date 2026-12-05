"""Compila registros de fuente y conserva su catálogo de procedencia."""
import argparse
import csv
import hashlib
import io
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
K = ROOT / "knowledge"
CAMPOS = ("id organismo familia cut entrada endpoint metodo formato granularidad periodo paginacion limites "
          "licencia estado fecha huella evidencia responsable alternativa").split()
ESTADOS = ("descubierta", "verificada", "muestra reproducida", "restringida", "caída", "sin fuente localizada")


def respaldo(ruta):
    p = (ROOT / ruta).resolve()
    if not ruta or not p.is_relative_to(K) or not p.is_file():
        raise ValueError(f"Referencia ausente o fuera de knowledge: {ruta}")


def fuentes():
    registros = {}
    for p in sorted(K.rglob("fuentes.json")):
        filas = json.loads(p.read_text(encoding="utf-8"))
        for fila in filas:
            id_ = fila["id"]
            if id_ in registros or not re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]*", id_):
                raise ValueError(f"ID duplicado o inválido: {id_}")
            if set(fila) != set(CAMPOS):
                raise ValueError(f"{id_}: revisar campos {set(fila) ^ set(CAMPOS)}")
            if not all(isinstance(fila[k], str) for k in CAMPOS) or fila["estado"] not in ESTADOS:
                raise ValueError(f"{id_}: campo o estado inválido")
            for k in ("organismo", "familia", "metodo", "formato", "granularidad", "periodo", "limites",
                      "paginacion", "licencia", "responsable", "alternativa"):
                if not fila[k].strip():
                    raise ValueError(f"{id_}: falta {k}")
            if fila["cut"] and not re.fullmatch(r"[0-9]{5}", fila["cut"]):
                raise ValueError(f"{id_}: CUT inválido")
            date.fromisoformat(fila["fecha"])
            respaldo(fila["evidencia"])
            huella = fila["huella"]
            if (fila["estado"] == "muestra reproducida" or huella) and not re.fullmatch("[0-9a-f]{64}", huella):
                raise ValueError(f"{id_}: huella SHA-256 inválida")
            for u in (fila["entrada"], fila["endpoint"]):
                if u and (urlsplit(u).scheme not in ("http", "https") or not urlsplit(u).hostname or urlsplit(u).username):
                    raise ValueError(f"{id_}: enlace inválido")
            url = fila["endpoint"] or fila["entrada"]
            if not url and fila["estado"] != "sin fuente localizada":
                raise ValueError(f"{id_}: falta URL")
            registros[id_] = {**fila, "dominio": urlsplit(url).hostname or "",
                              "registro": p.relative_to(ROOT).as_posix()}
    return registros


def serializar(registros):
    salida = io.StringIO()
    w = csv.DictWriter(salida, fieldnames=[*CAMPOS, "dominio", "registro"], lineterminator="\n")
    w.writeheader()
    w.writerows(registros[k] for k in sorted(registros))
    return salida.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()
    registros = fuentes()
    contenido = serializar(registros)
    destino = K/"catalogo/fuentes.csv"
    if args.verificar:
        if not destino.exists() or destino.read_bytes() != contenido:
            raise SystemExit("El catálogo difiere de las fuentes por carril")
    else:
        destino.write_bytes(contenido)
    print(len(registros), "fuentes · SHA-256 catálogo", hashlib.sha256(contenido).hexdigest())
