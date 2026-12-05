"""Comprueba evidencia congelada y los CSV que consume Corrupedia."""

import argparse
import csv
import io
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal

from sondear import CARPETA, REPO, OCDS, normalizar, padron

AGREGADO = "compras-territorial-agregado-2025"
FUENTE_OCDS = "compras-ocds"
PILOTO = "13123"
CAMPOS_TOTALES = ("cut", "region", "comuna", "ejercicio", "codigo_institucion",
                  "nombre_comprador", "ordenes_compra", "monto_bruto_clp", "monto_bruto_usd", "fila_csv")
CAMPOS_MUESTRA = ("cut", "familia", "estado", "fuente", "evidencia", "localizador")


def cargar(nombre):
    return json.loads((CARPETA / nombre).read_text(encoding="utf-8"))


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def totales(directorio, agregado):
    cruces = directorio["cruces"]
    territorio, sha = padron()
    asientos = {fila["cut"]: (fila["region"], fila["comuna"]) for fila in territorio
                if fila["cut"] == fila["municipio_cut"]}
    comprobar(len(asientos) == len(cruces) == 345 and len(territorio) == 346
              and {c["cut"]: (c["region"], c["comuna"]) for c in cruces} == asientos
              and directorio["sha256_padron"] == sha, "Edición del padrón distinta.")
    compatibles = [c for c in cruces if c.get("region_compatible")]
    por_nombre = {normalizar(n): c for c in compatibles for n in c["nombres_institucion"]}
    comprobar(len({c["codigo_institucion"] for c in compatibles}) == len(compatibles),
              "El directorio asigna la misma institución a varios CUT.")
    recibo = agregado["recibo"]
    comprobar(recibo["ejercicio"] == 2025 and recibo["mecanismo"] == "Todos"
              and recibo["filas_total"] == 422 and recibo["filas_proyectadas"] == len(agregado["proyeccion"]),
              "Selector o proyección del CSV oficial distinta.")
    resultados = []
    for fila, nombre, ordenes, clp, usd in agregado["proyeccion"]:
        cruce = por_nombre.get(normalizar(nombre))
        comprobar(cruce and 2 <= fila <= recibo["filas_total"] + 1
                  and all(n.isascii() and n.isdecimal() for n in (ordenes, clp, usd))
                  and int(ordenes) > 0, f"Fila de agregado no corroborada: {fila}.")
        resultados.append(dict(zip(CAMPOS_TOTALES, (
            cruce["cut"], cruce["region"], cruce["comuna"], 2025, cruce["codigo_institucion"],
            nombre, ordenes, clp, usd, fila,
        ))))
    for campo in ("cut", "codigo_institucion", "fila_csv"):
        comprobar(len({t[campo] for t in resultados}) == len(resultados) == 330,
                  f"Cobertura, unicidad o clave {campo} distinta de lo observado.")
    return sorted(resultados, key=lambda t: t["cut"])


def adjudicaciones(directorio):
    por_cut = {c["cut"]: c for c in directorio["cruces"]}
    elegidas = {}
    consultados = set()
    for ruta in sorted(CARPETA.glob("lote-*.jsonl")):
        with ruta.with_suffix(".csv").open(newline="", encoding="utf-8") as entrada:
            lote = list(csv.DictReader(entrada))
        filas = [json.loads(linea) for linea in ruta.read_text(encoding="utf-8").splitlines()]
        comprobar(len(lote) == len(filas), f"Lote incompleto: {ruta.name}.")
        for ficha, evidencia in zip(lote, filas):
            cut, codigo = ficha["cut"], ficha["codigo"]
            recibo = evidencia["recibo"]
            comprobar(all(evidencia[k] == v for k, v in ficha.items()) and codigo not in consultados
                      and recibo["url"] == OCDS + codigo and recibo["http"] == 200
                      and evidencia["directorio_sha256_http"] == directorio["recibo"]["sha256_http"]
                      and cut in por_cut and cut != PILOTO, f"Identificadores de origen incorrectos: {codigo}.")
            consultados.add(codigo)
            if evidencia["cruce"] != "corroborado":
                continue
            cruce, registro = por_cut[cut], evidencia["proyeccion"]
            comprobar(evidencia["institucion_codigo"] == cruce["codigo_institucion"]
                      and registro["ocid"] == "ocds-70d2nz-" + codigo
                      and registro["comprador_id"] == "CL-MP-" + registro["unidad_codigo"]
                      and normalizar(registro["institucion_en_nombre_comprador"]) in
                      {normalizar(n) for n in cruce["nombres_institucion"]},
                      f"Enlace del comprador incorrecto: {codigo}.")
            fecha = datetime.fromisoformat(registro["licitacion_publicacion"].replace("Z", "+00:00"))
            if fecha.year != 2026 or cut in elegidas:
                continue
            activas = [a for a in registro["adjudicaciones"] if a.get("status") == "active"
                       and a.get("date", "").startswith("2026-") and a.get("id")
                       and a.get("moneda") == "CLP" and Decimal(a.get("valor", "0")) > 0]
            if activas:
                elegidas[cut] = (ruta, evidencia, fecha.date().isoformat(), activas)
    comprobar(len(consultados) == 29 and len(elegidas) == 17
              and len({cut[:2] for cut in elegidas}) == 16, "Cobertura OCDS distinta de la observada.")
    return elegidas


def muestras(totales, casos):
    for total in totales:
        cut = total["cut"]
        if cut == PILOTO:
            continue
        localizador = (f'Ejercicio 2025 · fila CSV {total["fila_csv"]} · institución '
                       f'{total["codigo_institucion"]} en directorio · {total["ordenes_compra"]} OC')
        yield dict(zip(CAMPOS_MUESTRA, (cut, "compras", "muestra reproducida", AGREGADO,
                   (CARPETA / "agregado-2025.json").relative_to(REPO).as_posix(), localizador)))
    for cut, (ruta, caso, fecha, activas) in casos.items():
        reg = caso["proyeccion"]
        ids = ", ".join(a["id"] for a in activas)
        localizador = (f'Ejercicio 2026 · OCDS {caso["codigo"]} · publicado {fecha} · institución '
                       f'{caso["institucion_codigo"]} · unidad {reg["comprador_id"]} · adjudicaciones activas {ids}')
        yield dict(zip(CAMPOS_MUESTRA, (cut, "compras", "muestra reproducida", FUENTE_OCDS,
                   ruta.relative_to(REPO).as_posix(), localizador)))


def comprobar_fuentes(directorio, agregado, filas):
    observaciones = cargar("observaciones.json")
    panel = observaciones["portal"]
    recibo = agregado["recibo"]
    comprobar(panel["resultados_tabla"] == recibo["filas_total"]
              and panel["actualizacion_visible"] == recibo["actualizacion_visible"], "Cotejo de interfaz distinto.")
    por_nombre = {r["nombre_comprador"]: r for r in filas}
    for cotejo in panel["cotejo_tabla"]:
        fila = por_nombre[cotejo["nombre"]]
        comprobar(int(fila["ordenes_compra"]) == cotejo["ordenes"]
                  and int(fila["monto_bruto_clp"]) == cotejo["monto_clp"], "Tabla visible y CSV distintos.")
    propias = cargar("fuentes.json")
    base = json.loads((CARPETA.parent / "fuentes.json").read_text(encoding="utf-8"))
    ids = {f["id"] for f in propias + base}
    comprobar(len(ids) == len(propias) + len(base) and FUENTE_OCDS in ids,
              "ID de fuente repetido o referencia OCDS ausente.")
    huellas = {
        "compras-territorial-directorio": directorio["recibo"]["sha256_http"],
        AGREGADO: recibo["sha256_csv_original"],
        "compras-territorial-estadisticas-2025": observaciones["informe_2025"]["sha256_http"],
    }
    comprobar({f["id"]: f["huella"] for f in propias} == huellas, "Huella inconsistente en catálogo.")
    for fuente in propias:
        comprobar((REPO / fuente["evidencia"]).is_file(), "Ruta de fuente ausente.")


def csv_congelado(nombre, campos, filas, escribir):
    salida = io.StringIO()
    writer = csv.DictWriter(salida, fieldnames=campos, lineterminator="\n")
    writer.writeheader()
    writer.writerows(filas)
    ruta = CARPETA / nombre
    if escribir:
        ruta.write_bytes(salida.getvalue().encode("utf-8"))
    comprobar(ruta.read_bytes() == salida.getvalue().encode("utf-8"), f"Derivado distinto: {nombre}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true", help="Regenera los dos CSV de este carril.")
    args = parser.parse_args()
    directorio = cargar("directorio.json")
    agregado = cargar("agregado-2025.json")
    filas = totales(directorio, agregado)
    casos = adjudicaciones(directorio)
    comprobar_fuentes(directorio, agregado, filas)
    pruebas = sorted(muestras(filas, casos), key=lambda r: (r["cut"], r["fuente"]))
    csv_congelado("totales-2025.csv", CAMPOS_TOTALES, filas, args.escribir)
    csv_congelado("muestras.csv", CAMPOS_MUESTRA, pruebas, args.escribir)
    print(f'{len(filas)} agregados 2025 · {len(casos)} CUT con adjudicación 2026 · '
          f'{len(Counter(c[:2] for c in casos))} regiones · {len(pruebas)} observaciones para cobertura')


if __name__ == "__main__":
    main()
