"""Valida la proyección y la exclusión del pago sin acceso a la red."""

import csv
import json
import re
import sys
import unittest
from datetime import date
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[3]
sys.path.insert(0, str(RAIZ))

from knowledge.modelo.cruces import Contrato, pagos_documentados, vinculo_exacto


class MuestraRioClaro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.muestra = json.loads((CARPETA / "muestra-rio-claro.json").read_text(encoding="utf-8"))
        cls.fuentes = json.loads((CARPETA / "fuentes.json").read_text(encoding="utf-8"))

    def test_catalogo_y_selectores(self):
        muestra = self.muestra
        ids = {fuente["id"] for fuente in self.fuentes}
        self.assertEqual(len(ids), len(self.fuentes))
        for ref in (muestra["referencia_orden_de_pago"], muestra["contraste_ocds"],
                    muestra["alcance_busqueda_pago"]):
            self.assertIn(ref["fuente"], ids)
            self.assertTrue(ref["selector"].strip())
        for fuente in self.fuentes:
            self.assertRegex(fuente["huella"], re.compile(r"^[0-9a-f]{64}$"))
            self.assertEqual(fuente["fecha"], muestra["fecha_consulta"])
            self.assertIn(fuente["cut"], (muestra["cut"], ""))
            self.assertEqual(RAIZ / fuente["evidencia"], CARPETA / "evidencia.md")
        self.assertEqual(muestra["contraste_ocds"]["ocid"],
                         "ocds-70d2nz-" + muestra["codigo_licitacion"])
        self.assertLess(date.fromisoformat(muestra["referencia_orden_de_pago"]["fecha"]),
                        date.fromisoformat(muestra["alcance_busqueda_pago"]["fecha_sesion"]))

    def test_orden_observada_no_acredita_pago(self):
        muestra = self.muestra
        acto = muestra["referencia_orden_de_pago"]
        contrato = Contrato(muestra["sistema"], muestra["organo_comprador"],
                            muestra["codigo_licitacion"], "Decreto aprobatorio 3910/2023",
                            (muestra["codigo_oc"],))
        referencia = dict(fuente=acto["fuente"], selector=acto["selector"],
                          sistema=contrato.sistema, organo_comprador=contrato.organo_comprador,
                          proceso=contrato.proceso, tipo="codigo_oc", valor=muestra["codigo_oc"])
        self.assertTrue(vinculo_exacto(contrato, referencia))
        candidato = dict(moneda="CLP", etapa=acto["etapa"], respaldo_vinculo=referencia,
                         organo_pagador=None, ejercicio=None, id_egreso=None, linea=None,
                         importe=None, fuente_pago=None)
        esperado = ("Pago no verificado", None)
        self.assertEqual(pagos_documentados(contrato, [candidato], "CLP"), esperado)
        # Un decreto con OC conserva su etapa aunque se confunda su folio con un egreso.
        orden = dict(candidato, organo_pagador=contrato.organo_comprador,
                     ejercicio=acto["ejercicio_acto"], id_egreso=acto["folio"], linea="1",
                     importe="1", fuente_pago=acto["fuente"])
        self.assertEqual(pagos_documentados(contrato, [orden], "CLP"), esperado)
        self.assertEqual((muestra["estado_pago"], muestra["total_pagado"]), esperado)
        self.assertIsNone(muestra["egreso_ejecutado"])
        self.assertEqual(muestra["pagos"], [])
        with (CARPETA / "muestras.csv").open(encoding="utf-8", newline="") as f:
            (observacion,) = csv.DictReader(f)
        self.assertEqual((observacion["cut"], observacion["familia"], observacion["estado"]),
                         (muestra["cut"], "pago_contrato", "Pago no verificado"))


if __name__ == "__main__":
    unittest.main()
