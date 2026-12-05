"""Reglas mínimas para enlazar evidencia. Las claves deben proceder de las fuentes."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import re
import unicodedata


def misma_licitacion(a, b):
    """Ambos documentos deben identificar la misma licitación y la entidad compradora."""
    campos = ("sistema", "organo_comprador", "codigo_licitacion")
    return all(isinstance(a.get(k), str) and a[k].strip() and a[k] == b.get(k) for k in campos)


def relacion_mandato(a, b):
    """Un nombre y un cargo pueden repetirse incluso dentro del mismo organismo."""
    campos = ("sistema_autoridad", "id_publico_autoridad", "organo", "cargo", "inicio")
    if not all(a.get(k) and a[k] == b.get(k) for k in campos):
        return "revisión humana"
    if a.get("fin") != b.get("fin"):
        return "revisión humana"
    return "mismo mandato"


def estado_http(status, contenido_esperado=False, acceso_restringido=None):
    """Se requiere lectura de contenido y comprobación explícita de la pantalla de acceso."""
    if acceso_restringido or status in (401, 403, 407, 429, 451):
        return "restringida"
    if 400 <= status < 600:
        return "caída"
    if 200 <= status < 300 and contenido_esperado and acceso_restringido is False:
        return "verificada"
    return "descubierta"


def version_al_corte(versiones, corte):
    """Dentro de un mismo expediente ordena sustituciones expresas con fecha y evidencia."""
    candidatas = sorted((v for v in versiones if date.fromisoformat(v["fecha"]) <= corte),
                        key=lambda v: (v["fecha"], v["secuencia"]))
    vigente = None
    vistos = set()
    for v in candidatas:
        if (not v["fuente"] or not v["id"] or v["id"] in vistos
                or v["reemplaza"] != (vigente["id"] if vigente else None)
                or (vigente and v["expediente"] != vigente["expediente"])):
            raise ValueError("Cadena documental ambigua o incompleta")
        vistos.add(v["id"])
        vigente = v
    return vigente


@dataclass(frozen=True)
class Contrato:
    sistema: str
    organo_comprador: str
    proceso: str
    documento: str
    ordenes: tuple = ()

    def __post_init__(self):
        if not isinstance(self.ordenes, (tuple, list)) or any(
                not isinstance(oc, str) or not oc or oc.strip() != oc for oc in self.ordenes):
            raise ValueError("Las órdenes deben ser una colección de códigos exactos")
        object.__setattr__(self, "ordenes", tuple(self.ordenes))


def clave_contable(valor):
    # Los folios se conservan como texto para mantener ceros iniciales.
    if type(valor) not in (str, int):
        return ""
    texto = unicodedata.normalize("NFC", str(valor)).strip().upper()
    if any(unicodedata.category(c) in ("Cf", "Cc") for c in texto):
        raise ValueError("Carácter invisible en una clave: conciliar con el emisor")
    if any(not (c.isascii() or (c.isalpha() and "LATIN" in unicodedata.name(c, "")) or c in "–— ")
           for c in texto):
        raise ValueError("Alfabeto o carácter ambiguo en una clave: cotejar la grafía del emisor")
    return texto


def indicio_variante(clave):
    """Detecta variantes ambiguas para revisión. Esta forma nunca se usa para unir."""
    partes = []
    for valor in clave:
        letras = "".join(c for c in unicodedata.normalize("NFKD", valor) if c.isalnum())
        partes.append(re.sub(r"[0-9]+", lambda m: m[0].lstrip("0") or "0", letras))
    return tuple(partes)


def vinculo_exacto(contrato, referencia):
    if not isinstance(referencia, dict):
        return False
    if not all(isinstance(referencia.get(k), str) and referencia[k].strip() for k in
               ("fuente", "selector", "sistema", "organo_comprador", "proceso", "tipo", "valor")):
        return False
    if (referencia["sistema"], referencia["organo_comprador"], referencia["proceso"]) != (
            contrato.sistema, contrato.organo_comprador, contrato.proceso):
        return False
    if referencia["tipo"] == "numero_contrato":
        return referencia["valor"] == contrato.documento
    return referencia["tipo"] == "codigo_oc" and referencia["valor"] in contrato.ordenes


def pagos_documentados(contrato, movimientos, moneda):
    """Suma solo egresos con clave contractual documentada y línea de pago canónica.

    El llamador concilia el identificador de tesorería antes de integrar fuentes.
    Sin clave de egreso, el movimiento queda pendiente de revisión.
    """
    if not isinstance(contrato, Contrato) or not all((contrato.sistema, contrato.organo_comprador,
            contrato.proceso, contrato.documento, moneda)):
        raise ValueError("Falta identificar el contrato o la moneda")
    vistos = {}
    variantes = {}
    for m in movimientos:
        if (m.get("contrato", contrato) != contrato or m.get("moneda") != moneda or m.get("etapa") != "pago ejecutado"
                or not vinculo_exacto(contrato, m.get("respaldo_vinculo"))
                or not isinstance(m.get("fuente_pago"), str) or not m["fuente_pago"].strip()):
            continue
        clave = tuple(clave_contable(m.get(k)) for k in ("organo_pagador", "ejercicio", "id_egreso", "linea"))
        if not all(clave) or m.get("importe") is None:
            continue
        if type(m["importe"]) not in (int, str, Decimal):
            raise ValueError("El importe debe conservar precisión decimal")
        try:
            importe = Decimal(str(m["importe"]))
        except InvalidOperation as exc:
            raise ValueError("Importe sin normalización decimal documentada") from exc
        if not importe.is_finite() or importe < 0:
            raise ValueError("Reverso o importe inválido: conciliar antes de sumar")
        if importe == 0:
            continue
        indicio = indicio_variante(clave)
        if variantes.setdefault(indicio, clave) != clave:
            raise ValueError("Posibles variantes de un mismo egreso: conciliar folio y línea en origen")
        if clave in vistos and vistos[clave] != importe:
            raise ValueError("Dos importes para la misma línea de egreso")
        vistos[clave] = importe
    if not vistos:
        return "Pago no verificado", None
    return "Pagos documentados", sum(vistos.values(), Decimal("0"))
