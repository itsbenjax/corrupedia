#!/usr/bin/env python3
"""Comprueba una cadena Cámara–BCN. No guarda respuestas ni imprime nombres."""
import hashlib
import json
import sys
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree

CAMARA = "https://opendata.camara.cl"
LEGADO = CAMARA + "/wscamaradiputados.asmx"
SERVICIOS = CAMARA + "/camaradiputados/WServices"
URLS = {
    "proyecto": SERVICIOS + "/WSLegislativo.asmx/retornarProyectoLey?prmNumeroBoletin=11179-13",
    "votacion": LEGADO + "/getVotacion_Detalle?prmVotacionID=22244",
    "asistencia": SERVICIOS + "/WSSala.asmx/retornarSesionAsistencia?prmSesionId=4327",
    "periodos": SERVICIOS + "/WSLegislativo.asmx/retornarPeriodosLegislativos",
    "historia": "https://www.bcn.cl/historiadelaley/nc/historia-de-la-ley/8153/",
    "bcn_votacion": "https://datos.bcn.cl/recurso/cl/proyecto-de-ley/11179-13/votacion/97355/datos.html",
    "publicacion": (
        "https://www.diariooficial.interior.gob.cl/publicaciones/2023/04/26/43536/01/2306561.pdf"
    ),
}
MAX_BYTES = 512 * 1024


def descargar():
    cache = {}
    for clave, url in URLS.items():
        solicitud = Request(url, headers={"User-Agent": "Corrupedia-source-check/1.0"})
        with urlopen(solicitud, timeout=20) as respuesta:
            datos = respuesta.read(MAX_BYTES + 1)
        if len(datos) > MAX_BYTES:
            raise ValueError(f"{clave}: supera el límite por respuesta")
        if any(marca in datos[:16000].lower() for marca in (
            b"cf-chl-", b"atom_challenge_redirect_url", b"<title>just a moment", b"<title>captcha"
        )):
            raise ValueError(f"{clave}: control de acceso")
        cache[clave] = datos
        time.sleep(0.5)
    return cache


def xml(datos, raiz):
    elemento = ElementTree.fromstring(datos)
    for nodo in elemento.iter():
        nodo.tag = nodo.tag.rsplit("}", 1)[-1]
    if elemento.tag != raiz:
        raise ValueError(f"Se esperaba la raíz XML {raiz}")
    return elemento


def uno(nodo, selector):
    registros = nodo.findall(selector)
    if len(registros) != 1:
        raise ValueError(f"{selector}: se esperaba un solo registro")
    return registros[0]


def proyectar(cache):
    proyecto = xml(cache["proyecto"], "ProyectoLey")
    votacion = xml(cache["votacion"], "Votacion")
    asistencia = xml(cache["asistencia"], "SesionSala")
    periodos = xml(cache["periodos"], "PeriodosLegislativosColeccion")
    periodo = uno(periodos, "PeriodoLegislativo[Id='10']")
    legislatura = uno(periodo, "Legislaturas/Legislatura[Numero='371']")
    autor = uno(proyecto, "Autores/ParlamentarioAutor/Diputado[Id='973']")
    voto = uno(votacion, "Votos/Voto/Diputado[DIPID='973']/..")
    presencia = uno(asistencia, "ListadoAsistencia/Asistencia/Diputado[Id='973']/..")
    historia = cache["historia"].decode("utf-8")
    for marcador in ('>11179-13</span>', 'numero_ley\\\":\\\"1191554',
                     'id="sub_2_nodo_3"', 'id="sub_3_nodo_2"', '26-04-2023'):
        if marcador not in historia:
            raise ValueError(f"Falta el marcador de Historia de la Ley {marcador!r}")
    bcn_voto = cache["bcn_votacion"].decode("utf-8")
    predicados = (
        ('rel="bcnnorms:createdBy"', 'resource="http://datos.bcn.cl/recurso/cl/organismo/camara-de-diputados"'),
        ('property="dc:date"', 'content="2023-04-11"'),
        ('property="bcnres:totalVotosAFavor"', 'content="127"'),
        ('property="bcnres:totalVotosEnContra"', 'content="14"'),
        ('property="bcnres:totalVotosSeAbstiene"', 'content="3"'),
    )
    for predicado, valor in predicados:
        if f"{predicado} {valor}" not in bcn_voto:
            raise ValueError(f"Cambió el valor RDFa de {predicado}")
    if not cache["publicacion"].startswith(b"%PDF-"):
        raise ValueError("Diario Oficial: el archivo no es PDF")
    muestra = {
        "proyecto": [proyecto.findtext("Id"), proyecto.findtext("NumeroBoletin")],
        "votacion": [votacion.findtext(campo) for campo in (
            "ID", "Boletin", "Sesion/ID", "Fecha", "TotalAfirmativos", "TotalNegativos",
            "TotalAbstenciones", "TotalDispensados"
        )],
        "asistencia": [asistencia.findtext("Id"), asistencia.findtext("Numero"),
                       str(len(asistencia.findall("ListadoAsistencia/Asistencia")))],
        "autor_voto_asistencia": [autor.findtext("Id"), voto.findtext("Opcion"),
                                 presencia.findtext("TipoAsistencia")],
        "periodo": [periodo.findtext("Id"), periodo.findtext("Nombre"),
                    legislatura.findtext("Id"), legislatura.findtext("Numero")],
        "diario_oficial": hashlib.sha256(cache["publicacion"]).hexdigest(),
    }
    esperado = {
        "proyecto": ["11694", "11179-13"],
        "votacion": ["22244", "11179-13", "4327", "2023-04-11T13:26:07", "127", "14", "3", "0"],
        "asistencia": ["4327", "17", "155"],
        "autor_voto_asistencia": ["973", "Afirmativo", "Asiste"],
        "periodo": ["10", "2022-2026", "55", "371"],
        "diario_oficial": "9c64d95a5274e51acaaba11a0844ff93cade8467f361ac350caaa3f7c28b2777",
    }
    if muestra != esperado:
        raise ValueError("La proyección difiere de la evidencia de 2026-12-05; cotejar versión y selectores")
    return muestra


if __name__ == "__main__":
    try:
        cache = descargar()
        print(json.dumps(proyectar(cache), ensure_ascii=False, indent=2))
        for nombre, respuesta in cache.items():
            print(f"{hashlib.sha256(respuesta).hexdigest()}  {nombre}")
    except (OSError, ValueError, ElementTree.ParseError) as error:
        print(f"Consulta detenida: {error}", file=sys.stderr)
        sys.exit(1)
