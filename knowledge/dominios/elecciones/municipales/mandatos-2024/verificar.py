"""Comprueba la proyección fechada desde la raíz del repositorio, sin red."""
import csv
import io
import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent.relative_to(Path.cwd())
evidence_path = folder / "evidencia.md"
evidence = evidence_path.read_text(encoding="utf-8")
prefix = "elecciones-municipales-2024-"
records = json.loads((folder / "fuentes.json").read_text(encoding="utf-8"))
sources = {source["id"]: source for source in records}
assert len(sources) == len(records), "ID de fuente repetido"
assert len({source["endpoint"] for source in records}) == len(records)

base_sources = json.loads((folder.parents[1] / "fuentes.json").read_text(encoding="utf-8"))
assert not set(sources).intersection(source["id"] for source in base_sources)
hashes = {
    prefix + key: digest
    for key, digest in re.findall(r"^\| ([a-z0-9-]+) \| [1-9]\d* \| ([a-f0-9]{64}) \|$", evidence, re.M)
}
assert hashes == {key: source["huella"] for key, source in sources.items()}
assert all(source["evidencia"] == evidence_path.as_posix() for source in records)

with Path("knowledge/territorio/padrones/padron.csv").open(encoding="utf-8", newline="") as file:
    padron = {row["cut"]: row for row in csv.DictReader(file)}

table = evidence.split("<!-- muestras:inicio -->")[1].split("<!-- muestras:fin -->")[0]
rows = []
keys = set()
for line in table.strip().splitlines()[2:]:
    cut, comuna, region, cargo, ter, rol, suffix, selector = (
        field.strip() for field in line.strip("|").split("|")
    )
    assert re.fullmatch(r"\d{5}", cut) and cut in padron, cut
    municipal = padron[cut]
    assert (municipal["comuna"], municipal["region"], municipal["municipio_cut"]) == (comuna, region, cut)
    assert municipal["municipalidad"], cut
    assert cargo in {"alcaldía", "concejalías"} and ter.startswith("TER ") and selector
    assert re.fullmatch(r"\d+-2024(?:-[A-Z]+)?", rol), rol
    key = (cut, "2024-10-26/27", cargo)
    assert key not in keys, key
    keys.add(key)
    source = sources[prefix + suffix]
    assert source["estado"] == "muestra reproducida" and source["cut"] == cut
    locator = (
        f"{municipal['municipalidad']} · {region} · {cargo} · elección {key[1]} · "
        f"ciclo 2024–2028 · {ter} · Rol {rol} · {selector} · vigencia posterior pendiente"
    )
    rows.append((cut, "mandato", source["estado"], source["id"], evidence_path.as_posix(), locator))

assert rows == sorted(rows), "Orden del CSV distinto al de la tabla"
assert len(rows) == 9 and len({cut for cut, _, _ in keys}) == 6
output = io.StringIO(newline="")
writer = csv.writer(output, lineterminator="\n")
writer.writerow(("cut", "familia", "estado", "fuente", "evidencia", "localizador"))
writer.writerows(rows)
projection = output.getvalue().encode("utf-8")
csv_path = folder / "muestras.csv"
if "--generar" in sys.argv[1:]:
    csv_path.write_bytes(projection)
assert csv_path.read_bytes() == projection, csv_path
print(f"{len(rows)} filas y {len(sources)} fuentes verificadas sin red")
