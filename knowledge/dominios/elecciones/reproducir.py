#!/usr/bin/env python3
"""Verifica ocho documentos electorales y dos hojas de cálculo, sin persistirlas."""
import hashlib
from io import BytesIO
import sys
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from zipfile import ZipFile

SAMPLES = {
    "boletin": (
        "https://www.servel.cl/wp-content/uploads/2025/12/Boletin-Escrutinio-PR-251215-1030_M1.pdf",
        "14268d42f0d1f721b494c76cf1fc2b0bccedff198219b70784eb0f16ade971b2",
    ),
    "municipal": (
        "https://segundotribunalelectoral.cl/wp-content/uploads/2025/01/Sentencia_de_Calificacion_Comuna_de_PROVIDENCIA.pdf",
        "4090019d323f2be525e1b3c53f4f50d9b4bd67ba13fd37ffc32bac4438302dfd",
    ),
    "alcaldia": (
        "https://firma.providencia.cl/dsign/cgi/sdoc.exe/sdoc/document?id=sFcUWpV0Ah9P0kQs9rBRQw%3D%3D",
        "4babe88e563e8058d4a0264797ca71901d9044bd22fcedb5c929ebe260c45d60",
    ),
    "cores": (
        "https://segundotribunalelectoral.cl/wp-content/uploads/2025/01/24_12_09_CORES_FALLO_ROL_320-2024-E_Escrutinio_General_y_Calificacion_-_Elecciones_de_Consejeros_Regionales.pdf",
        "9694c08f4f61ad6ba6c846fec2d16f667470239bf75dc119e99df68d60084acb",
    ),
    "santiago_iv": (
        "https://segundotribunalelectoral.cl/wp-content/uploads/2025/01/24_12_16_CORES_ACTA_DE_PROCLAMACION_ROL_320-2024-E_Escrutinio_General_y_Calificacion_-_Eleccion_Consejer-3.pdf",
        "f1c79483c67fe9c00c8fcccc56961413eaea39272c5529fcbe17a18dfc92bebf",
    ),
    "gobernacion": (
        "https://www.diariooficial.interior.gob.cl/publicaciones/2024/12/14/44024/01/2585013.pdf",
        "3fabc0be1b19ea5bee3d712ebc57f29e09d4ef21125dba46c9b3b60dff2f0723",
    ),
    "presidencial_calificacion": (
        "https://tricel.cl/wp-content/uploads/2026/01/Sent-de-proclamacion.pdf",
        "5d9e591b766d59c78052386a620ae3677fbddc16e5d019b6a2977c6a77d6fdde",
    ),
    "senadores_calificacion": (
        "https://tricel.cl/wp-content/uploads/2026/02/2211-2025-calificacion-senadores.pdf",
        "dfaf8e1baf9537014df237a2d16c736f58959605d4486e453f3bae5134b05ae6",
    ),
    "diputados": (
        "https://tricel.cl/wp-content/uploads/2026/02/Distrito-10.xlsx",
        "deebb53fc68daf755223aac773b89b71063d218f380c461637a10ea5876ef538",
    ),
    "senadores": (
        "https://tricel.cl/wp-content/uploads/2026/02/1a-Circunscripcion-Senatorial.xlsx",
        "8fe70b12b569abb083f078860965ac2e005a192f6830d0334fea11a00795e014",
    ),
}
MAX_BYTES = 2 * 1024 * 1024
PDF_ESCANEADOS = {"presidencial_calificacion", "senadores_calificacion"}
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
EXPECTED = {
    "diputados": ("ELECCIÓN DE DIPUTADOS - 16 NOVIEMBRE 2025", "DISTRITO 10", "8"),
    "senadores": ("ELECCIÓN DE SENADORES - 16 NOVIEMBRE 2025", "1ª CIRCUNSCRIPCIÓN SENATORIAL", "2"),
}


def proyectar_planilla(datos):
    with ZipFile(BytesIO(datos)) as libro:
        esquema = ElementTree.fromstring(libro.read("xl/workbook.xml"))
        if esquema.find(".//m:sheet", NS).get("name") != "DETERMINACION":
            raise ValueError("Cambio de estructura XLSX")
        etiquetas = ElementTree.fromstring(libro.read("xl/sharedStrings.xml"))
        cadenas = ["".join(n.text or "" for n in c.findall(".//m:t", NS)) for c in etiquetas]
        hoja = ElementTree.fromstring(libro.read("xl/worksheets/sheet1.xml"))
        celdas = []
        for referencia in ("B3", "B5", "D8"):
            celda = hoja.find(f".//m:c[@r='{referencia}']", NS)
            valor = celda.findtext("m:v", namespaces=NS)
            celdas.append(cadenas[int(valor)] if celda.get("t") == "s" else valor)
        return tuple(celdas)


def comprobar():
    for nombre, (url, esperada) in SAMPLES.items():
        solicitud = Request(url, headers={"User-Agent": "Corrupedia-source-check/1.0"})
        limite = MAX_BYTES * 2 if nombre in PDF_ESCANEADOS else MAX_BYTES
        with urlopen(solicitud, timeout=20) as respuesta:
            datos = respuesta.read(limite + 1)
        if len(datos) > limite:
            raise ValueError(f"{nombre}: supera el límite por respuesta")
        huella = hashlib.sha256(datos).hexdigest()
        if huella != esperada:
            raise ValueError(f"{nombre}: huella distinta; comprobar edición o control de acceso")
        if nombre in EXPECTED:
            muestra = proyectar_planilla(datos)
            if muestra != EXPECTED[nombre]:
                raise ValueError(f"{nombre}: cambiaron los valores de DETERMINACION")
            print(f"{nombre} DETERMINACION B3/B5/D8 {muestra}")
        elif not datos.startswith(b"%PDF-"):
            raise ValueError(f"{nombre}: se esperaba PDF")
        print(f"{huella}  {nombre}")
        time.sleep(0.5)


if __name__ == "__main__":
    try:
        comprobar()
    except (OSError, ValueError, KeyError, ElementTree.ParseError) as error:
        print(f"Consulta detenida: {error}", file=sys.stderr)
        sys.exit(1)
