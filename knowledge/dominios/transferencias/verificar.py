"""Comprueba la integridad local y, opcionalmente, el origen de los PDF."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

BASE = Path(__file__).resolve().parent
AGENTE = "Corrupedia"
MAX_PDF = 40 * 1024 * 1024
MAX_ROBOTS = 512 * 1024
FAMILIA = "transferencias_instrumentos"


class SinRedirecciones(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def leer_json(nombre):
    return json.loads((BASE / nombre).read_text(encoding="utf-8"))


def sha256(datos):
    return hashlib.sha256(datos).hexdigest()


def huella_proyeccion(proyeccion):
    canon = json.dumps(proyeccion, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(canon.encode("utf-8"))


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def obtener(url, maximo):
    """Un GET sin credenciales, redirecciones ni reintentos; cuerpo en memoria."""
    peticion = Request(url, headers={"User-Agent": AGENTE, "Accept-Encoding": "identity"})
    with build_opener(SinRedirecciones).open(peticion, timeout=15) as respuesta:
        exigir(respuesta.status == 200, f"HTTP {respuesta.status}")
        exigir(respuesta.headers.get("Content-Encoding", "identity") == "identity",
               "El servidor aplicó codificación al cuerpo")
        datos = respuesta.read(maximo + 1)
        exigir(len(datos) <= maximo, "El cuerpo supera el límite")
        longitud = respuesta.headers.get("Content-Length")
        exigir(longitud is None or len(datos) == int(longitud), "Cuerpo incompleto")
        return datos


def descargar(url):
    url = urldefrag(url).url
    partes = urlsplit(url)
    exigir(partes.scheme == "https" and not partes.username and not partes.password,
           "Se requiere una URL pública HTTPS")
    robots_url = f"{partes.scheme}://{partes.netloc}/robots.txt"
    try:
        reglas = obtener(robots_url, MAX_ROBOTS).decode("utf-8-sig")
    except HTTPError as error:
        if error.code != 404:
            raise ValueError(f"robots.txt HTTP {error.code}. Consulta detenida") from None
        estado_robots = 404
    else:
        exigir(not reglas.lstrip().startswith("<"), "robots.txt devolvió HTML")
        robots = RobotFileParser(robots_url)
        robots.parse(reglas.splitlines())
        exigir(robots.can_fetch(AGENTE, url), "robots.txt excluye la ruta. Consulta detenida")
        estado_robots = 200
    try:
        return estado_robots, obtener(url, MAX_PDF)
    except HTTPError as error:
        raise ValueError(f"robots.txt HTTP {estado_robots}, PDF HTTP {error.code}. Consulta detenida") from None


def extraer(datos, modos):
    exigir(datos.startswith(b"%PDF-"), "El cuerpo no tiene cabecera PDF")
    resultado = subprocess.run(
        ["swift", str(BASE / "extraer_pdf.swift"), *modos],
        input=datos, capture_output=True, timeout=45, check=False
    )
    exigir(resultado.returncode == 0, "Falló la extracción con Swift, PDFKit y Vision")
    return json.loads(resultado.stdout)


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(letra for letra in texto if not unicodedata.combining(letra))


MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
RUTA_EVIDENCIA = "knowledge/dominios/transferencias/proyecciones.json"
RE_SHA256 = re.compile(r"[0-9a-f]{64}")


def valor(proyeccion, campo):
    for parte in campo.split("."):
        proyeccion = proyeccion[int(parte)] if isinstance(proyeccion, list) else proyeccion[parte]
    return proyeccion


def convertir(captura, tipo):
    if tipo == "entero":
        return int(captura.replace(".", ""))
    if tipo == "miles_clp":
        return int(captura.replace(".", "")) * 1000
    if tipo == "numero_acto":
        return str(int(captura))
    if tipo == "fecha":
        dia, mes, anio = re.fullmatch(
            r"(\d(?: ?\d)?)(?:[./-]|(?: de)? +)([a-z]+|\d{2})(?:[./-]|(?: de)? +)(\d{4})", captura
        ).groups()
        mes = int(mes) if mes.isdecimal() else MESES.index(mes[:3]) + 1
        return date(int(anio), mes, int(dia.replace(" ", ""))).isoformat()
    if tipo == "comuna":
        return "municipalidad de " + captura
    if tipo == "informe":
        return captura.replace(".", "")
    if tipo == "imputacion":
        return "-".join(re.findall(r"\d+", captura))
    if tipo == "sin_dato":
        exigir(captura in {"no disponible", "no registrado"}, "Marcador de ausencia inesperado")
        return None
    if tipo == "seremi":
        return captura.replace("secretaria regional ministerial", "seremi").replace(
            "region de", "de"
        ).replace("'", "’")
    exigir(tipo == "texto", "Conversión desconocida")
    return captura


def local():
    filas_fuentes = leer_json("fuentes.json")
    fuentes = {f["id"]: f for f in filas_fuentes}
    proyecciones = leer_json("proyecciones.json")
    control = leer_json("verificacion.json")
    huellas, pdfs = control["sha256_proyecciones"], control["pdf"]
    exigir(len(filas_fuentes) == len(fuentes), "Fuentes duplicadas")
    exigir(set(huellas) == set(proyecciones) <= fuentes.keys(), "Fuentes y proyecciones inconsistentes")
    exigir(set(pdfs) <= proyecciones.keys(), "PDF sin proyección")
    for fuente, proyeccion in proyecciones.items():
        exigir(huella_proyeccion(proyeccion) == huellas[fuente], f"{fuente}: huella de proyección incorrecta")
        exigir(fuentes[fuente]["evidencia"] == RUTA_EVIDENCIA, f"{fuente}: referencia de proyección incorrecta")
    for fuente, fila in fuentes.items():
        original = pdfs.get(fuente)
        exigir(fila["huella"] == (original["sha256"] if original else ""),
               f"{fuente}: huella de origen inconsistente")
        if fila["estado"] == "muestra reproducida":
            exigir(original and original["selectores"], f"{fuente}: muestra reproducida sin original ni selector")
        if original:
            exigir(fila["formato"] == "PDF" and RE_SHA256.fullmatch(original["sha256"]),
                   f"{fuente}: huella PDF inválida")
            exigir(urldefrag(fila["endpoint"]).url == original["url"],
                   f"{fuente}: cambió la ruta del original")
            exigir(0 < original["bytes"] <= MAX_PDF and original["paginas"] > 0,
                   f"{fuente}: tamaño o número de páginas inválido")
            for selector in original["selectores"]:
                exigir(1 <= selector["pagina"] <= original["paginas"] and
                       selector["modo"] in {"texto", "ocr", "ocr_filas"},
                       f"{fuente}: página o modo inválido")
                exigir(re.compile(selector["patron"]).groups == len(selector["campos"]) > 0,
                       f"{fuente}: patrón sin correspondencia con los campos")
                for campo, _ in selector["campos"]:
                    valor(proyecciones[fuente], campo)

    with (BASE / "muestras.csv").open(encoding="utf-8", newline="") as entrada:
        muestras = list(csv.DictReader(entrada))
    instrumentos = {f["id"] for f in filas_fuentes if f["familia"] == FAMILIA}
    exigir({r["fuente"] for r in muestras} == instrumentos and len(muestras) == len(instrumentos),
           "Falta un instrumento o hay duplicados o fuentes de otra familia")
    for fila in muestras:
        id_ = fila["fuente"]
        fuente, proyeccion = fuentes[id_], proyecciones[id_]
        exigir(fila["familia"] == FAMILIA and fila["estado"] == fuente["estado"] and
               fila["evidencia"] == fuente["evidencia"] and fila["cut"] == fuente["cut"] and
               re.fullmatch(r"\d{5}", fila["cut"]), f"{id_}: muestra incompatible con la fuente")
        loc = fila["localizador"]
        exigir(f"Emisor: {proyeccion['otorgante']}." in loc and
               f"Receptor: {proyeccion['receptor']}." in loc and re.search(r"\bp{1,2}\. \d+", loc),
               f"{id_}: faltan roles o páginas")
    exigir(sha256((BASE / "muestras.csv").read_bytes()) == control["sha256_muestras"],
           "Huella de muestras.csv incorrecta")
    return fuentes, proyecciones, pdfs, muestras


def cotejar(id_, datos, original, proyeccion):
    exigir(len(datos) == original["bytes"], f"{id_}: cambió el tamaño del PDF")
    exigir(sha256(datos) == original["sha256"], f"{id_}: cambió el SHA-256 del PDF")
    selectores = original["selectores"]
    modos = sorted({f"{s['pagina']}:{s['modo']}" for s in selectores})
    resultado = extraer(datos, modos)
    exigir(resultado["paginas"] == original["paginas"], f"{id_}: cambió el número de páginas")
    for selector in selectores:
        pagina, modo = selector["pagina"], selector["modo"]
        texto = normalizar(resultado["texto"][f"{pagina}:{modo}"])
        texto = " ".join(texto.split())
        capturas = list(re.finditer(selector["patron"], texto))
        campos = ", ".join(campo for campo, _ in selector["campos"])
        contexto = f"{id_}, p. {pagina} ({modo}), {campos}"
        exigir(len(capturas) == 1, f"{contexto}: selector ausente o ambiguo")
        for captura, (campo, tipo) in zip(capturas[0].groups(), selector["campos"]):
            esperado = valor(proyeccion, campo)
            if isinstance(esperado, str):
                esperado = normalizar(esperado)
            exigir(convertir(captura, tipo) == esperado, f"{contexto}: valor distinto en {campo}")
        print(f"{contexto}: conforme")


def abrir_cache(directorio, fuente):
    with (directorio / f"{fuente}.pdf").open("rb") as archivo:
        datos = archivo.read(MAX_PDF + 1)
    exigir(len(datos) <= MAX_PDF, f"{fuente}: la caché supera el límite")
    return datos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    origen = parser.add_mutually_exclusive_group()
    origen.add_argument("--cache", type=Path, metavar="DIRECTORIO")
    origen.add_argument("--descargar", action="store_true")
    parser.add_argument("--fuente", metavar="ID")
    args = parser.parse_args()
    if args.descargar and not args.fuente:
        parser.error("--descargar exige --fuente ID")
    if args.fuente and not (args.descargar or args.cache):
        parser.error("--fuente exige --cache o --descargar")

    fuentes, proyecciones, pdfs, muestras = local()
    print(f"Integridad local: {len(proyecciones)} proyecciones, {len(muestras)} instrumentos, "
          f"{len(pdfs)} huellas de PDF declaradas. Este control local solo comprueba la coherencia de los archivos.")
    if not (args.cache or args.descargar):
        return
    elegir = [args.fuente] if args.fuente else sorted(pdfs)
    for id_ in elegir:
        exigir(id_ in pdfs, f"{id_}: sin original fijado en la receta. Consulta detenida")
        original = pdfs[id_]
        if args.descargar:
            estado, datos = descargar(original["url"])
            acceso = f"robots.txt HTTP {estado}; GET del PDF HTTP 200"
        else:
            datos = abrir_cache(args.cache, id_)
            acceso = "caché indicada"
        cotejar(id_, datos, original, proyecciones[id_])
        print(f"{id_}: {acceso}, bytes y {original['paginas']} páginas conformes; {fuentes[id_]['estado']}.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, IndexError, OSError, URLError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Verificación fallida. {error}")
