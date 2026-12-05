#!/usr/bin/env python3
"""Reconstruye la proyección territorial de la edición CUT 2018 v04."""
import argparse
import csv
import hashlib
import io
import re
import unicodedata
from collections import Counter
from pathlib import Path

CAMPOS = ("cut", "region", "comuna", "municipalidad", "municipio_cut")
COLUMNAS_XLS = [
    "Código Región", "Nombre Región", "Abreviatura Región", "Código Provincia",
    "Nombre Provincia", "Código Comuna 2018", "Nombre Comuna",
]
SHA_XLS = "d1b7fc3abb93cea3d115861579297d8bbdc9a7c762c958e646cd01b804df1ea0"
COMUNAS_POR_REGION = dict(zip(
    (f"{n:02d}" for n in range(1, 17)),
    (7, 9, 9, 15, 38, 33, 30, 33, 32, 30, 10, 11, 52, 12, 4, 21),
))


def exigir(condicion, razon):
    if not condicion:
        raise ValueError(razon)


def validar(filas):
    cortes = Counter(fila["cut"] for fila in filas)
    municipios = Counter(fila["municipio_cut"] for fila in filas)
    regiones = Counter(fila["cut"][:2] for fila in filas)
    exigir(list(cortes) == sorted(cortes), "orden CUT")
    exigir(len(filas) == len(cortes) == 346, "346 CUT comunales únicos")
    exigir(regiones == COMUNAS_POR_REGION, "universo regional")
    exigir(len(municipios) == 345 and set(cortes) - set(municipios) == {"12202"},
           "universo municipal")
    exigir({cut: n for cut, n in municipios.items() if n != 1} == {"12201": 2},
           "municipios repetidos")
    por_cut = {fila["cut"]: fila for fila in filas}
    for fila in filas:
        cut = fila["cut"]
        municipio = fila["municipio_cut"]
        exigir(re.fullmatch(r"[0-9]{5}", cut), f"CUT inválido: {cut!r}")
        exigir(all(fila.values()), f"campo vacío: {cut}")
        exigir(municipio == ("12201" if cut == "12202" else cut),
               f"asignación municipal: {cut}")
        exigir(fila["municipalidad"] == "Municipalidad de " + por_cut[municipio]["comuna"],
               f"etiqueta municipal: {cut}")
    for cut, comuna in {
        "01101": "Iquique", "12201": "Cabo de Hornos", "12202": "Antártica",
        "13123": "Providencia", "16101": "Chillán",
    }.items():
        exigir(por_cut[cut]["comuna"] == comuna, f"identidad territorial: {cut}")
    return por_cut


def proyectar(datos):
    import xlrd

    exigir(hashlib.sha256(datos).hexdigest() == SHA_XLS, "cambió el XLS de origen")
    hoja = xlrd.open_workbook(file_contents=datos).sheet_by_name("Sheet 1")
    exigir(hoja.row_values(0) == COLUMNAS_XLS, "cambió el esquema XLS")
    filas = []
    for indice in range(1, hoja.nrows):
        cod_region, region, _, cod_prov, _, cut, comuna = hoja.row_values(indice)
        exigir(all(isinstance(valor, str) for valor in (cod_region, cod_prov, cut)),
               f"código XLS con tipo inesperado en fila {indice + 1}")
        exigir(len(cod_region) == 2 and len(cod_prov) == 3
               and cut.startswith(cod_prov) and cod_prov.startswith(cod_region),
               f"jerarquía CUT inválida en fila {indice + 1}")
        filas.append({"cut": cut, "region": unicodedata.normalize("NFC", region.strip()),
                      "comuna": unicodedata.normalize("NFC", comuna.strip())})
    nombres = {fila["cut"]: fila["comuna"] for fila in filas}
    for fila in filas:
        municipio = "12201" if fila["cut"] == "12202" else fila["cut"]
        fila["municipalidad"] = "Municipalidad de " + nombres[municipio]
        fila["municipio_cut"] = municipio
    filas.sort(key=lambda fila: fila["cut"])
    validar(filas)
    salida = io.StringIO(newline="")
    escritor = csv.DictWriter(salida, fieldnames=CAMPOS, lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls", type=Path, help="Archivo oficial CUT_2018_v04.xls")
    parser.add_argument("--salida", type=Path, default=Path(__file__).with_name("padron.csv"))
    parser.add_argument("--escribir", action="store_true", help="Genera el CSV a partir del XLS")
    args = parser.parse_args()
    if args.escribir and not args.xls:
        parser.error("--escribir requiere --xls")

    if args.xls:
        proyeccion = proyectar(args.xls.read_bytes())
        if args.escribir:
            args.salida.write_bytes(proyeccion)
        else:
            exigir(args.salida.read_bytes() == proyeccion, "el CSV difiere de la proyección XLS")
    with args.salida.open(encoding="utf-8", newline="") as entrada:
        lector = csv.DictReader(entrada)
        exigir(tuple(lector.fieldnames or []) == CAMPOS, "esquema del padrón")
        validar(list(lector))
    print("346 comunas, 345 municipalidades, 16 regiones")
    print(f"SHA-256 CSV {hashlib.sha256(args.salida.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
