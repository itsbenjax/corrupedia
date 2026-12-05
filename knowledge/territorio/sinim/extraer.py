"""Exportación de cinco variables agregadas de SINIM. Un GET por lote, sin datos personales."""
import argparse
import csv
import hashlib
import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://datos.sinim.gov.cl/datos_municipales/obtener_datos_municipales.php"
# Códigos internos de la opción «regiones» en datos_municipales.php, distintos de CUT.
REGIONES = dict(zip(
    (f"{i:02}" for i in range(1, 17)),
    ("119", "120", "121", "122", "123", "124", "125", "126", "127", "128", "129", "130", "131", "530", "531", "707"),
))
CAMPOS = ("BPIGM", "BPVGM", "IADM11", "IADM60", "IRH05")
COLUMNAS = ("cut", "municipio_fuente", *CAMPOS)
N = "{urn:schemas-microsoft-com:office:spreadsheet}"


def url(lote):
    piloto = lote == "piloto"
    parametros = {
        "area[]": "1,608", "subarea[]": "517,22,170,381",
        "variables[]": "4211,4213,1093,1229,4059", "periodos[]": "26",
        "regiones[]": "131" if piloto else REGIONES[lote],
        "municipios[]": "499" if piloto else "T", "corrmon": "false",
    }
    return BASE + "?" + urllib.parse.urlencode(parametros)


def proyeccion(raw, lote):
    xml = ET.fromstring(raw.strip())
    filas = [[(c.findtext(N + "Data") or "").strip() for c in r.findall(N + "Cell")]
             for r in xml.iter(N + "Row")]
    if "miles de pesos nominales" not in filas[0][0] or tuple(v.split()[0] for v in filas[1][2:]) != CAMPOS:
        raise ValueError("Cambiaron la unidad, moneda o variables")
    if filas[2] != ["CODIGO", "MUNICIPIO", *(["2025"] * len(CAMPOS))]:
        raise ValueError("Cambiaron año o columnas")
    datos = []
    vistos = set()
    for r in filas[3:]:
        cut = r[0].zfill(5)
        if (len(r) != len(COLUMNAS) or not re.fullmatch(r"[0-9]{5}", cut)
                or cut in vistos or (cut != "13123" if lote == "piloto" else cut[:2] != lote)):
            raise ValueError(f"Fila fuera de lote o duplicada: {r[:2]}")
        vistos.add(cut)
        datos.append([cut, *r[1:]])
    if not datos:
        raise ValueError("Respuesta sin municipios")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNAS)
    writer.writerows(sorted(datos))
    return buf.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lotes", nargs="+", choices=["piloto", *REGIONES])
    parser.add_argument("--salida", required=True, type=Path, help="Directorio nuevo o caché de proyecciones del mismo corte")
    args = parser.parse_args()
    if args.salida.resolve().is_relative_to(Path(__file__).resolve().parents[3]):
        parser.error("Usar una caché externa. El corte versionado se compara con cmp.")
    args.salida.mkdir(parents=True, exist_ok=True)
    for lote in args.lotes:
        destino = args.salida / (lote + ".csv")
        meta = destino.with_suffix(".json")
        if meta.exists() and destino.exists():
            anterior = json.loads(meta.read_text())
            if anterior["endpoint"] == url(lote) and hashlib.sha256(destino.read_bytes()).hexdigest() == anterior["sha256_proyeccion"]:
                print(lote, "caché local comprobada; sin nueva consulta remota")
                continue
            raise ValueError("Discrepancia en la caché; usar un directorio nuevo")
        peticion = urllib.request.Request(url(lote), headers={"User-Agent": "Corrupedia-Muestra/1.0"})
        with urllib.request.urlopen(peticion, timeout=25) as respuesta:
            raw = respuesta.read(500001)
        if len(raw) > 500000:
            raise ValueError("La muestra supera el máximo de 500 kB")
        datos = proyeccion(raw, lote)
        destino.write_bytes(datos)
        meta.write_text(json.dumps({
            "lote": lote, "fecha_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "endpoint": url(lote), "sha256_respuesta": hashlib.sha256(raw).hexdigest(),
            "sha256_proyeccion": hashlib.sha256(datos).hexdigest(), "bytes_respuesta": len(raw),
            "filas": len(datos.decode().splitlines())-1,
        }, ensure_ascii=False, indent=2) + "\n")
        print(lote, len(datos.decode().splitlines())-1, "municipios")
        time.sleep(1)


if __name__ == "__main__":
    main()
