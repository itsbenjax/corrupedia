"""Proyecta los enlaces SUBTEL o una muestra DIPRES desde texto de la página 1."""
import argparse
import base64
import csv
import re
import sys


def sitios(texto):
    filas = []
    for renglon in texto.splitlines():
        clic = re.match(r"^(\d{1,2}) .+? (https://\S+) https://\S+\?idg=(\S+)$", renglon)
        if clic:
            orden, url, codificado = clic.groups()
            id_subtel = base64.b64decode(codificado).decode("utf-8")
            region = f"{int(id_subtel.rsplit('_', 1)[1]):02}"
            filas.append((orden, region, url))
    if {r[1] for r in filas} != {f"{i:02}" for i in range(1, 17)} or len(filas) != 16:
        raise ValueError("La tabla SUBTEL no aportó cada código regional una vez")
    return [("fila_subtel", "codigo_region", "url_gore_subtel"), *filas]


def inversion(texto):
    etiquetas = ["Tarapacá", "Antofagasta", "Atacama", "Coquimbo", "Valparaíso", "O'Higgins",
                 "Maule", "Biobío", "Araucanía", "Los Lagos", "Aysén", "Magallanes", "Santiago",
                 "Los Ríos", "Arica y P.", "Ñuble"]
    comun = [r"(?P<inicial>[\d.]+)", r"(?P<vigente>[\d.]+)", r"(?P<ejecutado>[\d.]+)"]
    patron = re.compile(r"^(.+?)\s+(?:[\d.]+ ){3}(?:[\d,]+ ){2}" + " ".join(comun)
                        + r" (?:[\d,]+ ){1}[\d,]+$", re.M)
    detectadas = {m[1]: m.groups()[1:] for m in patron.finditer(texto) if m[1] in etiquetas}
    if set(detectadas) != set(etiquetas) or "en $ miles" not in texto or "OCTUBRE 2025 - 2026" not in texto:
        raise ValueError("Cambió la cobertura, unidad o periodo de la tabla DIPRES")
    filas = [("regiones_detectadas", "etiqueta_dipres", "periodo", "unidad", "inicial", "vigente", "ejecutado")]
    for nombre in ("Antofagasta", "Magallanes", "Arica y P."):
        cifras = [int(v.replace(".", "")) for v in detectadas[nombre]]
        filas.append((len(detectadas), nombre, "2026-10", "miles CLP", *cifras))
    return filas


def acta_biobio(pagina):
    patron = r"Acta Sesión Ordinaria N°(20) de fecha (29-10-2026)\s*<i.*?</a>\s*<span[^>]*>Subido el (\d{2}/\d{2}/\d{4})</span>"
    actas = re.findall(patron, pagina, re.S)
    if len(actas) != 1:
        raise ValueError("Cambió la referencia a la sesión ordinaria 20 de 2026")
    return [("clase", "numero", "fecha_sesion", "fecha_subida"), ("ordinaria", *actas[0])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selector", choices=("sitios", "inversion", "acta-biobio"))
    args = parser.parse_args()
    selector = {"sitios": sitios, "inversion": inversion, "acta-biobio": acta_biobio}
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    csv.writer(sys.stdout, lineterminator="\n").writerows(selector[args.selector](sys.stdin.buffer.read().decode("utf-8", errors="replace")))


if __name__ == "__main__":
    main()
