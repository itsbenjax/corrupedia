"""Genera las tablas de integración desde evidencia local, sin red."""
import argparse
import csv
import json
import urllib.parse
from collections import defaultdict
from pathlib import Path

from auditar import HERE, FAMILIES, SII_URL, BLOCKED, digest, domain, padron, write_json

PREFIX = "knowledge/territorio/portales/"
HOMES = PREFIX + "evidencia-portadas.json"
CHECKS = PREFIX + "evidencia-muestras.json"
EXTRAS = PREFIX + "candidatos-oficiales.json"
STATES = {"descubierta": 1, "caída": 2, "restringida": 3, "verificada": 4}

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def csv_out(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def record(identifier, org, family, cut, entry, endpoint, state, evidence, date,
           *, fingerprint="", fmt="HTML", period="", unit="", limit="", alt=""):
    period = period or f"Sin período documental determinado; corte de consulta {date}."
    return {
        "id": identifier, "organismo": org, "familia": family, "cut": cut,
        "entrada": entry, "endpoint": endpoint, "metodo": "GET público acotado (HTTPS)",
        "formato": fmt, "granularidad": unit, "periodo": period,
        "paginacion": "Un recurso inicial. Sin paginar.",
        "limites": limit, "licencia": "Licencia específica de redistribución pendiente de confirmar.",
        "estado": state, "fecha": date, "huella": fingerprint, "evidencia": evidence,
        "responsable": "Sol portales", "alternativa": alt,
    }

def make_sample(cut, family, state, source, evidence, locator):
    return dict(cut=cut, familia=family, estado=state, fuente=source,
                evidencia=evidence, localizador=locator)

def choose_attempt(checks):
    if not checks:
        return None
    return max(enumerate(checks), key=lambda pair: (STATES[pair[1]["estado"]], pair[0]))[1]

def home_rows(portadas, municipalities, date):
    portals, samples, catalog = [], [], []
    for year, pdf in sorted(portadas["sii"].items()):
        url = SII_URL[int(year)]
        catalog.append(record(f"portales-sii-{year}", "Servicio de Impuestos Internos",
                              "Calendario de exhibición", "", url, url, "muestra reproducida", HOMES, date,
                              fingerprint=pdf["sha256_pdf"], fmt="PDF", period=year,
                              unit="Fila del calendario por comuna",
                              limit=f'{pdf["filas"]} filas extraídas de las páginas 1 a 5.',
                              alt="Buscar el nombre de comuna en el calendario y verificar el sitio hoy."))
    for person in municipalities:
        cut, region = person["cut"], person["region"]
        row = portadas["municipios"][cut]
        checked = choose_attempt(row["pruebas"])
        state = checked["estado"] if checked else "sin fuente localizada"
        identifier = f"portales-sitio-{cut}"
        if checked:
            endpoint = checked["url_final"] if state == "verificada" else ""
            entrant = checked["url"]
            url = endpoint or entrant
            details = checked["detalle"]
            reference = checked["entrada"]
        else:
            endpoint = entrant = url = reference = ""
            details = "sin URL candidata válida"
        portals.append(dict(
            cut=cut, region=region, comuna=person["comuna"], url=url, estado=state,
            motivo=details, fuente=identifier, procedencia=reference,
            intentos=len(row["pruebas"]), evidencia=HOMES,
        ))
        catalog.append(record(identifier, person["municipalidad"], "sitio", cut, entrant,
                              endpoint or entrant, state, HOMES, date,
                              fingerprint=checked.get("huella", "") if checked else "",
                              unit="Portada de una entidad municipal",
                              limit=f"{details}. {len(row['pruebas'])} candidatos consultados.",
                              alt="Corroborar con el municipio o con un anuncio oficial de cambio de dominio."))
        samples.append(make_sample(cut, "sitio", state, identifier, HOMES,
                                   f"{cut} | {url} | {details}"))
        if not checked or state != "verificada":
            continue
        for family, link in checked.get("enlaces", {}).items():
            label = "ENLACE EN PORTADA. Destino sin consulta"
            if domain(link) in BLOCKED:
                label = "ENLACE EN PORTADA. Destino restringido y sin consulta en esta ronda"
            samples.append(make_sample(cut, family, "descubierta", identifier, HOMES,
                                       f"{label} | {link}"))
    return portals, samples, catalog

def resource_rows(checks, municipalities, date):
    samples, catalog = [], []
    names = {row["cut"]: row["municipalidad"] for row in municipalities}
    for key, check in sorted(checks.items()):
        cut, family, state = (check[field] for field in ("cut", "familia", "estado"))
        identifier = f"portales-{key}"
        catalog.append(record(identifier, names[cut], family, cut, check["url"], check["url_final"],
                              state, CHECKS, date, fingerprint=check.get("huella", ""),
                              fmt=check.get("formato", "html").upper(), period=check.get("periodo", ""),
                              unit=check["localizador"],
                              limit=check.get("detalle", "Proyección de indicadores no personales del recurso."),
                              alt=f"Consultar la fuente y ubicar «{check['localizador']}»."))
        samples.append(make_sample(cut, family, state, identifier, CHECKS,
                                   f"{check['nivel']} | {check['localizador']} | {check['url_final']}"))
    return samples, catalog

def coverage(portals, samples, checks):
    region_of = {row["cut"]: row["cut"][:2] for row in portals}
    regions = {row["cut"][:2]: row["region"] for row in portals}
    counts = defaultdict(set)
    for row in portals:
        region = region_of[row["cut"]]
        counts[region, "sitio", "entidades"].add(row["cut"])
        counts[region, "sitio", row["estado"]].add(row["cut"])
    for row in samples:
        if row["familia"] != "sitio" and row["evidencia"] == HOMES:
            counts[region_of[row["cut"]], row["familia"], "enlace"].add(row["cut"])
    for check in checks.values():
        if check["estado"] in {"verificada", "muestra reproducida"}:
            counts[region_of[check["cut"]], check["familia"], check["nivel"]].add(check["cut"])
    for code, region in sorted(regions.items()):
        entities = len(counts[code, "sitio", "entidades"])
        for family in ("sitio", *FAMILIES):
            def total(level):
                return len(counts[code, family, level])
            yield dict(cut_region=code, region=region, familia=family, entidades=entities,
                       sitios_verificados=total("verificada"), enlaces_detectados=total("enlace"),
                       indices_verificados=total("indice"), fichas_verificadas=total("ficha"),
                       publicaciones_verificadas=total("publicacion"),
                       documentos_reproducidos=total("documento"))

def write_evidence(path, portadas):
    # Una entrada por línea permite inspeccionar por CUT sin guardar páginas de origen.
    with path.open("w", encoding="utf-8") as handle:
        head = json.dumps(portadas["sii"], ensure_ascii=False, sort_keys=True)
        handle.write('{"sii": ' + head + ',\n"municipios": {\n')
        entries = sorted(portadas["municipios"].items())
        for index, (cut, data) in enumerate(entries):
            marker = "," if index < len(entries) - 1 else ""
            handle.write(f'  "{cut}": ' + json.dumps(data, ensure_ascii=False, sort_keys=True) + marker + "\n")
        handle.write("}}\n")

def build(homes_path, checks_path, target, date):
    people = padron(HERE.parent / "padrones/padron.csv")
    sites, checks = load(homes_path), load(checks_path)
    cuts = {row["cut"] for row in people}
    if set(sites["municipios"]) != cuts:
        raise ValueError("La evidencia de portadas debe cubrir el padrón municipal completo.")
    for row in sites["municipios"].values():
        for test in row["pruebas"]:
            if test["estado"] == "verificada":
                keys = ("url_final", "identidad", "indicios", "enlaces")
                assert digest({key: test[key] for key in keys}) == test["huella"]
    for check in checks.values():
        if check["estado"] in {"verificada", "muestra reproducida"}:
            assert digest(check["proyeccion"]) == check["huella"]
    portals, samples, catalog = home_rows(sites, people, date)
    more_samples, more_sources = resource_rows(checks, people, date)
    samples.extend(more_samples)
    catalog.extend(more_sources)
    region_rows = list(coverage(portals, samples, checks))
    target.mkdir(parents=True, exist_ok=True)
    csv_out(target / "portales.csv", list(portals[0]), portals)
    csv_out(target / "muestras.csv", list(samples[0]),
            sorted(samples, key=lambda r: (r["cut"], r["familia"], r["estado"], r["fuente"], r["localizador"])))
    csv_out(target / "cobertura-regional.csv", list(region_rows[0]), region_rows)
    write_json(target / "fuentes.json", catalog)
    if homes_path.resolve() != (target / "evidencia-portadas.json").resolve():
        write_evidence(target / "evidencia-portadas.json", sites)
    if checks_path.resolve() != (target / "evidencia-muestras.json").resolve():
        write_json(target / "evidencia-muestras.json", dict(sorted(checks.items())))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portadas", type=Path, default=HERE / "evidencia-portadas.json")
    parser.add_argument("--muestras", type=Path, default=HERE / "evidencia-muestras.json")
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--fecha", default="2026-12-05")
    args = parser.parse_args()
    build(args.portadas, args.muestras, args.salida, args.fecha)

if __name__ == "__main__":
    main()
