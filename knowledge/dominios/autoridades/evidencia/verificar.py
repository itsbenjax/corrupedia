"""Comprobaciones locales del carril «autoridades». No usa la red.

Uso (desde la raíz del repositorio):  python3 knowledge/dominios/autoridades/evidencia/verificar.py

Comprueba la coherencia interna de lo que está escrito en el repositorio. Que pase NO significa que el origen
esté cotejado: para eso se ejecuta reproducir.sh, que consulta las fuentes y falla si una huella cambió.
Sale con código 1 si alguna comprobación falla. Solo usa la biblioteca estándar.
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CARRIL = os.path.dirname(AQUI)
RAIZ = os.path.abspath(os.path.join(CARRIL, "..", "..", ".."))
PROY = os.path.join(AQUI, "proyecciones")
CONSULTAS = os.path.join(AQUI, "consultas")
METODOLOGIA = os.path.join(RAIZ, "knowledge", "metodologia")

CAMPOS = ["id", "organismo", "familia", "cut", "entrada", "endpoint", "metodo", "formato", "granularidad",
          "periodo", "paginacion", "limites", "licencia", "estado", "fecha", "huella", "evidencia",
          "responsable", "alternativa"]
ESTADOS = {"descubierta", "verificada", "muestra reproducida", "restringida", "caída", "sin fuente localizada"}
COLUMNAS_PROHIBIDAS = {"nombrepublicado", "nombre_publicado", "idregistrador", "idfuente", "profesiondeclarada",
                       "persona", "personaid", "rut", "run", "direccion", "estadocivil"}
RUN = re.compile(r"(?<![\w.])\d{1,2}\.?\d{3}\.?\d{3}-[\dkK](?![\w])")
# 32 hexadecimales sueltos: la forma del identificador de persona del CPLT. Los registros de declaración
# (declaracion_<hex>) y las huellas SHA-256 (64 hex) no coinciden con este patrón.
CLAVE_PERSONA = re.compile(r"(?<![0-9a-fA-F_])[0-9a-f]{32}(?![0-9a-fA-F])")

fallos = []
hechas = 0


def comprobar(condicion, mensaje):
    global hechas
    hechas += 1
    if not condicion:
        fallos.append(mensaje)


def sha256(ruta):
    with open(ruta, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def archivos_del_carril():
    for base in (CARRIL, METODOLOGIA):
        for carpeta, _, nombres in os.walk(base):
            for n in nombres:
                if n.endswith((".md", ".json", ".csv", ".rq", ".sh", ".py", ".sha256")):
                    yield os.path.join(carpeta, n)


def huellas_registradas():
    h = {}
    with open(os.path.join(PROY, "HUELLAS.sha256"), encoding="utf-8") as f:
        for linea in f:
            if linea.strip():
                valor, nombre = linea.split()
                h[nombre] = valor
    return h


def prueba_huellas():
    h = huellas_registradas()
    csvs = sorted(n for n in os.listdir(PROY) if n.endswith(".csv"))
    comprobar(sorted(h) == csvs, "HUELLAS.sha256 no lista exactamente los CSV de proyecciones")
    for nombre, valor in h.items():
        ruta = os.path.join(PROY, nombre)
        comprobar(os.path.exists(ruta) and sha256(ruta) == valor, "La huella de %s no coincide con el archivo" % nombre)
    return h


def prueba_consultas():
    for n in sorted(os.listdir(CONSULTAS)):
        if not n.endswith(".rq"):
            continue
        texto = open(os.path.join(CONSULTAS, n), encoding="utf-8").read()
        m = re.match(r"#! columnas=(.*) minimo=(\d+)\n", texto)
        comprobar(bool(m), "%s no declara columnas ni mínimo" % n)
        if not m:
            continue
        cuerpo = "\n".join(l for l in texto.splitlines() if not l.startswith("#"))
        comprobar("correspondeA" not in cuerpo and "declaracionDe" not in cuerpo and "URIDeclarante" not in cuerpo,
                  "%s solicita un identificador de persona" % n)
        comprobar(not re.search(r"SELECT\s+\*", cuerpo, re.I), "%s usa SELECT *" % n)
        salida = os.path.join(PROY, n[:-3] + ".csv")
        comprobar(os.path.exists(salida), "Falta la proyección de %s" % n)
        if os.path.exists(salida):
            with open(salida, encoding="utf-8") as f:
                lineas = f.read().splitlines()
            comprobar(lineas[0] == m.group(1), "La cabecera de %s no es la declarada" % os.path.basename(salida))
            comprobar(len(lineas) - 1 >= int(m.group(2)), "%s tiene menos filas que el mínimo" % os.path.basename(salida))


def prueba_proyecciones_sin_datos_excluidos():
    for n in sorted(os.listdir(PROY)):
        if not n.endswith(".csv"):
            continue
        with open(os.path.join(PROY, n), encoding="utf-8") as f:
            cabecera = next(csv.reader(f))
        malas = [c for c in cabecera if c.lower() in COLUMNAS_PROHIBIDAS]
        comprobar(not malas, "%s tiene columnas excluidas: %s" % (n, malas))
    for ruta in archivos_del_carril():
        if os.path.abspath(ruta) == os.path.abspath(__file__):
            continue
        texto = open(ruta, encoding="utf-8", errors="replace").read()
        rel = os.path.relpath(ruta, RAIZ)
        comprobar(not RUN.search(texto), "%s contiene un patrón de RUN" % rel)
        comprobar(not CLAVE_PERSONA.search(texto), "%s contiene 32 hexadecimales sueltos (posible clave de persona)" % rel)
        comprobar("/persona/" not in texto or ruta.endswith("reproducir.sh"), "%s contiene una URI de persona" % rel)


def prueba_fuentes(h):
    fuentes = json.load(open(os.path.join(CARRIL, "fuentes.json"), encoding="utf-8"))
    comprobar(isinstance(fuentes, list) and len(fuentes) > 0, "fuentes.json no es una lista con elementos")
    ids = [x.get("id") for x in fuentes]
    comprobar(len(ids) == len(set(ids)), "fuentes.json tiene ID repetidos")
    documentos = set()
    with open(os.path.join(PROY, "ta-documentos.csv"), encoding="utf-8") as f:
        documentos = {r["sha256"] for r in csv.DictReader(f)}
    conocidas = set(h.values()) | documentos
    for x in fuentes:
        i = x.get("id", "?")
        comprobar(list(x) == CAMPOS, "%s no tiene exactamente los campos del contrato, en orden" % i)
        comprobar(str(i).startswith("AUT-"), "%s no lleva el prefijo del carril" % i)
        comprobar(x.get("estado") in ESTADOS, "%s tiene un estado fuera del contrato" % i)
        comprobar(re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("fecha", "")) is not None, "%s no tiene fecha ISO" % i)
        comprobar(re.fullmatch(r"(\d{5})?", x.get("cut", "x")) is not None, "%s tiene un CUT mal formado" % i)
        comprobar(re.fullmatch(r"([0-9a-f]{64})?", x.get("huella", "x")) is not None, "%s tiene una huella mal formada" % i)
        comprobar(os.path.exists(os.path.join(RAIZ, x.get("evidencia", "?"))), "%s apunta a evidencia inexistente" % i)
        comprobar(bool(x.get("licencia")), "%s no declara licencia ni su estado" % i)
        comprobar(bool(x.get("responsable")) and bool(x.get("alternativa")), "%s no tiene responsable o alternativa" % i)
        if x.get("estado") in ("muestra reproducida", "verificada"):
            comprobar(x.get("huella") in conocidas, "%s está %s y su huella no es de una proyección registrada" % (i, x.get("estado")))
        if x.get("estado") in ("restringida", "sin fuente localizada", "descubierta"):
            comprobar(x.get("huella") == "", "%s no debería tener huella en estado %s" % (i, x.get("estado")))
    return set(ids)


def recorrer(nodo):
    if isinstance(nodo, dict):
        yield nodo
        for v in nodo.values():
            for d in recorrer(v):
                yield d
    elif isinstance(nodo, list):
        for v in nodo:
            for d in recorrer(v):
                yield d


def prueba_ejemplos(h, ids):
    real = json.load(open(os.path.join(CARRIL, "ejemplos", "ficha-real-mandato.json"), encoding="utf-8"))
    comprobar("FICHA INTERNA" in real.get("_rotulo", "") and "NO ES UN PERFIL PUBLICABLE" in real.get("_rotulo", ""),
              "El ejemplo real no está rotulado como ficha interna no publicable")
    comprobar(real["titular"]["nombre"]["valor"] is None, "El ejemplo real guarda el nombre del titular")
    comprobar(real["titular"]["identificador_persona"]["valor"] is None, "El ejemplo real guarda un identificador de persona")
    comprobar(real["estudios"]["valor"] is None, "El ejemplo real guarda estudios de una persona")
    comprobar(real["trayectoria"]["valor"] == [], "El ejemplo real guarda trayectoria de una persona")
    comprobar(all(f in ids for f in real["fuentes"]), "El ejemplo real cita fuentes que no están en fuentes.json")
    trazas = 0
    for d in recorrer(real):
        if "evidencia" in d and "huella_proyeccion" in d:
            trazas += 1
            nombre = os.path.basename(d["evidencia"])
            comprobar(os.path.exists(os.path.join(RAIZ, d["evidencia"])), "Traza con evidencia inexistente: %s" % d["evidencia"])
            comprobar(h.get(nombre) == d["huella_proyeccion"], "Traza con huella que no coincide: %s" % nombre)
            comprobar(bool(d.get("selector")) and bool(d.get("fecha_consulta")), "Traza sin selector o sin fecha: %s" % nombre)
    comprobar(trazas >= 15, "El ejemplo real tiene menos trazas de las esperadas")
    for clave in ("organismo", "cargo", "calidad", "fechas", "investidura", "declaraciones", "agenda_lobby",
                  "vinculos", "actos_del_cargo", "subrogancias", "organo_relacionado"):
        comprobar(clave in real, "El ejemplo real no tiene el campo %s" % clave)
    comprobar(all(v["estado"] in ("confirmado_mandato", "pendiente_clave") for v in real["vinculos"]),
              "El ejemplo real usa un vínculo que no es por mandato")
    sint = json.load(open(os.path.join(CARRIL, "ejemplos", "ficha-sintetica.json"), encoding="utf-8"))
    comprobar("SINTÉTICO" in sint.get("_rotulo", "") and "INVENTADOS" in sint.get("_rotulo", ""),
              "El ejemplo sintético no está rotulado")
    comprobar(all(f.startswith("SINT-") for f in sint["fuentes"]), "El ejemplo sintético cita fuentes reales")


def ejecutar_extractor(html_texto, *args):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_texto)
        ruta = f.name
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, "extraer_tabla.py"), "99", ruta] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        return r.returncode, r.stdout
    finally:
        os.unlink(ruta)


def prueba_extractor():
    fila = ('<tr><td>Documento de prueba</td><td>01-01-2026</td><td><a href="%s">ver</a></td></tr>')
    buena = fila % "http://firma.providencia.cl/dsign/cgi/sdoc.exe/sdoc/document?id=abc%3D%3D"
    ajena = fila % "http://ejemplo.invalid/documento?id=abc"
    pagina = "<html>Mostrando documentos: 1-1 de un total de 1<table>%s</table></html>"
    codigo, salida = ejecutar_extractor(pagina % buena)
    comprobar(codigo == 0 and salida.count("\n") == 2, "El extractor no lee una tabla válida")
    codigo, _ = ejecutar_extractor(pagina % ajena)
    comprobar(codigo == 8, "El extractor acepta un enlace a otro dominio")
    codigo, _ = ejecutar_extractor("<html><table></table></html>")
    comprobar(codigo == 8, "El extractor no falla con una tabla vacía")
    codigo, _ = ejecutar_extractor("<html><table></table></html>", "--solo-total")
    comprobar(codigo == 8, "El extractor no falla cuando falta el total")
    codigo, salida = ejecutar_extractor(pagina % buena, "--solo-total")
    comprobar(codigo == 0 and salida.strip().endswith("99,1"), "El extractor no lee el total")
    codigo, _ = ejecutar_extractor("<html>Por favor resuelva el CAPTCHA</html>" + pagina % buena)
    comprobar(codigo == 8, "El extractor procesa una página de CAPTCHA")


def prueba_script():
    texto = open(os.path.join(AQUI, "reproducir.sh"), encoding="utf-8").read()
    codigo = "\n".join(l for l in texto.splitlines() if not l.lstrip().startswith("#"))
    comprobar(not re.search(r"diff[^\n]*\|\|\s*true", codigo), "reproducir.sh ignora el resultado de diff")
    comprobar("exit 4" in codigo, "reproducir.sh no falla cuando cambian las huellas")
    comprobar("url_effective" in codigo and "PERMITIDOS" in codigo, "reproducir.sh no comprueba el dominio final")
    comprobar("%PDF-" in codigo, "reproducir.sh no comprueba que el documento sea un PDF")
    comprobar("captcha" in codigo.lower(), "reproducir.sh no detecta una página de CAPTCHA")
    comprobar("correspondeA" not in codigo and "declaracionDe" not in codigo, "reproducir.sh solicita un identificador de persona")
    comprobar(" -k" not in codigo and "--insecure" not in codigo, "reproducir.sh desactiva la verificación TLS")
    r = subprocess.run(["sh", "-n", os.path.join(AQUI, "reproducir.sh")], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    comprobar(r.returncode == 0, "reproducir.sh tiene errores de sintaxis")
    r = subprocess.run(["sh", os.path.join(AQUI, "reproducir.sh"), PROY], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    comprobar(r.returncode == 2, "reproducir.sh acepta la carpeta registrada como salida de una comprobación")


def main():
    h = prueba_huellas()
    prueba_consultas()
    prueba_proyecciones_sin_datos_excluidos()
    ids = prueba_fuentes(h)
    prueba_ejemplos(h, ids)
    prueba_extractor()
    prueba_script()
    if fallos:
        print("FALLA: %d de %d comprobaciones" % (len(fallos), hechas))
        for f in fallos:
            print(" - " + f)
        sys.exit(1)
    print("Coherencia interna OK (%d comprobaciones). Origen no cotejado: ejecute reproducir.sh." % hechas)


if __name__ == "__main__":
    main()
