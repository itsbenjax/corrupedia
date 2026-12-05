"""Genera manifiestos, brechas y numeradores a partir de observaciones fechadas."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from decimal import Decimal

from knowledge.modelo.cruces import Contrato, pagos_documentados
from pathlib import Path

from knowledge.catalogo.compilar import K, ROOT, fuentes, respaldo

C = K / "cobertura"
FAMILIAS = {
    "sitio": "Verificar identidad institucional y destino de la portada.",
    "transparencia": "Abrir TA del emisor y comprobar al menos una publicación.",
    "presupuesto": "Contrastar presupuesto inicial y vigente del ejercicio con documento municipal.",
    "ejecucion": "Comprobar un valor devengado e identificar ejercicio y unidad.",
    "transferencias_agregadas": "Verificar la variable IADM60 del ejercicio y su unidad, o documentar la marca de ausencia.",
    "transferencias_registradas": "Cotejar fila individual municipal, fecha, concepto, emisor y referencia al acto si se publicó.",
    "transferencias_instrumentos": "Individualizar el acto, folio, etapa y rol de cada órgano.",
    "compras": "Verificar expediente u operaciones del comprador y su unidad oficial.",
    "adjudicaciones": "Cotejar código de licitación, unidad compradora, acto o ID de adjudicación y fecha.",
    "pago_contrato": "Relacionar un egreso ejecutado con el contrato por claves documentales.",
    "cuenta_publica": "Cotejar informe de cuenta pública, municipio, año y sección.",
    "actos": "Abrir acta o decreto y localizar órgano, folio, fecha y parte resolutiva.",
    "obras": "Localizar documento de una obra con proyecto, etapa y fecha.",
    "iniciativas": "Comprobar código BIP, etapa postulada, año y órgano.",
    "dotacion": "Verificar recuento y modalidad institucional en el ejercicio.",
    "remuneraciones": "Localizar escala agregada con período y sin datos personales.",
    "mandato": "Cotejar proclamación, instalación y posteriores cambios del período.",
    "fiscalizacion_ta": "Localizar rol y estado del procedimiento institucional del CPLT.",
}
# Precedencia para resumir varias evidencias. Cada observación sigue disponible en el manifiesto.
PRIORIDAD = ("sin muestra en este corte", "sin fuente localizada", "descubierta", "caída", "restringida",
             "No Recepcionado", "Pago no verificado", "verificada", "muestra reproducida")
ORDEN = {v: i for i, v in enumerate(PRIORIDAD)}
COL_MUESTRA = ("cut", "familia", "estado", "fuente", "evidencia", "localizador")


def leer(ruta):
    with ruta.open(newline="", encoding="utf-8-sig") as entrada:
        return list(csv.DictReader(entrada))


def csv_texto(columnas, filas):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=columnas, lineterminator="\n")
    w.writeheader()
    w.writerows(filas)
    return s.getvalue()


def muestras_base(municipios):
    lotes = K/"territorio/sinim/2025"
    mapeo = {"presupuesto": ("BPIGM", "BPVGM"), "ejecucion": ("IADM11",),
             "transferencias_agregadas": ("IADM60",), "dotacion": ("IRH05",)}
    vistos = set()
    for p in sorted(lotes.glob("[0-1][0-9].csv")):
        recibo = json.loads(p.with_suffix(".json").read_text())
        if hashlib.sha256(p.read_bytes()).hexdigest() != recibo["sha256_proyeccion"]:
            raise ValueError(f"Huella SINIM incorrecta en {p.name}")
        rows = leer(p)
        if len(rows) != recibo["filas"] or recibo["lote"] != p.stem:
            raise ValueError("Lote SINIM inconsistente")
        for r in rows:
            cut = r["cut"]
            if cut in vistos or cut[:2] != p.stem:
                raise ValueError("Duplicado o región errónea en exportación SINIM")
            vistos.add(cut)
            for familia, cols in mapeo.items():
                valores = [r[c] for c in cols]
                if all(v.isdecimal() for v in valores):
                    estado = "muestra reproducida"
                elif "No Recepcionado" in valores and all(v == "No Recepcionado" or v.isdecimal() for v in valores):
                    estado = "No Recepcionado"
                else:
                    raise ValueError(f"{cut}: revisar marcador {valores}")
                yield (cut, familia, estado, "mun-sinim-agregados-2025", p.relative_to(ROOT).as_posix(),
                       f"CUT {cut}; ejercicio 2025; columnas {', '.join(cols)}" +
                       ("; cero informado, plausibilidad pendiente" if familia == "dotacion" and valores == ["0"] else ""))
    if vistos != set(municipios):
        raise ValueError("Faltan o sobran entidades municipales en SINIM")

    base = K/"dominios/transparencia/2026-12-05"
    for r in leer(base/"fiscalizaciones.csv"):
        yield (r["cut"], "fiscalizacion_ta", "muestra reproducida", "mun-cplt-fiscalizacion-111",
               (base/"fiscalizaciones.csv").relative_to(ROOT).as_posix(),
               f'Proceso 111, fila {r["fila_excel"]}, id {r["id_fiscalizacion"]}, rol {r["rol"]}')
    for r in leer(base/"directorio.csv"):
        if r["url_ta_declarada"]:
            yield (r["cut"], "transparencia", "descubierta", "mun-cplt-directorio",
                   (base/"directorio.csv").relative_to(ROOT).as_posix(), r["codigo_cplt"]+" | "+r["url_ta_declarada"])
    p = K/"dominios/obras/postulaciones-2026.csv"
    for r in leer(p):
        nombre = r["EBI_INS_RESPONSABLE"].split("REGION")[0].strip()
        if nombre != municipios[r["cut"]]["municipalidad"].upper():
            raise ValueError("El responsable BIP no coincide con la entidad del padrón")
        yield (r["cut"], "iniciativas", "muestra reproducida", "obras-bip-postulaciones",
               p.relative_to(ROOT).as_posix(), f'BIP {r["EBI_CODIGO"]}-{r["EBI_PARTE"]}, postulación 2026')


def cargar_respaldos(catalogo):
    registros = set()
    permitidos = {"obras", "transferencias_instrumentos", "pago_contrato", "egreso_ejecutado", "nexo_contrato"}
    for r in leer(K/"modelo/respaldos.csv"):
        respaldo(r["evidencia"])
        fuente = catalogo.get(r["fuente"])
        if (not fuente or fuente["estado"] != "muestra reproducida" or fuente["cut"] not in ("", r["cut"])
                or not r["localizador"].strip() or r["rol"] not in permitidos
                or r["sha256_fuente"] != fuente["huella"]
                or r["sha256_evidencia"] != hashlib.sha256((ROOT/r["evidencia"]).read_bytes()).hexdigest()):
            raise ValueError("Respaldo documental obsoleto o de otra entidad: " + r["fuente"])
        clave = tuple(r[k] for k in ("cut", "rol", "fuente", "evidencia", "localizador"))
        if clave in registros:
            raise ValueError("Respaldo documental duplicado: " + r["fuente"])
        registros.add(clave)
    return registros


def validar_observacion(cut, familia, estado, fuente, evidencia, catalogo, localizador="", respaldos=()):
    f = catalogo[fuente]
    if estado == "muestra reproducida" and f["estado"] != estado:
        raise ValueError("La observación supera la comprobación de su fuente: " + fuente)
    if estado == "verificada" and f["estado"] not in ("verificada", "muestra reproducida"):
        raise ValueError("La fuente queda por verificar: " + fuente)
    if (estado == "muestra reproducida" and familia in ("transferencias_instrumentos", "obras", "pago_contrato")
            and (cut, familia, fuente, evidencia, localizador) not in respaldos):
        raise ValueError("La fuente y su selector no acreditan esta clase de hecho: " + fuente)
    if familia != "pago_contrato" or estado != "muestra reproducida":
        return
    ruta = ROOT / evidencia
    if ruta.suffix != ".json":
        raise ValueError("Un pago exige un expediente estructurado con comprobante y puente exacto")
    expediente = json.loads(ruta.read_text(encoding="utf-8"))
    if (not isinstance(expediente, dict) or expediente.get("cut") != cut or not expediente.get("contrato")
            or not expediente.get("movimientos") or expediente.get("total_pagado") is None):
        raise ValueError("Expediente de pago incompleto: " + evidencia)
    for m in expediente["movimientos"]:
        r = m.get("respaldo_vinculo")
        if not isinstance(r, dict) or not m.get("selector_pago") or not r.get("selector"):
            raise ValueError("Faltan los localizadores del pago y del vínculo")
        for rol, id_, selector in (("egreso_ejecutado", m.get("fuente_pago"), m["selector_pago"]),
                                   ("nexo_contrato", r.get("fuente"), r["selector"])):
            if (cut, rol, id_, evidencia, selector) not in respaldos:
                raise ValueError("El comprobante o puente carece de respaldo para este expediente")
            ref = catalogo.get(id_, {})
            if ref.get("estado") != "muestra reproducida" or ref["cut"] not in ("", cut):
                raise ValueError("Fuente de pago o de vínculo sin prueba aplicable")
    if fuente not in {m["fuente_pago"] for m in expediente["movimientos"]}:
        raise ValueError("La fuente anunciada no es la fuente del desembolso")
    estado_pago, importe = pagos_documentados(Contrato(**expediente["contrato"]),
        expediente["movimientos"], expediente["moneda"])
    if estado_pago != "Pagos documentados" or importe != Decimal(str(expediente["total_pagado"])):
        raise ValueError("El importe atribuido no coincide con los pagos ejecutados y vinculados")


def recabar(municipios, catalogo):
    grupos = defaultdict(list)
    respaldos = cargar_respaldos(catalogo)
    def agregar(valores):
        cut, familia, estado, fuente, evidencia, localizador = valores
        # Una ruta general de portal puede orientar la búsqueda, sin acreditar un instrumento.
        if familia == "transferencias" and estado != "descubierta":
            raise ValueError("Indicar expresamente la unidad de transferencia y su documento")
        row = dict(zip(COL_MUESTRA, (cut, familia, estado, fuente, evidencia, localizador)))
        if (cut not in municipios or (familia not in FAMILIAS and familia != "transferencias")
                or estado not in ORDEN or fuente not in catalogo):
            raise ValueError(f"Observación fuera de esquema: {row}")
        if catalogo[fuente]["cut"] not in ("", cut) or not localizador.strip():
            raise ValueError(f"Cruce entre entidades o falta de selector: {row}")
        respaldo(evidencia)
        validar_observacion(cut, familia, estado, fuente, evidencia, catalogo, localizador, respaldos)
        grupos[cut].append({k: v for k, v in row.items() if k != "cut"})

    for row in muestras_base(municipios):
        agregar(row)
    for p in sorted(K.rglob("muestras.csv")):
        for r in leer(p):
            agregar(tuple(r[k] for k in COL_MUESTRA))
            if r["fuente"] == "compras-ocds" and r["familia"] == "compras" and r["estado"] == "muestra reproducida":
                agregar(tuple("adjudicaciones" if k == "familia" else r[k] for k in COL_MUESTRA))
    total_piloto = next(r for r in leer(K/"dominios/compras/territorial/totales-2025.csv") if r["cut"] == "13123")
    agregar(("13123", "compras", "muestra reproducida", "compras-territorial-agregado-2025",
             "knowledge/dominios/compras/territorial/agregado-2025.json",
             f'Agregado 2025 · fila {total_piloto["fila_csv"]} · institución {total_piloto["codigo_institucion"]}'))
    # Actos individualizados del piloto. Cada asignación se valida contra el registro de origen.
    for familia, id_, loc in (
        ("compras","compras-providencia-ex1830-ct164","EX 1830, contrato 164; expediente 2490-68-LR26"),
        ("adjudicaciones","compras-providencia-ex1669","EX 1669, adjudicación 9689109 del arbolado 2490-68-LR26"),
        ("actos","compras-providencia-ex1689","EX 1689, readjudicación de la licitación 2490-54-LE26"),
        ("transparencia","compras-providencia-contratos-filtro","Tabla municipal 23215, filtro Montecarmelo"),
        ("transparencia","AUT-MUNI-13123-TA-ALCALDE","Decreto de asunción del 06-12-2024 publicado en la tabla 24067, documento cotejado"),
        ("transferencias_registradas","gasto-providencia-otras-transferencias","Municipalidad otorgante, registro de transferencia corriente 30-10-2026, subtítulo 24"),
        ("mandato","elecciones-ter-providencia-alcaldia-acta","Acta de proclamación de alcaldía de Providencia"),
        ("mandato","elecciones-providencia-instalacion","Acto de instalación cotejado con el emisor"),
        ("pago_contrato","gasto-providencia-libro-oct","Candidato excluido del contrato 164/2026; pago no verificado"),
    ):
        f = catalogo[id_]
        estado = {"pago_contrato": "Pago no verificado"}.get(familia, f["estado"])
        if id_ == "compras-providencia-contratos-filtro":
            estado = "verificada"
        agregar(("13123", familia, estado,
                 id_, f["evidencia"], loc))
    return grupos


def probada(familia, estado):
    # Un índice y un documento son niveles diferentes. Un portal se acepta por identidad y contenido.
    return estado == "muestra reproducida" or (familia == "sitio" and estado == "verificada")


def productos(catalogo):
    territorios = leer(K/"territorio/padrones/padron.csv")
    municipios = {r["cut"]: r for r in territorios if r["cut"] == r["municipio_cut"]}
    comunas = defaultdict(list)
    for r in territorios:
        comunas[r["municipio_cut"]].append({"cut":r["cut"],"nombre":r["comuna"]})
    if len({r["cut"] for r in territorios}) != len(territorios) or set(comunas) != set(municipios):
        raise ValueError("El padrón contiene CUT repetidos o municipios sin comuna asiento")
    mapa = json.loads((K/"territorio/cartografia/corte-2026-12-05.json").read_text(encoding="utf-8"))
    claves_mapa = set(mapa["claves"]["proyeccion"]["cut"])
    if {r["cut"] for r in territorios} - claves_mapa != {"12202"} or len(claves_mapa) != 345:
        raise ValueError("La diferencia entre ediciones territoriales requiere revisión")
    geometrias = {cut: "territorio-mop-dpa-"+cut+"-2018" for cut in mapa["poligonos"]}
    geometrias["13123"] = "territorio-mop-dpa-comunas-2018"
    if any(i not in catalogo for i in [*geometrias.values(), "territorio-mop-dpa-claves-2018"]):
        raise ValueError("Falta catalogar una prueba de cartografía")
    grupos = recabar(municipios, catalogo)
    regiones = {cut[:2]: r["region"] for cut, r in municipios.items()}
    estados = []
    out = {}
    for cut, r in sorted(municipios.items()):
        pruebas = grupos[cut]
        resumen = {f:max((p["estado"] for p in pruebas if p["familia"] == f), key=ORDEN.get,
                         default=PRIORIDAD[0]) for f in FAMILIAS}
        ficha = {"version":"2026-12-05", "municipio_cut":cut, "region_cut":cut[:2], "region":r["region"],
                 "comuna_asiento":r["comuna"], "entidad":r["municipalidad"], "comunas_administradas":comunas[cut],
                 "familias":resumen, "fuentes":pruebas}
        ficha["cartografia"] = {"edicion": "DPA MOP 2018", "fuente_atributos": "territorio-mop-dpa-claves-2018",
            "comunas": [{"cut": c["cut"], "presente_en_atributos": c["cut"] in claves_mapa,
                         "fuente_poligono_probado": geometrias.get(c["cut"])} for c in comunas[cut]]}
        p = K/"territorio/municipalidades"/cut[:2]/cut/"fuentes.yml"
        out[p] = json.dumps(ficha, ensure_ascii=False, indent=2)+"\n"
        estados.append({"region_cut":cut[:2], "region":r["region"], "cut":cut, "comuna":r["comuna"], **resumen})
    out[C/"municipios.csv"] = csv_texto(["region_cut","region","cut","comuna",*FAMILIAS],estados)
    matriz, brechas, tabla = [], [], []
    for region in sorted(regiones):
        lote = [r for r in estados if r["region_cut"] == region]
        cantidades = []
        for f in FAMILIAS:
            conteo = Counter(r[f] for r in lote)
            n = sum(v for k,v in conteo.items() if probada(f,k))
            cantidades.append(n)
            matriz.append({"region_cut":region,"region":regiones[region],"familia":f,"probadas":n,
                           "denominador":len(lote), **{k:conteo[k] for k in PRIORIDAD}})
            for estado, num in sorted(conteo.items()):
                if not probada(f, estado):
                    brechas.append({"region_cut":region, "familia":f, "estado":estado, "municipios":num,
                                    "evidencia":f"municipios.csv · región {region} · columna {f} = {estado}",
                                    "siguiente":FAMILIAS[f], "responsable":"por asignar"})
        tabla.append([regiones[region],len(lote),*cantidades])
    out[C/"regiones.csv"] = csv_texto(["region_cut","region","familia","probadas","denominador",*PRIORIDAD],matriz)
    out[C/"brechas.csv"] = csv_texto(["region_cut","familia","estado","municipios","evidencia","siguiente","responsable"],brechas)
    totales = [sum(row[k] for row in tabla) for k in range(1,len(tabla[0]))]
    tabla.append(["**Chile**",*totales])
    texto = ["# Cobertura municipal observada", "",
             "Corte del 5 de diciembre de 2026. El denominador son 345 entidades municipales en 16 regiones. "
             "Antártica conserva su CUT territorial y comparte administración con Cabo de Hornos. Cada celda "
             "cuenta entidades distintas con evidencia de la familia indicada.", "",
             "Se exige muestra reproducida para datos o documentos. En sitio institucional basta una portada con identidad "
             "comprobada. Los índices, enlaces descubiertos, celdas «No Recepcionado» y pagos sin puente documental "
             "no suman. Fiscalización TA mide expedientes del CPLT a municipios, no cumplimiento ni sanciones.", ""]
    # Las medidas de transferencia tienen unidades y papeles contables distintos.
    familias = list(FAMILIAS)
    rotulos = {"ejecucion":"ejecución", "pago_contrato":"pago por contrato", "dotacion":"dotación",
               "cuenta_publica":"cuenta pública", "fiscalizacion_ta":"fiscalización TA",
               "transferencias_agregadas":"transferencias corrientes (agregado)",
               "transferencias_instrumentos":"instrumentos de transferencias",
               "transferencias_registradas":"registros individuales", "adjudicaciones":"adjudicaciones con ID"}
    for titulo, seleccion in (("Finanzas y gestión", ["presupuesto","ejecucion","compras","adjudicaciones","pago_contrato","dotacion","remuneraciones"]),
                              ("Transferencias", ["transferencias_agregadas","transferencias_registradas","transferencias_instrumentos"]),
                              ("Portales, actos y territorio", ["sitio","transparencia","cuenta_publica","actos","obras","iniciativas","mandato","fiscalizacion_ta"])):
        texto += ["## "+titulo,"","| Región | Municipios | "+" | ".join(rotulos.get(s, s) for s in seleccion)+" |",
                  "|---|---:|"+"---:|"*len(seleccion)]
        for fila in tabla:
            texto.append("| "+" | ".join(str(v) for v in [*fila[:2],*(fila[2+familias.index(f)] for f in seleccion)])+" |")
        texto.append("")
    texto += ["Una entidad puede figurar en varias familias. El presupuesto, el devengo y las transferencias "
              "provienen de medidas distintas y no se suman entre sí. La base BIP describe **postulaciones**, "
              "incluidas capacitación y equipamiento. Un documento de obras puede acreditar una etapa administrativa "
              "sin probar terminación física. El pago por contrato exige un comprobante de desembolso y un vínculo exacto.",
              "", "Compras incluye tanto agregados anuales de órdenes por entidad como adjudicaciones con ID. "
              "Dotación mide funcionarios de planta. En 10307 SINIM informó cero, con plausibilidad pendiente de contraste municipal. "
              "La cifra de cobertura incluye esa celda numérica. Los agregados de transferencias corresponden a IADM60 en 2025. "
              "Los registros individuales corresponden a filas de una publicación municipal identificables por fecha y concepto. "
              "La columna de instrumentos exige un convenio o acto individualizado con el rol del órgano y puede cubrir otros años. "
              "Las ocho rutas generales de portales a transferencias quedan en las observaciones de los manifiestos y fuera de estos numeradores. "
              "Un convenio de recepción figura como instrumento y conserva la etapa que respalda. "
              "Mandato indica una muestra del ciclo electoral o de instalación. La continuidad posterior requiere cotejo. "
              "La cobertura de transparencia exige una muestra explícita de esa familia. Los documentos aparecidos "
              "en portales de transparencia también pueden estar clasificados por su materia.", "",
              "[Desglose por entidad](municipios.csv) · [Conteos por estado](regiones.csv) · "
              "[Brechas con siguiente paso](brechas.csv) · [Catálogo de fuentes](../catalogo/fuentes.csv)", ""]
    out[C/"resumen.md"] = "\n".join(texto)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()
    archivos = productos(fuentes())
    extras = set((K/"territorio/municipalidades").rglob("fuentes.yml")) - set(archivos)
    if extras:
        raise ValueError(f"Manifiestos fuera de padrón: {extras}")
    for p, data in archivos.items():
        esperado = data.encode("utf-8")
        if not p.exists() or p.read_bytes() != esperado:
            if args.verificar:
                raise SystemExit("Derivado ausente u obsoleto: "+p.relative_to(ROOT).as_posix())
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(esperado)
    print("Cobertura validada:", len(archivos)-4, "manifiestos y 4 productos regionales")
