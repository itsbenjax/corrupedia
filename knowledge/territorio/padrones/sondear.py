#!/usr/bin/env python3
"""Repite las muestras públicas de SINIM o MOP y muestra solo sus proyecciones."""
import argparse
import csv
import hashlib
import html
import json
import re
import subprocess
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

SINIM = "https://datos.sinim.gov.cl/"
MOP = "https://rest-sit.mop.gob.cl/arcgis/rest/services/INTEROP/SERVICIO_DPA/MapServer/1"
FICHAS = ("13123", "01101", "12201", "16101")
RUBROS = ("Geografía y Censo", "Población Comunal", "Ingresos Municipales",
          "Gastos Municipales", "Educación Municipal", "Salud Municipal", "CASEN",
          "Desarrollo y Gestión Territorial", "RRHH Sector Municipal",
          "Transferencias y Compensaciones SUBDERE", "Fondo Común Municipal")
VARIABLES = {
    "Población Comunal, Estimada por el INE",
    "Ingresos Municipales (Ingreso Total Percibido)",
}


def sha(datos):
    return hashlib.sha256(datos).hexdigest()


def clave(texto):
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto)
                         if not unicodedata.combining(c))
    return " ".join(sin_tildes.casefold().split())


def texto(fragmento):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragmento)).split())


class MuestraHTTP:
    """Un acceso por URL, con pausa entre consultas y sin seguir redirecciones."""

    def __init__(self):
        self.cache = {}
        self.ultimo_acceso = None

    def leer(self, url):
        if url in self.cache:
            return self.cache[url]
        if self.ultimo_acceso is not None:
            time.sleep(max(0, 2 - (time.monotonic() - self.ultimo_acceso)))
        respuesta = subprocess.run(
            ["curl", "--silent", "--show-error", "--fail", "--max-time", "25",
             "--max-filesize", "150000", "--write-out", "%{http_code}", url],
            check=True, capture_output=True,
        ).stdout
        self.ultimo_acceso = time.monotonic()
        cuerpo, estado = respuesta[:-3], respuesta[-3:]
        if estado != b"200":
            raise ValueError(f"HTTP {estado.decode()} en {url}")
        if re.search(rb"(?i)<title>[^<]*(?:captcha|request rejected|access denied|forbidden)", cuerpo):
            raise ValueError(f"control de acceso en {url}")
        self.cache[url] = cuerpo
        return cuerpo


def evidencia(url, datos, proyeccion):
    canon = json.dumps(proyeccion, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")).encode()
    return {
        "url": url, "bytes_http": len(datos), "sha256_http": sha(datos),
        "sha256_proyeccion": sha(canon), "proyeccion": proyeccion,
    }


def sinim(http, padron):
    url = SINIM + "ficha_comunal.php"
    cuerpo = http.leer(url)
    pagina = cuerpo.decode()
    selector = re.search(r'<select\b[^>]*\bid="municipio"[^>]*>(.*?)</select>', pagina, re.S)
    if selector is None:
        raise ValueError("SINIM: falta select#municipio")
    opciones = re.findall(r'<option\b[^>]*\bvalue="([0-9]{5})"[^>]*>(.*?)</option>',
                         selector[1], re.S)
    directorio = {cut: texto(etiqueta).removesuffix(f" - {cut}") for cut, etiqueta in opciones}
    if len(directorio) != len(opciones):
        raise ValueError("SINIM: CUT duplicado en select#municipio")
    municipios = {r["cut"]: r["comuna"] for r in padron if r["cut"] == r["municipio_cut"]}
    comunes = sorted(directorio.keys() & municipios.keys())
    proyeccion = {
        "selector": "select#municipio > option[value] con cinco dígitos",
        "total_cut": len(directorio),
        "sha256_cut_ordenados_lf": sha(("\n".join(sorted(directorio)) + "\n").encode()),
        "faltantes_en_selector": sorted(municipios.keys() - directorio.keys()),
        "extras_en_selector": sorted(directorio.keys() - municipios.keys()),
        "etiquetas_discrepantes": [
            {"cut": cut, "padron": municipios[cut], "sinim": directorio[cut]}
            for cut in comunes if clave(municipios[cut]) != clave(directorio[cut])
        ],
        "aviso_primera_edicion_2025": bool(re.search(
            r"año 2025 corresponde a la publicación de la primera edición", texto(pagina), re.I
        )),
        "condiciones_observadas": "sin fines comerciales" in texto(pagina),
    }
    salida = {"selector": evidencia(url, cuerpo, proyeccion), "fichas": {}}
    for cut in FICHAS:
        url = SINIM + "impresion_ficha_comunal.php?" + urlencode(
            {"municipio": cut, "provincia": "T", "region": "T"}
        )
        cuerpo = http.leer(url)
        pagina = cuerpo.decode()
        cabeceras = [texto(h) for h in re.findall(r"<h[13]\b[^>]*>(.*?)</h[13]>", pagina, re.S)]
        if not cabeceras or cut not in directorio or clave(cabeceras[0]) != clave(directorio[cut]):
            raise ValueError(f"SINIM: la identidad de la ficha no coincide con el selector ({cut})")
        filas = {}
        for fila in re.findall(r"<tr\b[^>]*>(.*?)</tr>", pagina, re.S):
            celdas = [texto(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
            if celdas and celdas[0] in VARIABLES:
                filas[celdas[0]] = celdas[1:]
        notas = re.findall(r"<li\b[^>]*>(.*?)</li>", pagina, re.S)
        proyeccion = {
            "cut_consultado": cut, "titulo_h1": cabeceras[0],
            "rubros_h3": [h for h in cabeceras[1:] if h.startswith(RUBROS)],
            "filas_seleccionadas_desde_td": filas,
            "nota_actualizacion": next((texto(n) for n in notas
                                       if texto(n).startswith("Información última actualización")), None),
        }
        salida["fichas"][cut] = evidencia(url, cuerpo, proyeccion)
    return salida


def arcgis(http, url):
    cuerpo = http.leer(url)
    datos = json.loads(cuerpo)
    if "error" in datos or datos.get("exceededTransferLimit"):
        raise ValueError(f"Error o respuesta truncada de ArcGIS en {url}")
    return cuerpo, datos


def mop(http):
    url = MOP + "?f=pjson"
    cuerpo, datos = arcgis(http, url)
    campos = ("id", "name", "type", "currentVersion", "copyrightText",
              "geometryType", "maxRecordCount", "extent", "supportedQueryFormats",
              "capabilities", "supportsAdvancedQueries", "supportsStatistics")
    proyeccion = {k: datos[k] for k in campos}
    proyeccion["fields"] = {f["name"]: f["type"] for f in datos["fields"]}
    proyeccion["declaraciones_en_description"] = [
        fragmento for fragmento in (
            "2018-11-29", "1:50.000", "345comunas", "no incluye el Territorio Antártico Chileno",
            "resolución exenta 183 de DIFROL", "deben ser revisados y validados",
        ) if fragmento in datos["description"]
    ]
    salida = {"metadatos": evidencia(url, cuerpo, proyeccion)}
    consultas = {
        "providencia": {
            "where": "CUT_COM = '13123'", "outFields": "CUT_REG,CUT_PROV,CUT_COM,COMUNA,OBJECTID",
            "returnGeometry": "true", "outSR": 4326, "maxAllowableOffset": 0.001,
            "geometryPrecision": 5,
        },
        "conteo_capa": {"where": "1=1", "returnCountOnly": "true", "returnGeometry": "false"},
        "pares_australes": {
            "where": "CUT_COM IN ('12201','12202')", "outFields": "CUT_COM,COMUNA,OBJECTID",
            "returnGeometry": "false",
        },
    }
    for nombre, parametros in consultas.items():
        url = MOP + "/query?" + urlencode({**parametros, "f": "json"})
        cuerpo, datos = arcgis(http, url)
        if nombre == "providencia":
            if len(datos["features"]) != 1:
                raise ValueError("MOP: se esperaba un solo polígono de Providencia")
            (registro,) = datos["features"]
            atributos = registro["attributes"]
            anillos = registro["geometry"]["rings"]
            if atributos["CUT_COM"] != "13123" or not anillos:
                raise ValueError("MOP: no se obtuvo geometría para CUT 13123")
            proyeccion = {
                "atributos": atributos, "geometryType": datos["geometryType"],
                "spatialReference": datos["spatialReference"],
                "puntos_por_anillo": [len(a) for a in anillos],
                "anillos_cerrados": [len(a) >= 4 and a[0] == a[-1] for a in anillos],
            }
        elif nombre == "conteo_capa":
            proyeccion = {"count": datos["count"]}
        else:
            proyeccion = {"atributos": [f["attributes"] for f in datos["features"]]}
        salida[nombre] = evidencia(url, cuerpo, proyeccion)
    return salida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fuente", choices=("sinim", "mop"))
    args = parser.parse_args()
    http = MuestraHTTP()
    try:
        if args.fuente == "sinim":
            with Path(__file__).with_name("padron.csv").open(encoding="utf-8", newline="") as entrada:
                resultado = sinim(http, list(csv.DictReader(entrada)))
        else:
            resultado = mop(http)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"Consulta detenida: {error.stderr.decode().strip()}\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
