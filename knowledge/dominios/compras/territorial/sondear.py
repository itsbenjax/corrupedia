"""Proyecta el directorio oficial o registros OCDS individuales previamente identificados."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

CARPETA = Path(__file__).resolve().parent
REPO = CARPETA.parents[3]
DIRECTORIO = "https://transparenciachc.blob.core.windows.net/oc-da/Instituciones_compradoras.zip"
OCDS = "https://api.mercadopublico.cl/APISOCDS/ocds/record/"
MIEMBRO = "Instituciones_compradoras.csv"
SECTOR = "MUNICIPALIDADES"
PAUSA = 3
ULTIMA = {}
CODIGO = re.compile(r"[0-9]+-[0-9]+-[A-Z0-9]{2}[0-9]{2}")
NOMBRE_MUNICIPAL = re.compile(r"(?:(?:I|ILUSTRE) )?MUNICIPALIDAD (?:DE )?(.+)")

# Variantes del directorio. Exigen una fuente adicional antes de asignar el CUT.
ALIAS = {
    "04105": "I MUNICIPALIDAD PAIHUANO",
    "04302": "ILUSTRE MINICIPALIDAD DE COMBARBALA",
    "04303": "I MUNICIPALIDAD DE MONTEPATRIA",
    "05502": "I MUNICIPALIDAD DE LA CALERA",
    "05703": "I MUNICIPALIDAD DE LLAY LLAY",
    "06204": "I MUNICIPALIDAD DE MARCHIGUE",
    "08206": "I MUNICIPALIDAD DE LOS ALAMOS DEPTO COMUNAL",
    "11203": "I MUNICIPALIDAD DE LAS GUAITECAS",
    "12402": "ILUSTRE MUNICIPALIDAD DE TORRES DEL PAIN",
    "13105": "I MUNICIPALIDAD DE LA COMUNA DE EL BOSQUE",
    "13303": "I MUNICIPALIDAD DE TIL TIL",
    "16207": "I MUNICIPALIDAD DE TREHUACO",
}
REGIONES = (
    "Tarapacá", "Antofagasta", "Atacama", "Coquimbo", "Valparaíso",
    "Lib. Gral. Bdo. O'Higgins", "Maule", "Bío-Bío", "Araucanía",
    "Los Lagos", "Aysén", "Magallanes y Antártica", "Metropolitana",
    "Los Ríos", "Arica y Parinacota", "Ñuble",
)


class ExcedeTamano(Exception):
    def __init__(self, recibo):
        self.recibo = recibo


class SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


ABRIR = urllib.request.build_opener(SinRedireccion()).open


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def emitir(objeto):
    return json.dumps(objeto, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def normalizar(texto):
    descompuesto = unicodedata.normalize("NFD", texto.upper())
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return " ".join(re.findall(r"[A-Z0-9]+", sin_tildes))


def extraer(url, maximo):
    host = urlsplit(url).hostname
    time.sleep(max(0, PAUSA - (time.monotonic() - ULTIMA.get(host, 0))))
    ULTIMA[host] = time.monotonic()
    with ABRIR(url, timeout=20) as respuesta:
        tipo = respuesta.headers.get_content_type()
        if tipo == "text/html":
            raise ValueError(f"HTML inesperado o desafío en {host}. Detener el destino.")
        recibo = {
            "url": url,
            "http": respuesta.status,
            "consulta_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "tipo": tipo,
        }
        contenido = respuesta.headers.get("Content-Length")
        if contenido and contenido.isdecimal() and int(contenido) > maximo:
            raise ExcedeTamano({**recibo, "bytes_declarados": int(contenido), "limite_bytes": maximo})
        datos = respuesta.read(maximo + 1)
        if len(datos) > maximo:
            raise ExcedeTamano({**recibo, "bytes_leidos": len(datos), "limite_bytes": maximo})
        recibo.update(bytes=len(datos), sha256_http=huella(datos))
        for encabezado in ("Last-Modified", "ETag"):
            if respuesta.headers.get(encabezado):
                recibo[encabezado] = respuesta.headers[encabezado]
        return datos, recibo


def padron():
    path = REPO / "knowledge/territorio/padrones/padron.csv"
    datos = path.read_bytes()
    return list(csv.DictReader(io.StringIO(datos.decode("utf-8")))), huella(datos)


def proyectar_directorio(datos):
    with zipfile.ZipFile(io.BytesIO(datos)) as zip_:
        if zip_.namelist() != [MIEMBRO] or zip_.getinfo(MIEMBRO).file_size > 2_000_000:
            raise ValueError("Contenido inesperado en el directorio.")
        with io.TextIOWrapper(zip_.open(MIEMBRO), encoding="utf-8-sig") as miembro:
            filas = list(csv.DictReader(miembro, delimiter=";"))
    nombres = defaultdict(set)
    candidatos = defaultdict(set)
    instituciones_unidad = defaultdict(set)
    regiones = defaultdict(set)
    unidades = defaultdict(set)
    for fila in filas:
        nombre = fila["Institución"].strip()
        codigo = fila["Codigo Institución"].strip()
        unidad = fila["Código Unidad de Compra"].strip()
        if not codigo.isdecimal():
            continue
        if unidad.isdecimal():
            instituciones_unidad[unidad].add(codigo)
        if fila["Sector"] != SECTOR:
            continue
        base = normalizar(nombre)
        candidatos[base].add((nombre, codigo))
        regiones[codigo].add(fila["Región Unidad de Compra"].strip())
        coincidencia = NOMBRE_MUNICIPAL.fullmatch(base)
        if coincidencia:
            nombres[coincidencia[1]].add((nombre, codigo))
            if unidad.isdecimal():
                unidades[codigo].add(unidad)
    territorio, sha_padron = padron()
    cruces = []
    for fila in territorio:
        if fila["cut"] != fila["municipio_cut"]:
            continue
        pares = sorted(nombres[normalizar(fila["comuna"])])
        ids = {codigo for _, codigo in pares}
        cruce = {campo: fila[campo] for campo in ("cut", "region", "comuna")}
        cruce["estado"] = "cruce pendiente"
        if len(ids) == 1:
            codigo = ids.pop()
            region_esperada = REGIONES[int(fila["cut"][:2]) - 1]
            cruce.update(
                estado="coincidencia nominal de directorio",
                codigo_institucion=codigo,
                nombres_institucion=[nombre for nombre, _ in pares],
                regiones_unidad=sorted(regiones[codigo]),
                cantidad_codigos_unidad=len(unidades[codigo]),
                region_compatible=region_esperada in regiones[codigo],
            )
        elif fila["cut"] in ALIAS:
            alias = ALIAS[fila["cut"]]
            cruce["candidatos"] = [
                {"nombre": nombre, "codigo_institucion": codigo, "regiones_unidad": sorted(regiones[codigo])}
                for nombre, codigo in sorted(candidatos[alias])
            ]
        cruces.append(cruce)
    codigos = [c["codigo_institucion"] for c in cruces if "codigo_institucion" in c]
    if len(codigos) != len(set(codigos)):
        raise ValueError("Una institución coincide con más de un asiento municipal.")
    return {
        "miembro": MIEMBRO,
        "filas": len(filas),
        "codigos_institucion": len({r["Codigo Institución"] for r in filas if r["Codigo Institución"].isdecimal()}),
        "sha256_padron": sha_padron,
        "cruces": cruces,
    }, {
        codigo: sorted(u for u in ids if instituciones_unidad[u] == {codigo})
        for codigo, ids in unidades.items()
    }


def limitar_registro(datos, codigo):
    paquete = json.loads(datos, parse_float=Decimal)
    if "records" not in paquete:
        estado = paquete.get("status")
        if estado in (401, 403, 429, "401", "403", "429"):
            raise ValueError(f"Servicio OCDS restringido o limitado ({estado}).")
        return {"estado": "sin registro OCDS reproducido", "estado_aplicacion": estado}
    record, = paquete["records"]
    release = record["compiledRelease"]
    licitacion = release["tender"]
    comprador = release["buyer"]
    comprador_id = comprador["id"]
    unidad = re.fullmatch(r"CL-MP-([0-9]+)", comprador_id)
    if licitacion["id"] != codigo or record["ocid"] != "ocds-70d2nz-" + codigo or not unidad:
        raise ValueError(f"Identificadores OCDS distintos de los esperados para {codigo}.")
    parte, = (p for p in release["parties"] if p["id"] == comprador_id and "buyer" in p["roles"])
    nombres = comprador["name"].split("|", 1)
    adjudicaciones = []
    for award in release.get("awards", []):
        a = {clave: award.get(clave) for clave in ("id", "status", "date")}
        if (award.get("value") or {}).get("amount") is not None:
            a["valor"] = str(award["value"]["amount"])
            a["moneda"] = award["value"].get("currency")
        adjudicaciones.append(a)
    return {
        "estado": "registro OCDS reproducido",
        "ocid": record["ocid"],
        "paquete_publicado": paquete.get("publishedDate"),
        "licencia": paquete.get("license"),
        "comprador_id": comprador_id,
        "unidad_codigo": unidad[1],
        "institucion_en_nombre_comprador": nombres[0].strip(),
        "region_comprador_ocds": parte.get("address", {}).get("region", "").strip(),
        "licitacion_estado": licitacion.get("status"),
        "licitacion_publicacion": licitacion.get("tenderPeriod", {}).get("startDate"),
        "licitacion_cierre": licitacion.get("tenderPeriod", {}).get("endDate"),
        "adjudicaciones": adjudicaciones,
        "contratos_ids": [c["id"] for c in release.get("contracts", [])],
    }


def cachear(url, carpeta, leer, maximo, renovar):
    version = "v2-" if url == DIRECTORIO else ""
    archivo = carpeta / f"{version}{huella(url.encode())}.json" if carpeta else None
    if archivo and archivo.exists() and not renovar:
        cache = json.loads(archivo.read_text(encoding="utf-8"))
        if cache["recibo"]["url"] != url:
            raise ValueError("URL distinta en caché.")
        return cache
    try:
        datos, recibo = extraer(url, maximo)
        cache = {"recibo": recibo, "proyeccion": leer(datos)}
    except ExcedeTamano as error:
        if url == DIRECTORIO:
            raise ValueError("El ZIP de directorio excede el límite.") from error
        cache = {"recibo": error.recibo, "proyeccion": {"estado": "respuesta supera límite de muestra"}}
    if archivo:
        archivo.write_text(emitir(cache), encoding="utf-8")
    return cache


def validar_cruce_ficha(registro, cruce, unidades):
    if registro["estado"] != "registro OCDS reproducido":
        return False
    if not cruce or not cruce.get("region_compatible"):
        return False
    codigo = cruce["codigo_institucion"]
    nombres = {normalizar(n) for n in cruce["nombres_institucion"]}
    unidad = registro["unidad_codigo"]
    return normalizar(registro["institucion_en_nombre_comprador"]) in nombres and unidad in unidades[codigo]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operacion", choices=("directorio", "ocds"))
    parser.add_argument("--lote", type=Path, help="CSV con cut, codigo y localizador del código conocido.")
    parser.add_argument("--cache", type=Path, help="Directorio externo con proyecciones y recibos.")
    parser.add_argument("--renovar", action="store_true", help="Actualiza la evidencia cacheada del lote.")
    args = parser.parse_args()
    if args.cache:
        if REPO == args.cache.resolve() or REPO in args.cache.resolve().parents:
            parser.error("Usa una caché fuera del repositorio.")
        args.cache.mkdir(parents=True, exist_ok=True)
    opciones_cache = (args.cache, args.renovar)
    directorio = cachear(
        DIRECTORIO,
        opciones_cache[0],
        lambda datos: dict(zip(("directorio", "unidades"), proyectar_directorio(datos))),
        200_000,
        opciones_cache[1],
    )
    if args.operacion == "directorio":
        print(emitir({"recibo": directorio["recibo"], **directorio["proyeccion"]["directorio"]}), end="")
        return
    if not args.lote:
        parser.error("ocds requiere --lote.")
    cruces = {c["cut"]: c for c in directorio["proyeccion"]["directorio"]["cruces"]}
    unidades = directorio["proyeccion"]["unidades"]
    pad, sha_padron = padron()
    if sha_padron != directorio["proyeccion"]["directorio"]["sha256_padron"]:
        parser.error("El padrón cambió desde la generación de la caché de directorio.")
    asientos = {f["cut"] for f in pad if f["cut"] == f["municipio_cut"]}
    with args.lote.open(newline="", encoding="utf-8") as archivo:
        lote = list(csv.DictReader(archivo))
    if (not 1 <= len(lote) <= 9 or len({f["codigo"] for f in lote}) != len(lote)
            or any(f["cut"] not in asientos or f["cut"] == "13123"
                   or not CODIGO.fullmatch(f["codigo"]) or not f["localizador"]
                   for f in lote)):
        parser.error("Cada lote requiere de uno a nueve códigos públicos distintos de CUT municipales, sin Providencia.")
    for ficha in lote:
        codigo = ficha["codigo"]
        cache = cachear(
            OCDS + codigo, args.cache, lambda datos: limitar_registro(datos, codigo), 250_000, args.renovar
        )
        cruce = cruces.get(ficha["cut"])
        registro = cache["proyeccion"]
        verificado = validar_cruce_ficha(registro, cruce, unidades)
        salida = {
            **ficha,
            **cache,
            "cruce": "corroborado" if verificado else "cruce pendiente",
            "institucion_codigo": cruce["codigo_institucion"] if verificado else None,
            "directorio_sha256_http": directorio["recibo"]["sha256_http"],
        }
        print(json.dumps(salida, ensure_ascii=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except (urllib.error.URLError, ValueError) as error:
        sys.exit(str(error))
