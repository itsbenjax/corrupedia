"""Comprueba los exportables o reproduce un documento municipal concreto."""

import argparse
import csv
import io
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

DIRECTORIO = Path(__file__).resolve().parent
PORTALES = DIRECTORIO.parent / "portales"
sys.path.insert(0, str(PORTALES))
from auditar import Auditor, BLOCKED, digest, domain, normalize, safe_url

EVIDENCIA = DIRECTORIO / "evidencia.json"
RUTA_EVIDENCIA = "knowledge/territorio/documentos/evidencia.json"
CAMPOS = ("cut", "familia", "estado", "fuente", "evidencia", "localizador")
ESTADOS = {"descubierta", "verificada", "muestra reproducida", "restringida", "caída",
           "sin fuente localizada"}
FAMILIAS = {"sitio", "transparencia", "cuenta_publica", "actos", "obras", "remuneraciones"}
MUESTRA = "muestra reproducida"


def cargar(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def restricciones_previas():
    portadas = cargar(PORTALES / "evidencia-portadas.json")["municipios"]
    pruebas = [p for municipio in portadas.values() for p in municipio["pruebas"]]
    pruebas.extend(cargar(PORTALES / "evidencia-muestras.json").values())
    restricciones = dict.fromkeys(BLOCKED, "destino restringido en tanda previa")
    restricciones["mercadopublico.cl"] = "403 registrado en el carril compras"
    for prueba in pruebas:
        motivo = prueba.get("detalle", "")
        if prueba["estado"] == "restringida" or re.search(r"robots|401|403|429|451|desafío|SSLError", motivo, re.I):
            restricciones[domain(prueba["url"])] = motivo
    return restricciones


def reproducir(item, restricciones):
    from pypdf import PdfReader

    auditor = Auditor()
    auditor.stop.update(restricciones_previas())
    auditor.stop.update(restricciones)
    limite = item.get("limite_kib", 2048)
    final, _, contenido, motivo = auditor.get(item["endpoint"], limite * 1024, ("pdf",))
    if motivo:
        raise SystemExit(motivo)

    lector = PdfReader(io.BytesIO(contenido))
    fragmentos = {}
    for pagina, marcas in item["marcas"].items():
        if pagina in item["ocr"]:
            proceso = subprocess.run(
                ["swift", str(PORTALES / "leer_pdf_ocr.swift"), pagina],
                input=contenido, capture_output=True, check=True, timeout=40,
            )
            texto = proceso.stdout.decode("utf-8")
        else:
            texto = lector.pages[int(pagina) - 1].extract_text() or ""
        cuerpo = normalize(texto)
        fragmentos[pagina] = [m for m in marcas if re.search(rf"\b{re.escape(m)}\b", cuerpo)]
        if fragmentos[pagina] != marcas:
            raise SystemExit(f"Marcas sin coincidencia en la página {pagina}")
    proyeccion = {"url_final": final, "formato": "pdf", "fragmentos": fragmentos}
    actual = digest(proyeccion)
    if actual != digest(item["proyeccion"]):
        raise SystemExit(f"Proyección modificada ({actual})")
    print(actual)


def exportar(datos):
    fuentes, muestras = [], []
    for item in datos["registros"].values():
        proyeccion = item.get("proyeccion")
        fuentes.append({
            "id": item["id"], "organismo": item["organismo"], "familia": item["familia"],
            "cut": item["cut"], "entrada": item["entrada"], "endpoint": item["endpoint"],
            "metodo": item["metodo"], "formato": item["formato"],
            "granularidad": item["granularidad"], "periodo": item["periodo"],
            "paginacion": item["paginacion"], "limites": item["limites"],
            "licencia": "Condiciones de reutilización pendientes",
            "estado": item["estado"], "fecha": datos["fecha"],
            "huella": digest(proyeccion) if proyeccion else "", "evidencia": RUTA_EVIDENCIA,
            "responsable": "Corrupedia / documentos municipales",
            "alternativa": item["alternativa"],
        })
        muestras.append(dict(zip(CAMPOS, (item["cut"], item["familia"], item["estado"],
                                         item["id"], RUTA_EVIDENCIA, item["localizador"]))))
    return json.dumps(fuentes, ensure_ascii=False, indent=2) + "\n", muestras


def comprobar(datos):
    date.fromisoformat(datos["fecha"])
    with (PORTALES / "portales.csv").open(encoding="utf-8", newline="") as archivo:
        portadas = {fila["cut"]: fila for fila in csv.DictReader(archivo)}
    anteriores = [v for v in cargar(PORTALES / "evidencia-muestras.json").values()
                   if v["estado"] == MUESTRA]
    urls_previas = {v.get("url_final", v["url"]) for v in anteriores}
    regiones_previas = {v["cut"][:2] for v in anteriores}
    urls, regiones = set(), set()
    for id_fuente, item in datos["registros"].items():
        assert id_fuente == item["id"] and id_fuente.startswith("documentos-"), id_fuente
        assert portadas[item["cut"]]["estado"] == "verificada", id_fuente
        assert item["familia"] in FAMILIAS and item["estado"] in ESTADOS, id_fuente
        assert all(safe_url(item[k]) for k in ("entrada", "endpoint")), id_fuente
        if item["estado"] == MUESTRA:
            proyeccion = item["proyeccion"]
            assert proyeccion["fragmentos"] == item["marcas"] and item["marcas"], id_fuente
            assert all(k.isdecimal() and int(k) > 0 and v for k, v in item["marcas"].items()), id_fuente
            assert set(item["ocr"]) <= set(item["marcas"]), id_fuente
            url = proyeccion["url_final"]
            assert safe_url(url) and url not in urls and url not in urls_previas, id_fuente
            assert all(item[k] for k in ("periodo", "localizador", "consultas")), id_fuente
            urls.add(url)
            regiones.add(item["cut"][:2])
        else:
            assert "proyeccion" not in item and item["alternativa"] and item["motivo"], id_fuente
    assert {fila["cut"][:2] for fila in portadas.values()} <= regiones | regiones_previas
    fuentes, muestras = exportar(datos)
    assert (DIRECTORIO / "fuentes.json").read_text(encoding="utf-8") == fuentes
    with (DIRECTORIO / "muestras.csv").open(encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        assert tuple(lector.fieldnames) == CAMPOS and list(lector) == muestras
    print(f"{len(urls)} documentos únicos en {len(regiones)} regiones y {len(muestras)} registros validados.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", help="Consulta únicamente este documento por HTTPS")
    args = parser.parse_args()
    datos = cargar(EVIDENCIA)
    if not args.id:
        comprobar(datos)
        return
    item = datos["registros"].get(args.id)
    if not item or item["estado"] != MUESTRA:
        parser.error("--id debe identificar un documento reproducido")
    reproducir(item, datos["restricciones"])


if __name__ == "__main__":
    main()
