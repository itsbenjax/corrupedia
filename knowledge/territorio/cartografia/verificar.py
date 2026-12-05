"""Coteja los CUT de la capa, con tres muestras geométricas y sin guardar coordenadas."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode

from knowledge.territorio.padrones.sondear import MOP, MuestraHTTP, arcgis, evidencia

AQUI = Path(__file__).resolve().parent
PADRON = AQUI.parent / "padrones" / "padron.csv"
MUESTRA = ("02101", "10201", "16101")
SEL = AQUI / "corte-2026-12-05.json"


def consultar():
    http = MuestraHTTP()
    with PADRON.open(encoding="utf-8", newline="") as entrada:
        padron = {r["cut"]: r for r in csv.DictReader(entrada)}
    parametros = {"where": "1=1", "outFields": "CUT_REG,CUT_COM", "returnGeometry": "false", "f": "json"}
    url = MOP + "/query?" + urlencode(parametros)
    cuerpo, respuesta = arcgis(http, url)
    pares = [f["attributes"] for f in respuesta["features"]]
    claves = sorted(r["CUT_COM"] for r in pares)
    if len(claves) != len(set(claves)) or any(r["CUT_REG"] != r["CUT_COM"][:2] for r in pares):
        raise ValueError("Región discordante o CUT repetido en MOP")
    if set(padron) - set(claves) != {"12202"} or set(claves) - set(padron):
        raise ValueError("Cambió la diferencia entre los padrones MOP y SUBDERE")
    salida = {"claves": evidencia(url, cuerpo, {"cut": claves, "faltantes": ["12202"],
                "regiones": dict(sorted(Counter(k[:2] for k in claves).items()))}), "poligonos": {}}
    for cut in MUESTRA:
        parametros = {"where": f"CUT_COM = '{cut}'", "outFields": "CUT_REG,CUT_COM", "returnGeometry": "true",
                      "outSR": "4326", "maxAllowableOffset": "0.01", "geometryPrecision": "4", "f": "json"}
        url = MOP + "/query?" + urlencode(parametros)
        cuerpo, datos = arcgis(http, url)
        (entidad,) = datos["features"]
        anillos = entidad["geometry"]["rings"]
        if (entidad["attributes"] != {"CUT_REG": cut[:2], "CUT_COM": cut}
                or datos["spatialReference"]["wkid"] != 4326 or datos["geometryType"] != "esriGeometryPolygon"
                or not anillos or any(len(a) < 4 or a[0] != a[-1] for a in anillos)):
            raise ValueError("Identificación, sistema de referencia o anillo inesperado: " + cut)
        salida["poligonos"][cut] = evidencia(url, cuerpo, {"cut": cut, "wkid_salida": 4326,
                 "anillos": len(anillos), "posiciones_por_anillo": [len(a) for a in anillos],
                 "anillos_cerrados": True, "maxAllowableOffset": 0.01, "geometryPrecision": 4})
    return salida


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--salida", type=Path, help="Guardar una nueva lectura en una ruta desocupada")
    a = p.parse_args()
    if a.salida and a.salida.exists():
        p.error("Use un archivo nuevo para conservar la versión previa")
    muestra = consultar()
    if a.salida:
        with a.salida.open("x", encoding="utf-8") as f:
            json.dump(muestra, f, indent=2, ensure_ascii=False)
            f.write("\n")
    else:
        previo = json.loads(SEL.read_text(encoding="utf-8"))
        if muestra != previo:
            raise SystemExit("Cambió la respuesta. Guardar una lectura aparte y cotejar")
    print(len(muestra["claves"]["proyeccion"]["cut"]), "CUT y", len(muestra["poligonos"]), "polígonos cotejados")
