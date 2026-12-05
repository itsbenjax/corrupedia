"""Reproduce muestras concretas sin almacenar HTML, PDF ni texto libre."""
import argparse
import io
import json
import re
import subprocess
from pathlib import Path

from auditar import Auditor, HERE, digest, domain, normalize, write_json

def project(item, payload, final):
    pages = item.get("paginas", [])
    if item.get("formato") == "pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(payload))
        body = " ".join(reader.pages[number - 1].extract_text() for number in pages)
        if item.get("ocr") == "vision-macos":
            args = ["swift", str(HERE / "leer_pdf_ocr.swift"), *map(str, pages)]
            result = subprocess.run(args, input=payload, capture_output=True, check=True, timeout=50)
            body = result.stdout.decode("utf-8")
    else:
        reader = None
        body = " ".join(payload.text)
    body = normalize(body)
    seen = [marker for marker in item["marcas"] if re.search(rf"\b{re.escape(marker)}\b", body)]
    projection = {"url_final": final, "nivel": item["nivel"], "marcas": seen}
    if reader is not None:
        projection["paginas_totales"] = len(reader.pages)
        projection["paginas_cotejadas"] = pages
        projection["bytes"] = len(payload)
    return projection

def verify(auditor, item):
    as_pdf = item.get("formato") == "pdf"
    cap = min(item.get("cap_mib", 5), 20) * 1024 * 1024 if as_pdf else 1200 * 1024
    final, events, payload, reason = auditor.get(item["url"], cap, ("pdf",) if as_pdf else ("html",))
    result = {**item, "url_final": final, "consultas": events}
    if reason:
        if reason in auditor.stop.values() or domain(item["url"]) in auditor.stop:
            result["estado"] = "restringida"
        else:
            result["estado"] = "descubierta"
        result["detalle"] = reason
        return result
    try:
        projection = project(item, payload, final)
    except (ValueError, IndexError, ImportError, OSError, subprocess.SubprocessError) as error:
        return {**result, "estado": "descubierta", "detalle": type(error).__name__}
    if projection["marcas"] != item["marcas"]:
        return {**result, "estado": "descubierta", "detalle": "criterio de contenido incompleto",
                "proyeccion": projection}
    return {**result, "estado": "muestra reproducida" if item["nivel"] == "documento" else "verificada",
            "proyeccion": projection, "huella": digest(projection)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=HERE / "plan-muestras.json")
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--id", action="append", help="Acota la consulta a los identificadores indicados")
    parser.add_argument("--portadas", type=Path, help="Reutiliza restricciones registradas en la ronda de portadas")
    args = parser.parse_args()
    auditor = Auditor()
    checks = json.loads(args.salida.read_text()) if args.salida.exists() else {}
    if args.portadas:
        municipalities = json.loads(args.portadas.read_text())["municipios"]
        for val in municipalities.values():
            for record in val["pruebas"]:
                if record["estado"] == "restringida":
                    auditor.stop[domain(record["url"])] = record["detalle"]
    for result in checks.values():
        if result["estado"] == "restringida":
            auditor.stop[domain(result["url"])] = result["detalle"]
    for item in json.loads(args.plan.read_text()):
        if args.id and item["id"] not in args.id:
            continue
        if item["id"] in checks:
            continue
        result = verify(auditor, item)
        checks[item["id"]] = result
        write_json(args.salida, checks)
        print(item["id"], result["estado"], result.get("detalle", ""), flush=True)

if __name__ == "__main__":
    main()
