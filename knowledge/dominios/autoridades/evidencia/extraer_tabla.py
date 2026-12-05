"""Proyecta una tabla de Transparencia Activa (HTML) a CSV.

Uso: python3 -I extraer_tabla.py <id_tabla> <archivo.html> [--solo-total] [--minimo N]

Sin --solo-total escribe «tabla,descripcion,fecha,enlace» y falla si hay menos de N filas (por omisión 1) o si
algún enlace no apunta al gestor documental municipal. Con --solo-total escribe «tabla,total» y no copia filas
(para tablas cuyas descripciones nombran a funcionarios); falla si el total no aparece en la página.
Códigos de salida: 0 correcto; 8 la página no tiene la estructura esperada. Solo usa la biblioteca estándar.
"""
import csv
import html
import re
import sys

ENLACE = re.compile(r"^http://firma\.providencia\.cl/dsign/cgi/sdoc\.exe/sdoc/document\?id=[A-Za-z0-9%]+$")


def limpio(fragmento):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", fragmento))).strip()


def fallar(mensaje):
    sys.stderr.write("extraer_tabla: " + mensaje + "\n")
    sys.exit(8)


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        fallar("faltan argumentos")
    tabla, ruta = args[0], args[1]
    solo_total = "--solo-total" in args
    minimo = int(args[args.index("--minimo") + 1]) if "--minimo" in args else 1
    texto = open(ruta, encoding="utf-8", errors="replace").read()
    if re.search(r"(?i)captcha|access denied|acceso denegado", texto):
        fallar("la página parece un control de acceso; no se procesa")
    texto = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", texto)
    total = re.search(r"Mostrando documentos:\s*\d+-\d+ de un total de (\d+)", texto)
    if solo_total:
        if not total:
            fallar("no aparece el total de documentos en la tabla %s" % tabla)
        salida = csv.writer(sys.stdout, lineterminator="\n")
        salida.writerow(["tabla", "total"])
        salida.writerow([tabla, total.group(1)])
        return
    filas = []
    for bloque in re.findall(r"(?is)<table.*?</table>", texto):
        for fila in re.findall(r"(?is)<tr.*?</tr>", bloque):
            celdas = re.findall(r"(?is)<td[^>]*>(.*?)</td>", fila)
            if len(celdas) != 3:
                continue
            enlaces = re.findall(r'href="([^"]+)"', celdas[2])
            if not enlaces:
                continue
            enlace = html.unescape(enlaces[0])
            if not ENLACE.match(enlace):
                continue
            filas.append([tabla, limpio(celdas[0]), limpio(celdas[1]), enlace])
    if len(filas) < minimo:
        fallar("la tabla %s tiene %d filas válidas; se esperaban al menos %d" % (tabla, len(filas), minimo))
    if total and int(total.group(1)) < len(filas):
        fallar("el total informado es menor que las filas leídas en la tabla %s" % tabla)
    salida = csv.writer(sys.stdout, lineterminator="\n")
    salida.writerow(["tabla", "descripcion", "fecha", "enlace"])
    salida.writerows(filas)


main()
