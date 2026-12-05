"""Proyecta las claves públicas de dos publicaciones CPLT. Solo lee archivos locales."""
import argparse
import csv
import hashlib
import re
import unicodedata
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
# Variantes institucionales del corte, cotejadas con ambas publicaciones y el padrón CUT.
# No extender estos alias a personas ni a otros tipos de organismo.
ALIAS = {
    "CABO DE HORNOS Y ANTARTICA": "12201", "ISLA DE PASCUA RAPA NUI": "05201",
    "LA CALERA": "05502", "LLAY LLAY": "05703", "MARCHIGE": "06204", "MARCHIGUE": "06204",
    "OHIGGINS": "11302", "PAIHUANO": "04105", "PUERTO AYSEN": "11201",
    "PUERTO NATALES": "12401", "PUERTO SAAVEDRA": "09116", "SAN PEDRO DE MELIPILLA": "13505",
    "SAN VICENTE DE TAGUA TAGUA": "06117", "TREHUACO": "16207",
}
CAMPOS_AUDITORIA = {
    "A": "IdFiscalizacion", "B": "IdProceso", "C": "Proceso", "G": "Institucion",
    "H": "Estado_FiscalizacionTA", "I": "Rol",
}


def normalizar(nombre):
    nombre = "".join(c for c in unicodedata.normalize("NFD", nombre.upper()) if not unicodedata.combining(c))
    return " ".join(re.findall("[A-Z0-9]+", nombre))


def resolver(padron):
    claves = {normalizar(r["comuna"]): r["cut"] for r in padron if r["cut"] == r["municipio_cut"]}
    if len(claves) != len({r["municipio_cut"] for r in padron}):
        raise ValueError("Hay un homónimo institucional en el padrón")
    def municipalidad(nombre):
        etiqueta = re.fullmatch(r"(?:(?:I|ILUSTRE) )?MUNICIPALIDAD DE (.+)", normalizar(nombre))
        if not etiqueta:
            raise ValueError("Tipo de organismo desconocido: " + nombre)
        k = etiqueta[1]
        cut = claves.get(k, ALIAS.get(k))
        if not cut:
            raise ValueError("Correspondencia por revisar: " + nombre)
        return cut
    return municipalidad


class Tabla(HTMLParser):
    def __init__(self):
        super().__init__()
        self.filas = []
        self.fila = []
        self.celda = None

    def terminar_fila(self):
        if self.fila and re.fullmatch(r"MU\d{3}", self.fila[0]["texto"]):
            self.filas.append(self.fila)
        self.fila = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.terminar_fila()
        elif tag == "td":
            self.celda = {"texto": "", "href": ""}
        elif tag == "a" and self.celda is not None:
            self.celda["href"] = dict(attrs).get("href", "")

    def handle_data(self, data):
        if self.celda is not None:
            self.celda["texto"] += data

    def handle_endtag(self, tag):
        if tag == "td" and self.celda is not None:
            self.fila.append(self.celda)
            self.celda = None
        elif tag in ("tr", "table"):
            self.terminar_fila()


def directorio(archivo, resolver_municipio):
    tabla = Tabla()
    tabla.feed(archivo.read_bytes().decode("latin1"))
    salida = []
    for fila in tabla.filas:
        codigo, nombre, _, ta = fila
        url_ta = ta["href"]
        if url_ta and not url_ta.endswith("?org=" + codigo["texto"]):
            raise ValueError("Enlace TA con código discordante")
        if not url_ta and "No publica en Portal Transparencia" not in ta["texto"]:
            raise ValueError("Celda TA sin interpretar")
        salida.append((resolver_municipio(nombre["texto"]), codigo["texto"], nombre["texto"], url_ta))
    return salida


def fiscalizaciones(archivo, resolver_municipio):
    with zipfile.ZipFile(archivo) as libro:
        strings = ["".join(t.text or "" for t in s.iter(N+"t")) for s in
                   ET.fromstring(libro.read("xl/sharedStrings.xml"))]
        hojas = ET.fromstring(libro.read("xl/workbook.xml")).findall(".//"+N+"sheet")
        if len(hojas) != 1 or hojas[0].get("name") != "Proceso_111":
            raise ValueError("Cambió la hoja seleccionada")
        salida = []
        with libro.open("xl/worksheets/sheet1.xml") as hoja:
            for _, fila in ET.iterparse(hoja):
                if fila.tag != N+"row":
                    continue
                campos = {}
                for c in fila.findall(N+"c"):
                    col = c.attrib["r"].rstrip("0123456789")
                    if col in CAMPOS_AUDITORIA:
                        v = c.findtext(N+"v")
                        campos[col] = strings[int(v)] if c.get("t") == "s" else v
                if fila.get("r") == "1":
                    if campos != CAMPOS_AUDITORIA:
                        raise ValueError("Cambió el encabezado de la base")
                else:
                    if campos["B"] != "111" or not campos["I"] or not campos["H"]:
                        raise ValueError("Proceso fuera del corte")
                    salida.append((resolver_municipio(campos["G"]), campos["A"], campos["B"],
                                  campos["G"], campos["H"], campos["I"], fila.get("r")))
                fila.clear()
    return salida


def guardar(ruta, columnas, filas, universo):
    if {r[0] for r in filas} != universo or len(filas) != len(universo):
        raise ValueError("La proyección no tiene una fila por entidad")
    if len({r[1] for r in filas}) != len(filas):
        raise ValueError("Identificador oficial duplicado")
    with ruta.open("w", newline="", encoding="utf-8") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(columnas)
        w.writerows(sorted(filas))
    print(ruta.name, len(filas), hashlib.sha256(ruta.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--html", type=Path, required=True)
    p.add_argument("--xlsx", type=Path, required=True)
    p.add_argument("--salida", type=Path, required=True)
    args = p.parse_args()
    raiz = Path(__file__).resolve().parents[2]
    with (raiz/"territorio/padrones/padron.csv").open(encoding="utf-8") as f:
        padron = list(csv.DictReader(f))
    universo = {r["municipio_cut"] for r in padron}
    municipalidad = resolver(padron)
    args.salida.mkdir(parents=True, exist_ok=True)
    guardar(args.salida/"directorio.csv", ["cut", "codigo_cplt", "nombre_cplt", "url_ta_declarada"],
            directorio(args.html, municipalidad), universo)
    guardar(args.salida/"fiscalizaciones.csv", ["cut", "id_fiscalizacion", "proceso", "institucion",
            "estado_del_proceso", "rol", "fila_excel"], fiscalizaciones(args.xlsx, municipalidad), universo)
