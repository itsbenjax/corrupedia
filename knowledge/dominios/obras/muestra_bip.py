"""Proyección de postulaciones municipales del primer bloque del CSV público BIP 2026."""
import argparse
import csv
import hashlib
import io
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

FICHA = "https://bidat.gob.cl/details/ficha/dato/iniciativas-de-inversion-2026"
CAMPOS = ("EBI_CODIGO", "EBI_PARTE", "EBI_ANO_POSTULA", "EBI_ETAPA_POSTULA",
          "CMN_CLAVE", "EBI_INS_RESPONSABLE", "EBI_NOMBRE")
TAM = 65536


class Enlace(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("title") == "Descargar recurso":
            self.urls.append(a["href"])


def descargar():
    with urllib.request.urlopen(FICHA, timeout=20) as r:
        pagina = r.read(320000).decode()
    html = Enlace()
    html.feed(pagina)
    if len(html.urls) != 1 or not html.urls[0].startswith("https://bidat.gob.cl/contenido-web/recurso/"):
        raise ValueError("Revisar el enlace de descarga en la ficha oficial")
    req = urllib.request.Request(html.urls[0], headers={"Range": "bytes=0-65535", "User-Agent": "Corrupedia-Muestra/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        if r.status != 206 or not re.fullmatch(r"bytes 0-65535/\d+", r.headers.get("Content-Range", "")):
            raise ValueError("El servidor no confirmó el acceso parcial")
        return r.read(TAM)


def proyectar(bloque):
    if len(bloque) != TAM:
        raise ValueError("Fragmento incompleto")
    # Descarta el último registro truncado, incluso si su campo de texto tiene saltos de línea internos.
    contenido = bloque[:bloque.rfind(b"\n")+1].decode("utf-8-sig")
    registros = csv.DictReader(io.StringIO(contenido, newline=""), delimiter=";")
    if not set(CAMPOS).issubset(registros.fieldnames):
        raise ValueError("Cambió el esquema de la descarga")
    salida = io.StringIO()
    w = csv.writer(salida, lineterminator="\n")
    w.writerow(("cut", *CAMPOS))
    padron = Path(__file__).resolve().parents[2] / "territorio/padrones/padron.csv"
    with padron.open(encoding="utf-8", newline="") as f:
        municipios = {v["municipio_cut"]: v["municipalidad"].upper() for v in csv.DictReader(f)}
    for r in registros:
        if None in r or None in r.values() or not r["EBI_INS_RESPONSABLE"].startswith("MUNICIPALIDAD DE "):
            continue
        comuna = re.fullmatch(r"(\d{4,5})(?:\.0)?", r["CMN_CLAVE"])
        if not comuna or r["EBI_ANO_POSTULA"] != "2026":
            continue
        cut = comuna[1].zfill(5)
        responsable = r["EBI_INS_RESPONSABLE"].split(" REGION DE ", 1)[0].strip()
        if responsable != municipios.get(cut):
            raise ValueError("Cotejar CUT de localización y nombre del municipio responsable: " + cut)
        w.writerow([cut, *(r[k] for k in CAMPOS)])
    return salida.getvalue().encode()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fragmento", type=Path, help="Usar los primeros 65.536 bytes de esta edición, sin acceder a la red")
    p.add_argument("--salida", type=Path, required=True)
    a = p.parse_args()
    bloque = a.fragmento.read_bytes() if a.fragmento else descargar()
    proyeccion = proyectar(bloque)
    a.salida.write_bytes(proyeccion)
    print("SHA-256 fragmento", hashlib.sha256(bloque).hexdigest())
    print("SHA-256 proyección", hashlib.sha256(proyeccion).hexdigest())
