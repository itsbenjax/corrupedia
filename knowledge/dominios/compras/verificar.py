"""Verifica los casos de Providencia y, opcionalmente, sus muestras públicas en caché."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

COMPRAS = Path(__file__).resolve().parent
GASTO = COMPRAS.parent / "gasto"


def cargar(archivo):
    return json.loads(archivo.read_text(encoding="utf-8"))


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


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


def revisar_casos(casos, gasto):
    ids = ["2490-68-LR26", "2490-54-LE26", "2490-38-LE20",
           "2490-100-LP26", "2490-109-LP26", "2460-7-LE25"]
    comprobar(set(casos) == set(ids), "El conjunto de casos debe contener los seis códigos del piloto.")
    for codigo, caso in casos.items():
        comprobar(caso["id"] == f"13123:{codigo}", f"CUT o ID incorrecto para {codigo}.")
        comprobar(caso["estado_pago"] == "Pago no verificado", f"Estado de pago incorrecto para {codigo}.")
        comprobar(caso["total_pagado"] is None and not caso["pagos"], f"Pago no sustentado para {codigo}.")
        comprobar(all("estimad" not in monto["tipo"] and "referencia de la oferta" not in monto["tipo"]
                      for monto in caso["importes"]), f"Estimación con visibilidad restringida en {codigo}.")
        comprobar(caso["alcance_busqueda_pago"]["resultado"] and caso["organo_comprador"],
                  "Falta alcance de búsqueda o unidad compradora.")
        for hito in caso["hitos"]:
            date.fromisoformat(hito["fecha"])

    arbol = casos["2490-68-LR26"]
    a, b = arbol["lineas"]
    comprobar((a["cantidad_contratada"], a["unidad"]) == (583, "árbol"), "Cantidad física del ítem A.")
    comprobar(b["monto"]["tipo"] == "tope presupuestario contingente", "El ítem B debe conservar su tope.")
    comprobar(all(i["cantidad_ejecutada"] is None for i in (a, b)), "Cantidad ejecutada sin respaldo.")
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
    candidatos = {r["caso_en_revision"]: r for r in gasto["egresos_candidatos"]}
    comprobar(all(r["atribuible"] is False for r in candidatos.values()), "Egreso candidato atribuido.")
    comprobar(all(not {"candidato", "egreso_institucional"}.intersection(r) for r in gasto["casos"]),
              "Un egreso candidato quedó anidado en el caso.")
    candidato = candidatos["13123:2490-68-LR26"]
    firma = next(hito["fecha"] for hito in arbol["hitos"] if hito["tipo"] == "contrato")
    comprobar(candidato["fecha_documento_origen"] < firma, "Orden cronológico del origen del egreso candidato.")
    comprobar(candidato["estado"] == "sin relación acreditada" and gasto["casos"][0]["total_pagado"] is None,
              "No atribuir el egreso candidato.")
    historico = gasto["casos"][1]["referencia_historica"]
    comprobar(historico["importe_original"] * 1000 == historico["importe_clp"] and
              historico["enlace_a_compra_2026"] is None,
              "Normalización de miles de pesos y vínculo histórico abierto.")
    feria = next(f for f in gasto["casos"] if f["id"] == "13123:2460-7-LE25")
    egreso = candidatos[feria["id"]]
    comprobar(egreso["importe"] == 8837637 and egreso["folio_egreso"] == "0800001645" and
              egreso["folio_salida_contable"] == "4000000171", "Egreso institucional de feria.")
    comprobar(feria["total_pagado"] is None and egreso["estado_atribucion"] == "candidato sin puente explícito a la OC",
              "La glosa y el proveedor coincidentes no enlazan el egreso con la OC.")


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
    args = parser.parse_args()
    fuentes = cargar(COMPRAS / "fuentes.json") + cargar(GASTO / "fuentes.json")
    ids = {entrada["id"] for entrada in fuentes}
    comprobar(len(ids) == len(fuentes), "Identificadores de fuente duplicados.")
    for fuente in fuentes:
        comprobar((COMPRAS.parents[2] / fuente["evidencia"]).is_file(), f"Ruta de evidencia: {fuente['evidencia']}.")
    casos = {c["codigo_licitacion"]: c for c in cargar(COMPRAS / "casos-providencia.json")}
    gasto = cargar(GASTO / "muestras-providencia.json")
    revisar_referencias(list(casos.values()) + [gasto], ids)
    revisar_casos(casos, gasto)
    if args.cache:
        revisar_ocds(args.cache, cargar(COMPRAS / "muestras-ocds.json"))
        revisar_archivos(args.cache, cargar(COMPRAS / "muestras-archivo.json"), casos)
    print(f"Coherencia local comprobada: {len(casos)} casos y {len(fuentes)} referencias de fuente.")
    if args.cache:
        print("Verificadas 6 respuestas OCDS y 3 descargas 7z de origen.")


if __name__ == "__main__":
    main()
