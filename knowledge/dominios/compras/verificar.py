"""Verifica los casos de Providencia y, opcionalmente, sus muestras públicas en caché."""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from copy import deepcopy
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

COMPRAS = Path(__file__).resolve().parent
GASTO = COMPRAS.parent / "gasto"

ESTADOS_CASOS = {
    "2490-68-LR26": "contrato aprobado",
    "2490-54-LE26": "readjudicada por acto municipal",
    "2490-38-LE20": "término anticipado y finiquito aprobado",
    "2490-100-LP26": "publicada con cierre de ofertas transcurrido y adjudicación no verificada",
    "2490-109-LP26": "publicada con fecha de cierre programado transcurrida y adjudicación no verificada",
    "2460-7-LE25": "adjudicada, OC registra recepción conforme",
}
TIPOS_HITO = {
    "llamado", "certificado disponibilidad presupuestaria", "aprobación concejo",
    "decreto adjudicación", "adjudicación plataforma", "contrato", "aprobación contrato",
    "adjudicación dejada sin efecto", "registro plataforma de adjudicación original",
    "revocación de adjudicación previa y readjudicación por desistimiento", "adjudicación",
    "término anticipado ordenado", "modificación de inspección", "finiquito", "aprobación finiquito",
    "aprobación modificación", "publicación", "cierre", "cierre programado", "adjudicación programada",
}


def cargar(archivo):
    return json.loads(archivo.read_text(encoding="utf-8"))


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def indexar(filas, clave):
    indice = {fila[clave]: fila for fila in filas}
    comprobar(len(indice) == len(filas), f"Clave duplicada: {clave}.")
    return indice


def revisar_campos(objeto, obligatorios, contexto, opcionales=()):
    obligatorios = set(obligatorios.split())
    faltantes = obligatorios - objeto.keys()
    adicionales = objeto.keys() - obligatorios - set(opcionales)
    comprobar(not faltantes and not adicionales,
              f"{contexto}: faltan {sorted(faltantes)}; sobran {sorted(adicionales)}.")


def revisar_referencias(objeto, fuentes):
    if isinstance(objeto, list):
        for valor in objeto:
            revisar_referencias(valor, fuentes)
    if isinstance(objeto, dict):
        if "fuente" in objeto:
            comprobar(objeto["fuente"] in fuentes, f"Fuente desconocida: {objeto['fuente']}")
            comprobar(objeto.get("selector"), f"Falta el selector de {objeto['fuente']}")
        for valor in objeto.values():
            revisar_referencias(valor, fuentes)


def revisar_alcance(codigo, caso):
    alcance = caso["alcance_busqueda_pago"]
    revisar_campos(alcance, "al periodos_libro_diario resultado siguiente_comprobacion",
                   f"Alcance de búsqueda de {codigo}")
    corte = alcance["al"]
    date.fromisoformat(corte)
    comprobar(corte == caso["fecha_consulta"], f"Corte de búsqueda distinto al del caso {codigo}.")
    periodos = alcance["periodos_libro_diario"]
    comprobar(isinstance(periodos, list) and
              all(isinstance(p, str) and re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", p)
                  and p <= corte[:7] for p in periodos) and len(periodos) == len(set(periodos)),
              f"Períodos de libro diario inválidos para {codigo}.")
    for campo in ("resultado", "siguiente_comprobacion"):
        comprobar(isinstance(alcance[campo], str) and alcance[campo].strip(),
                  f"Falta {campo} en el alcance de {codigo}.")


def revisar_casos(casos, gasto, ocds):
    comprobar(casos.keys() == ESTADOS_CASOS.keys() == ocds.keys(),
              "Los casos y muestras OCDS deben contener los seis códigos del piloto.")
    for codigo, caso in casos.items():
        revisar_campos(caso, "id cut organismo codigo_licitacion objeto fecha_consulta estado proveedor "
                       "evidencia_estado hitos importes ordenes estado_pago total_pagado devengado pagos "
                       "organo_comprador sistema alcance_busqueda_pago", codigo,
                       ("lineas", "contrato", "contrato_ocds", "evidencia_busqueda_pago"))
        comprobar(caso["cut"] == "13123" and caso["id"] == f"13123:{codigo}",
                  f"CUT o ID incorrecto para {codigo}.")
        comprobar(caso["estado"] == ESTADOS_CASOS[codigo], f"Estado del expediente no respaldado para {codigo}.")
        comprobar(caso["organo_comprador"] == ocds[codigo]["comprador_id"], f"Comprador distinto de OCDS para {codigo}.")
        comprobar(caso["estado_pago"] == "Pago no verificado", f"Estado de pago incorrecto para {codigo}.")
        comprobar(caso["total_pagado"] is None and caso["pagos"] == [], f"Pago no sustentado para {codigo}.")
        comprobar(caso["devengado"] is None, f"Devengo sin respaldo para {codigo}.")
        revisar_alcance(codigo, caso)
        for hito in caso["hitos"]:
            revisar_campos(hito, "tipo id fecha evidencia", f"Hito de {codigo}", ("fecha_efecto", "proveedor"))
            comprobar(hito["tipo"] in TIPOS_HITO, f"Tipo de hito no respaldado para {codigo}.")
            date.fromisoformat(hito["fecha"])
        for monto in caso["importes"]:
            revisar_campos(monto, "importe moneda iva tipo evidencia", f"Importe de {codigo}")
            tipo = monto["tipo"].casefold()
            comprobar("estimad" not in tipo and "referencia de la oferta" not in tipo,
                      f"Estimación con visibilidad restringida en {codigo}.")
        for linea in caso.get("lineas", []):
            revisar_campos(linea, "item_ocds cantidad_portal unidad_portal cantidad_ejecutada", f"Línea de {codigo}",
                           ("item", "cantidad_contratada", "unidad", "importe_acreditado_de_ejecucion",
                            "monto", "evidencia"))
            comprobar(linea["cantidad_ejecutada"] is None and linea.get("importe_acreditado_de_ejecucion") is None,
                      f"Ejecución sin respaldo para {codigo}.")

    arbol = casos["2490-68-LR26"]
    a, b = arbol["lineas"]
    comprobar((a["cantidad_contratada"], a["unidad"]) == (583, "árbol"), "Cantidad física del ítem A.")
    comprobar(b["monto"]["tipo"] == "tope presupuestario contingente", "El ítem B debe conservar su tope.")
    oc_a, oc_b = arbol["ordenes"]
    for item, orden in zip((a, b), (oc_a, oc_b)):
        total = Decimal(orden["total"])
        comprobar(Decimal(orden["neto"]) + Decimal(orden["impuestos"]) == total, f"Neto e IVA de {orden['id']}.")
        comprobar(total.quantize(Decimal("1"), rounding=ROUND_HALF_UP) == item["monto"]["importe"],
                  f"Conciliación contractual por línea {item['item']}.")
        comprobar((orden["cantidad"], orden["unidad"]) == (1, "Global"), f"Unidad de portal para {orden['id']}.")
    comprobar(sum(Decimal(oc["neto"]) for oc in arbol["ordenes"]) == 277961775, "Total neto de adjudicación.")
    comprobar(sum(i["monto"]["importe"] for i in (a, b)) == 330774513, "Total del contrato con IVA.")
    comprobar(casos["2490-54-LE26"]["proveedor"] == "Auro Servicios Gastronómicos SpA", "Readjudicación vigente.")
    comprobar(casos["2490-38-LE20"]["contrato_ocds"] == "3482-78-CL22", "Concesión anterior identificada.")
    comprobar(casos["2460-7-LE25"]["ordenes"][0]["estado"] == "Recepcion Conforme", "Recepción de OC de ferias.")
    revisar_gasto(gasto, casos, arbol)


def revisar_gasto(gasto, casos, arbol):
    por_id = indexar(gasto["casos"], "id")
    ids = {caso["id"] for caso in casos.values()}
    comprobar({arbol["id"], "13123:2490-100-LP26", "13123:2490-38-LE20", "13123:2460-7-LE25"} <= por_id.keys(),
              "Faltan casos de la muestra de gasto.")
    for id_caso, registro in por_id.items():
        revisar_campos(registro, "id estado_pago total_pagado", f"Gasto de {id_caso}",
                       ("adjudicacion", "contrato", "ordenes", "ejecutado", "referencia_historica",
                        "saldo_final", "tipo_monto", "evidencia", "oc", "devengado_del_contrato"))
        comprobar(id_caso in ids, f"Caso de gasto desconocido: {id_caso}.")
        comprobar(registro["estado_pago"] == "Pago no verificado" and registro["total_pagado"] is None,
                  f"Pago no sustentado en gasto para {id_caso}.")
        comprobar(registro.get("ejecutado") is None and registro.get("devengado_del_contrato") is None,
                  f"Ejecución o devengo sin respaldo en gasto para {id_caso}.")

    candidatos = indexar(gasto["egresos_candidatos"], "folio_egreso")
    for folio, candidato in candidatos.items():
        comprobar(isinstance(folio, str) and re.fullmatch(r"[0-9]{10}", folio), f"Folio inválido: {folio}.")
        comprobar(candidato["caso_en_revision"] in ids and candidato["atribuible"] is False,
                  f"Egreso candidato atribuido o sin caso válido: {folio}.")
    candidato = candidatos["0800005124"]
    firma = next(hito["fecha"] for hito in arbol["hitos"] if hito["tipo"] == "contrato")
    comprobar(candidato["fecha_documento_origen"] < firma, "Orden cronológico del origen del egreso candidato.")
    comprobar(candidato["estado"] == "sin relación acreditada" and candidato["caso_en_revision"] == arbol["id"],
              "No atribuir el egreso candidato.")
    historico = por_id["13123:2490-100-LP26"]["referencia_historica"]
    comprobar(historico["importe_original"] * 1000 == historico["importe_clp"] and
              historico["enlace_a_compra_2026"] is None,
              "Normalización de miles de pesos y vínculo histórico abierto.")
    proyeccion = GASTO / "plan-2023-fila.csv"
    verificar_hash(proyeccion, historico["sha256_proyeccion_csv"])
    with proyeccion.open(encoding="utf-8", newline="") as archivo:
        fila, = csv.DictReader(archivo)
        comprobar(int(fila["importe_original"]) == historico["importe_original"] and
                  fila["unidad"] == historico["unidad_original"], "La referencia histórica difiere de la proyección CSV.")
    egreso = candidatos["0800001645"]
    comprobar(egreso["importe"] == 8837637 and egreso["caso_en_revision"] == "13123:2460-7-LE25" and
              egreso["folio_salida_contable"] == "4000000171", "Egreso institucional de feria.")
    comprobar(egreso["estado_atribucion"] == "candidato sin puente explícito a la OC",
              "La glosa y el proveedor coincidentes no enlazan el egreso con la OC.")


def probar_guardas(casos, gasto, ocds):
    feria = "2460-7-LE25"
    obra = "2490-109-LP26"
    importe = 8837637
    id_arbol = casos["2490-68-LR26"]["id"]
    pruebas = (
        ("Devengo sin respaldo", lambda c, g: c[feria].update(devengado=importe)),
        ("sobran ['importe']", lambda c, g: c[feria]["hitos"][0].update(importe=importe)),
        ("Tipo de hito no respaldado", lambda c, g: c[feria]["hitos"][0].update(tipo="pago")),
        ("Ejecución o devengo sin respaldo", lambda c, g: indexar(g["casos"], "id")[id_arbol].update(ejecutado=importe)),
        ("sobran ['importe_pagado']", lambda c, g: indexar(g["casos"], "id")[id_arbol].update(importe_pagado=importe)),
        ("Clave duplicada: folio_egreso", lambda c, g: g["egresos_candidatos"].append(
            dict(g["egresos_candidatos"][0], caso_en_revision=c[obra]["id"]))),
        ("Comprador distinto de OCDS", lambda c, g: c[feria].update(organo_comprador=c[obra]["organo_comprador"])),
        ("Estado del expediente no respaldado", lambda c, g: c[obra].update(estado="contrato terminado y pagado")),
        ("Estimación con visibilidad restringida", lambda c, g: c[feria]["importes"][0].update(tipo="Estimado")),
        ("faltan ['periodos_libro_diario']", lambda c, g: c[feria]["alcance_busqueda_pago"].pop("periodos_libro_diario")),
        ("faltan ['siguiente_comprobacion']", lambda c, g: c[feria]["alcance_busqueda_pago"].pop("siguiente_comprobacion")),
    )
    for mensaje, mutar in pruebas:
        casos_mutados, gasto_mutado = deepcopy((casos, gasto))
        mutar(casos_mutados, gasto_mutado)
        try:
            revisar_casos(casos_mutados, gasto_mutado, ocds)
        except ValueError as error:
            comprobar(mensaje in str(error), f"Se esperaba {mensaje!r}, pero falló {error}.")
            print(f"Rechazo esperado: {error}")
        else:
            raise ValueError(f"La guarda no rechazó la mutación: {mensaje}.")

    revisar_casos(casos, {**gasto, "casos": gasto["casos"][::-1]}, ocds)
    print(f"Guardas comprobadas: {len(pruebas)} mutaciones rechazadas y reordenamiento de gasto aceptado.")


def verificar_hash(path, esperado):
    recibido = hashlib.sha256(path.read_bytes()).hexdigest()
    comprobar(recibido == esperado, f"Corte distinto para {path.name}: SHA-256 {recibido}.")


def revisar_ocds(cache, muestras):
    for muestra in muestras:
        archivo = cache / muestra["nombre_cache"]
        verificar_hash(archivo, muestra["sha256"])
        paquete = cargar(archivo)
        record = paquete["records"][0]
        release = record["compiledRelease"]
        tender = release["tender"]
        comprobar(record["ocid"] == muestra["ocid"], f"OCID incorrecto en {archivo.name}.")
        comprobar(tender["id"] == muestra["codigo"], f"Código incorrecto en {archivo.name}.")
        comprobar(paquete["publishedDate"] == muestra["publicado_paquete"], f"Fecha del paquete en {archivo.name}.")
        comprobar(paquete["license"] == muestra["licencia"], f"Licencia en {archivo.name}.")
        comprobar(tender["status"] == muestra["estado_bruto"], f"Estado de licitación en {archivo.name}.")
        comprobar(tender["tenderPeriod"]["startDate"] == muestra["fecha_publicacion"], f"Publicación en {archivo.name}.")
        comprobar(tender["tenderPeriod"]["endDate"] == muestra["cierre"], f"Cierre en {archivo.name}.")
        comprobar(tender["awardPeriod"]["endDate"] == muestra["adjudicacion_programada"],
                  f"Adjudicación programada en {archivo.name}.")
        transacciones = sum(len(c.get("implementation", {}).get("transactions", []))
                            for c in release.get("contracts", []))
        comprobar(transacciones == muestra["transacciones_implementacion"], f"Transacciones en {archivo.name}.")
        comprobar(release["buyer"]["id"] == muestra["comprador_id"], f"Comprador en {archivo.name}.")
        for campo in ("adjudicaciones", "contratos"):
            llave = {"adjudicaciones": "awards", "contratos": "contracts"}[campo]
            esperado = {obj["id"]: obj for obj in muestra[campo]}
            actual = {obj["id"]: obj for obj in release.get(llave, [])}
            comprobar(actual.keys() == esperado.keys(), f"Identificadores de {llave} en {archivo.name}.")
            for id_obj, atributos in esperado.items():
                for atributo, valor in atributos.items():
                    comprobar(actual[id_obj].get(atributo) == valor, f"{llave} {id_obj} {atributo} en {archivo.name}.")
        for item, linea in zip(tender["items"], muestra["lineas"]):
            comprobar((item["id"], item["quantity"], item["unit"]["name"]) ==
                      (linea["id"], linea["cantidad"], linea["unidad"]), f"Ítems en {archivo.name}.")
        comprobar(len(tender["items"]) == len(muestra["lineas"]), f"Número de líneas en {archivo.name}.")


def leer_miembro(archivo, miembro):
    datos = subprocess.check_output(["bsdtar", "-xOf", str(archivo), miembro])
    texto = datos.decode("cp1252").replace("\x00", "")
    return list(csv.DictReader(io.StringIO(texto), delimiter=";"))


def revisar_archivos(cache, muestras, casos):
    for muestra in muestras:
        archivo = cache / muestra["nombre_cache"]
        verificar_hash(archivo, muestra["sha256"])
        miembros = {nombre: leer_miembro(archivo, nombre) for nombre in muestra["miembros"]}
        if muestra["fuente"] == "compras-csv-licitaciones":
            agosto = miembros["288102LicitacionesAgo.csv"]
            filas = [f for f in agosto if f["NroLicitacion"] == "2490-68-LR26"]
            comprobadas = [f for f in filas if Decimal(f["CantidadAdjudicada"]) > 0]
            comprobar(len(comprobadas) == 2, "Deben aparecer dos líneas adjudicadas de arbolado en agosto.")
            comprobar({f["MontoEstimadoVisible"] for f in filas} == {"NO"}, "Visibilidad del estimado de arbolado.")
            comprobar(sum(Decimal(f["MontoNetoOferta"]) for f in comprobadas) == 277961775,
                      "Ofertas adjudicadas de arbolado en CSV.")
            julio = miembros["288102LicitacionesJul.csv"]
            comprobar(any(f["NroLicitacion"] == "2490-54-LE26" and f["MontoNetoOferta"] == "15450.0"
                          and f["MontoEstimadoVisible"] == "NO" and Decimal(f["CantidadAdjudicada"]) > 0
                          for f in julio), "Cafetería en corte CSV.")
            continue
        filas = next(iter(miembros.values()))
        es_2026 = muestra["nombre_cache"] == "prov-ordenes.7z"
        ids = {"2490-68-LR26", "2490-100-LP26", "2490-109-LP26", "2490-54-LE26"} if es_2026 else {"2460-7-LE25"}
        ordenes_esperadas = {oc["id"]: (codigo, oc) for codigo in ids for oc in casos[codigo]["ordenes"]}
        ordenes = {fila["codigoOC"]: fila for fila in filas if fila["NroLicitacion"] in ids}
        comprobar(ordenes.keys() == ordenes_esperadas.keys(), f"Claves de OC en {archivo.name}.")
        fechas = []
        for fila in filas:
            original = fila["FechaEnvioOC"]
            if original:
                fecha = date.fromisoformat(original) if es_2026 else datetime.strptime(original, "%d-%m-%Y %H:%M:%S").date()
                fechas.append(fecha.isoformat())
        comprobar([min(fechas), max(fechas)] == muestra["fechas_envio"], f"Fechas de OC en {archivo.name}.")
        for id_oc, (codigo, esperado) in ordenes_esperadas.items():
            fila = ordenes[id_oc]
            comprobar((fila["NroLicitacion"], fila["EstadoOC"], fila["MonedaOC"]) ==
                      (codigo, esperado["estado"], esperado["moneda"]), f"Código, estado y moneda de {id_oc}.")
            original = fila["FechaEnvioOC"]
            fecha = date.fromisoformat(original) if es_2026 else datetime.strptime(original, "%d-%m-%Y %H:%M:%S").date()
            comprobar(fecha.isoformat() == esperado["fecha_envio"], f"Fecha de envío de {id_oc}.")
            comprobar((Decimal(fila["CantidadItem"].replace(",", ".")), fila["UnidadMedida"]) ==
                      (esperado["cantidad"], esperado["unidad"]), f"Cantidad y unidad de {id_oc}.")
            for columna, campo in (("MontoNetoOC", "neto"), ("ImpuestosOC", "impuestos"), ("MontoTotalOC", "total")):
                comprobar(Decimal(fila[columna].replace(",", ".")) == Decimal(esperado[campo]), f"{columna} de {id_oc}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Directorio fuera del repositorio con muestras descargadas.")
    parser.add_argument("--probar-guardas", action="store_true", help="Ejecutar casos adversos en memoria.")
    args = parser.parse_args()
    fuentes = cargar(COMPRAS / "fuentes.json") + cargar(GASTO / "fuentes.json")
    ids = {entrada["id"] for entrada in fuentes}
    comprobar(len(ids) == len(fuentes), "Identificadores de fuente duplicados.")
    for fuente in fuentes:
        comprobar((COMPRAS.parents[2] / fuente["evidencia"]).is_file(), f"Ruta de evidencia: {fuente['evidencia']}.")
    casos = indexar(cargar(COMPRAS / "casos-providencia.json"), "codigo_licitacion")
    gasto = cargar(GASTO / "muestras-providencia.json")
    ocds = indexar(cargar(COMPRAS / "muestras-ocds.json"), "codigo")
    revisar_referencias(list(casos.values()) + [gasto], ids)
    revisar_casos(casos, gasto, ocds)
    if args.probar_guardas:
        probar_guardas(casos, gasto, ocds)
    if args.cache:
        revisar_ocds(args.cache, ocds.values())
        revisar_archivos(args.cache, cargar(COMPRAS / "muestras-archivo.json"), casos)
    print(f"Coherencia local comprobada: {len(casos)} casos y {len(fuentes)} referencias de fuente.")
    if args.cache:
        print("Verificadas 6 respuestas OCDS y 3 descargas 7z de origen.")


if __name__ == "__main__":
    main()
