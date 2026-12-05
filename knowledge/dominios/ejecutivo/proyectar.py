"""Proyecciones públicas mínimas. Lee una sola respuesta guardada, sin red."""
import argparse
import csv
import html
import re
import sys
from urllib.parse import urljoin


def texto(etiqueta):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", etiqueta)).split())


def cplt(pagina, grupo):
    filas = []
    for bloque in re.split(r"<tr\b[^>]*>", pagina, flags=re.I)[1:]:
        celdas = re.findall(r"<td\b[^>]*>(.*?)</td>", bloque, re.S | re.I)
        if len(celdas) != 4:
            continue
        codigo, nombre, sai, ta = map(texto, celdas)
        if not re.fullmatch(r"[A-Z]{2}\d{3}", codigo):
            continue
        if grupo == "ejecutivo":
            prefijo = codigo[:2]
            if not ("AA" <= prefijo <= "AZ" or "BA" <= prefijo <= "BE"):
                continue
            if nombre.startswith(("Gobierno Regional", "Delegación Presidencial")):
                continue
        elif grupo == "gore":
            if not nombre.startswith("Gobierno Regional"):
                continue
        elif grupo == "fiscalizacion" and not (codigo.startswith("EP") or codigo in {"NR001", "NR002", "NR007", "NR008", "AX001"}):
            continue
        filas.append((codigo, nombre, str(sai == "Enlace banner Solicitar informacion").lower(),
                      str(ta == "Enlace banner TA").lower()))
    if not filas or len({fila[0] for fila in filas}) != len(filas):
        raise ValueError("Directorio vacío o con códigos duplicados")
    return [("codigo_cplt", "nombre_cplt", "banner_sai_en_portal", "banner_ta_en_portal"), *sorted(filas)]


def grupos_dipres(pagina, nivel):
    bloque = pagina.split(f'id="ley_{nivel}"', 1)[1]
    if nivel == "partida":
        bloque = bloque.split('id="ley_capitulo"', 1)[0]
    patron = r'<h3 class="[^"]*\bpvid-(\d+)\b[^"]*"><a[^>]*>(.*?)</a></h3>'
    return [(codigo, texto(nombre)) for codigo, nombre in re.findall(patron, bloque, re.S)]


def ministerios(pagina):
    filas = [(pvid, nombre) for pvid, nombre in grupos_dipres(pagina, "partida")
             if nombre.startswith("Ministerio ") and nombre != "Ministerio Público"]
    if not filas or len({pvid for pvid, _ in filas}) != len(filas):
        raise ValueError("Grupos ministeriales vacíos o duplicados")
    return [("id_grupo_dipres_2026", "nombre_dipres"), *filas]


def gore_dipres(pagina):
    filas = [(pvid, nombre) for pvid, nombre in grupos_dipres(pagina, "programa")
             if nombre.startswith("Gobierno Regional Región")]
    if len(filas) != 16 or len({pvid for pvid, _ in filas}) != 16:
        raise ValueError("La página ya no expone 16 grupos GORE")
    return [("id_grupo_dipres_2026", "nombre_dipres"), *filas]


def ejecucion(porcion, cierre):
    lineas = porcion.splitlines()
    filas = list(csv.reader(lineas[:-1], delimiter=";"))
    encabezado = filas[0]
    claves = {("5", "", ""), ("21", "", ""), ("24", "9", "701")}
    muestra = []
    for fila in filas[1:]:
        if len(fila) != len(encabezado) or fila[6] != "P":
            continue
        llave = [campo.lstrip("0") for campo in fila[:6]]
        if llave[:3] == ["1", "1", "1"] and tuple(llave[3:]) in claves:
            muestra.append(fila)
    if len(muestra) != len(claves) or not encabezado[-1].endswith(cierre):
        raise ValueError("Cambió el encabezado o faltan filas de 01-01-01")
    return [encabezado, *muestra]


def tribunales(pagina):
    rutas = {
        "/tribunales/corte-suprema", "/tribunales/corte-de-apelaciones",
        "/tribunales/tribunales-de-primera-instancia", "/tribunales/tribunales-ambientales",
        "/post/dotacion-cmarcial-ejercito-faerea-carabineros", "/post/dotacion-corte-marcial-armada",
    }
    base = "https://www.pjud.cl/"
    filas = sorted({(urljoin(base, ruta), texto(nombre))
                    for ruta, nombre in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', pagina, re.S)
                    if ruta in rutas})
    if len(filas) != len(rutas):
        raise ValueError("Cambió el índice de Tribunales del País")
    return [("url_pjud", "nombre_pjud"), *filas]


def apelaciones(pagina):
    bloque = re.search(r'<select[^>]*id="jurisdiccion-code"[^>]*>(.*?)</select>', pagina, re.S)[1]
    opciones = re.findall(r'<option value="(\d+)">(.*?)</option>', bloque)
    filas = [(codigo, texto(nombre)) for codigo, nombre in opciones]
    if len(filas) != 17 or len({r[0] for r in filas}) != 17:
        raise ValueError("Cambió el selector de las 17 jurisdicciones")
    return [("codigo_jurisdiccion_pjud", "etiqueta_pjud"), *filas]


def empresas_hacienda(pagina):
    patron = r'<a href="(/informacion-por-empresa\?id=(\d+))">\s*<div class="isoLogo">.*?<span>(.*?)</span>'
    filas = sorted([(codigo, texto(nombre), urljoin("https://empresasestatales.gob.cl/", ruta))
                    for ruta, codigo, nombre in re.findall(patron, pagina, re.S)],
                   key=lambda fila: int(fila[0]))
    if len(filas) != 28 or len({r[0] for r in filas}) != 28:
        raise ValueError("Cambió el listado de 28 empresas de Hacienda")
    return [("id_hacienda", "nombre_hacienda", "url_hacienda"), *filas]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selector", choices=("cplt-todos", "cplt-ejecutivo", "cplt-gore", "cplt-fiscalizacion",
                                            "ministerios", "gore-dipres", "ejecucion-octubre", "ejecucion-diciembre",
                                            "tribunales",
                                            "apelaciones", "empresas-hacienda"))
    args = parser.parse_args()
    raw = sys.stdin.buffer.read()
    if args.selector.startswith("cplt-"):
        filas = cplt(raw.decode("cp1252"), args.selector.removeprefix("cplt-"))
    elif args.selector.startswith("ejecucion-"):
        cierre = {"ejecucion-octubre": "a Octubre", "ejecucion-diciembre": "a Cuarto Trimestre"}
        filas = ejecucion(raw.decode("cp1252"), cierre[args.selector])
    else:
        selector = {"ministerios": ministerios, "gore-dipres": gore_dipres, "tribunales": tribunales,
                    "apelaciones": apelaciones, "empresas-hacienda": empresas_hacienda}
        filas = selector[args.selector](raw.decode("utf-8"))
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    csv.writer(sys.stdout, lineterminator="\n").writerows(filas)


if __name__ == "__main__":
    main()
