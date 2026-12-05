"""Valida el corte local. Las opciones de caché reproducen muestras desde los originales."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from knowledge.catalogo.compilar import K, ROOT, fuentes, serializar
from knowledge.cobertura.generar import FAMILIAS, leer, probada, productos


def exigir(condicion, motivo):
    if not condicion:
        raise ValueError(motivo)


def huella(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def json_canonico(objeto):
    return hashlib.sha256(json.dumps(objeto, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def integridad(catalogo):
    exigir((K/"catalogo/fuentes.csv").read_bytes() == serializar(catalogo), "Catálogo desactualizado")
    esperados = productos(catalogo)
    for ruta, datos in esperados.items():
        exigir(ruta.is_file() and ruta.read_bytes() == datos.encode(), f"Regenerar {ruta.relative_to(ROOT)}")
    actual = set((K/"territorio/municipalidades").rglob("fuentes.yml"))
    exigir(actual == {p for p in esperados if p.suffix == ".yml"} and len(actual) == 345,
           "Conjunto de manifiestos distinto al del padrón")
    padr = K/"territorio/padrones"
    version = json.loads((padr/"evidencia-2026-12-05.json").read_text())
    exigir(huella(padr/"padron.csv") == version["padron"]["sha256_proyeccion"], "Cambió el padrón")
    base = K/"territorio/sinim/2025"
    piloto = leer(base/"piloto.csv")
    exigir(len(piloto) == 1 and piloto == [r for r in leer(base/"13.csv") if r["cut"] == "13123"],
           "El piloto SINIM no coincide con la región 13")
    mapa = json.loads((K/"territorio/cartografia/corte-2026-12-05.json").read_text())
    for clave, item in [("claves", mapa["claves"]), *mapa["poligonos"].items()]:
        exigir(item["sha256_proyeccion"] == json_canonico(item["proyeccion"])
               == catalogo["territorio-mop-dpa-"+clave+"-2018"]["huella"], "Huella de cartografía " + clave)
    municipios = leer(K/"cobertura/municipios.csv")
    regional = leer(K/"cobertura/regiones.csv")
    exigir(len(regional) == 16 * len(FAMILIAS) and len({r["cut"] for r in municipios}) == 345,
           "Dimensiones de la matriz")
    for r in regional:
        grupo = [m for m in municipios if m["region_cut"] == r["region_cut"]]
        exigir(int(r["denominador"]) == len(grupo) and int(r["probadas"]) ==
               sum(probada(r["familia"], m[r["familia"]]) for m in grupo), "Numerador o denominador regional")
    for f in actual:
        m = json.loads(f.read_text())
        exigir(m["fuentes"] and f.parent.name == m["municipio_cut"] and f.parent.parent.name == m["region_cut"],
               "Manifiesto vacío o CUT incorrecto")
        for dato in m["fuentes"]:
            exigir(dato["fuente"] in catalogo and dato["localizador"].strip(), "Falta fuente o selector")
    print(f"{len(catalogo)} fuentes, {len(actual)} manifiestos y {len(regional)} filas región/familia cotejados.")


def organos():
    general = K/"cobertura/organismos-cplt.csv"
    codigos = {r["codigo_cplt"] for r in leer(general)}
    exigir(len(codigos) == len(leer(general)) == 1304 and huella(general) ==
           "3aa601c7ceb9cde24083898370893a245d93ab4886f7a2b3bc6236c592b87e7b", "Corte general CPLT")
    seleccion = set()
    for sector in ("ejecutivo", "gore", "fiscalizacion"):
        carpeta = K/"dominios"/sector
        archivos = {huella(p) for p in carpeta.glob("*.csv")}
        for f in json.loads((carpeta/"fuentes.json").read_text()):
            if f["estado"] == "muestra reproducida":
                exigir(f["huella"] in archivos, "Falta proyección de " + f["id"])
        seleccion.update(r["codigo_cplt"] for r in leer(carpeta/"directorio-cplt.csv"))
    seleccion.update(r["codigo_cplt"] for r in leer(K/"dominios/transparencia/2026-12-05/directorio.csv"))
    exigir(len(seleccion) == 804 and seleccion <= codigos, "Correspondencias institucionales")
    compra = leer(K/"dominios/compras/territorial/totales-2025.csv")
    exigir(len(compra) == len({r["cut"] for r in compra}) == 330, "Agregados de compradores")
    instrumentos = leer(K/"dominios/transferencias/muestras.csv")
    exigir(all(r["familia"] == "transferencias_instrumentos" for r in instrumentos),
           "Un instrumento se clasificó como transferencia anual agregada")


def ejecutar(*args):
    subprocess.run([sys.executable, "-B", *map(str, args)], cwd=ROOT, check=True)


def regresiones():
    for ruta, minimo in [(K/"qa/casos", 8), (K/"territorio/portales", 7)]:
        suite = unittest.TestLoader().discover(str(ruta), pattern="test_*.py")
        exigir(suite.countTestCases() >= minimo, f"Descubrimiento incompleto en {ruta}")
        exigir(unittest.TextTestRunner().run(suite).wasSuccessful(), f"Regresión en {ruta}")
    ejecutar(K/"dominios/compras/verificar.py", "--probar-guardas")
    for receta in ("dominios/compras/territorial/verificar.py",
                   "dominios/gasto/pagos/verificar.py", "territorio/documentos/verificar.py",
                   "dominios/elecciones/municipales/mandatos-2024/verificar.py",
                   "dominios/autoridades/evidencia/verificar.py", "dominios/transferencias/verificar.py"):
        ejecutar(K/receta)


def enlaces_y_carriles():
    for documento in [ROOT/"README.md", ROOT/"docs/mvp.md", *K.rglob("*.md")]:
        prosa = re.sub(r"```[^\n]*\n.*?\n```", "", documento.read_text(encoding="utf-8"), flags=re.S)
        for destino in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", prosa):
            enlace = urlsplit(destino.strip("<>"))
            if not enlace.scheme and not enlace.netloc and enlace.path:
                ruta = (documento.parent / unquote(enlace.path)).resolve()
                exigir(ruta.is_relative_to(ROOT) and ruta.exists(), f"Enlace local sin destino en {documento.name}: {destino}")
    carriles = leer(K/"control/carriles.csv")
    exigir(len({r["id_ejecucion"] for r in carriles}) == len(carriles), "Ejecución de carril duplicada")
    for r in carriles:
        exigir(all(v.strip() for v in r.values()), "Registro de carril incompleto")
        for campo in ("artefacto", "evidencia"):
            exigir((ROOT/r[campo]).exists(), "Falta archivo de carril: " + r[campo])
    print(f"{len(carriles)} ejecuciones registradas. Enlaces internos cotejados.")


def proteccion():
    prohibidas = {".pdf", ".xls", ".xlsx", ".zip", ".7z", ".sqlite", ".db", ".env", ".pem", ".key"}
    # Los códigos BIP se validan como códigos de proyecto en la proyección de su dominio.
    patron = re.compile(r"(?<!\d)\d{1,2}\.\d{3}\.\d{3}-[0-9kK]\b|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}")
    for ruta in K.rglob("*"):
        if not ruta.is_file() or "__pycache__" in ruta.parts:
            continue
        exigir(ruta.suffix.lower() not in prohibidas and ruta.name != ".env", f"Formato prohibido: {ruta}")
        exigir(not patron.search(ruta.read_text(encoding="utf-8")), f"Revisar posible dato sensible: {ruta.name}")
    print("Se verificaron los formatos y patrones acotados de privacidad.")


def originales(args):
    if args.cache_compras:
        ejecutar(K/"dominios/compras/verificar.py", "--cache", args.cache_compras)
    if args.fragmento_bip:
        with tempfile.TemporaryDirectory() as d:
            destino = Path(d)/"bip.csv"
            ejecutar(K/"dominios/obras/muestra_bip.py", "--fragmento", args.fragmento_bip, "--salida", destino)
            exigir(destino.read_bytes() == (K/"dominios/obras/postulaciones-2026.csv").read_bytes(), "BIP de origen")
    if args.html_cplt and args.xlsx_cplt:
        with tempfile.TemporaryDirectory() as d:
            ejecutar(K/"dominios/transparencia/proyectar.py", "--html", args.html_cplt,
                     "--xlsx", args.xlsx_cplt, "--salida", d)
            for p in Path(d).glob("*.csv"):
                exigir(p.read_bytes() == (K/"dominios/transparencia/2026-12-05"/p.name).read_bytes(), p.name)
            with args.html_cplt.open("rb") as html:
                proyeccion = subprocess.check_output([sys.executable, "-B", K/"dominios/ejecutivo/proyectar.py",
                                                      "cplt-todos"], stdin=html)
            exigir(proyeccion == (K/"cobertura/organismos-cplt.csv").read_bytes(), "Directorio CPLT de origen")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for nombre in ("cache-compras", "fragmento-bip", "html-cplt", "xlsx-cplt"):
        p.add_argument("--"+nombre, type=lambda valor: Path(valor).resolve())
    args = p.parse_args()
    if bool(args.html_cplt) != bool(args.xlsx_cplt):
        p.error("Indique el HTML y el XLSX del CPLT juntos")
    catalogo = fuentes()
    integridad(catalogo)
    organos()
    regresiones()
    enlaces_y_carriles()
    proteccion()
    originales(args)
    print("QA del corte completado.")
