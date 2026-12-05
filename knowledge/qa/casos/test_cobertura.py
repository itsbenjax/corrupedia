"""Regresiones para distinguir acceso, documentos, transferencias y pagos."""
import json
import tempfile
import unittest
from pathlib import Path

from knowledge.cobertura.generar import probada, validar_observacion


class CasosCobertura(unittest.TestCase):
    def setUp(self):
        self.cut = "13123"
        self.catalogo = {k: {"cut": self.cut, "estado": "muestra reproducida"} for k in ("egreso", "puente")}
        self.catalogo["indice"] = {"cut": self.cut, "estado": "verificada"}

    def validar(self, familia, estado, fuente, archivo, respaldos=()):
        validar_observacion(self.cut, familia, estado, fuente, archivo, self.catalogo, "página 9", respaldos)

    def test_indice_y_control_de_acceso(self):
        with self.assertRaises(ValueError):
            self.validar("obras", "muestra reproducida", "indice", "indice.md")
        with self.assertRaises(ValueError):
            self.validar("pago_contrato", "muestra reproducida", "egreso", "indice.md")
        for familia in ("pago_contrato", "obras", "transferencias_instrumentos"):
            with self.subTest(familia=familia), self.assertRaises(ValueError):
                self.validar(familia, "muestra reproducida", "egreso", "un-indice.json")
        self.assertFalse(probada("transparencia", "verificada"))
        self.assertFalse(probada("pago_contrato", "Pago no verificado"))

    def test_pago_necesita_referencias_coherentes_y_documentos(self):
        contrato = dict(sistema="S", organo_comprador="U", proceso="P", documento="C", ordenes=["OC-1"])
        ref = dict(fuente="puente", selector="página 1", sistema="S", organo_comprador="U", proceso="P",
                   tipo="codigo_oc", valor="OC-1")
        movimiento = dict(fuente_pago="egreso", selector_pago="fila 9", respaldo_vinculo=ref,
                          etapa="pago ejecutado", moneda="CLP", organo_pagador="U", ejercicio=2025,
                          id_egreso="008", linea=1, importe="10.5")
        ficha = dict(cut=self.cut, contrato=contrato, moneda="CLP", movimientos=[movimiento], total_pagado="10.5")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "expediente.json"
            roles = {(self.cut, rol, fuente, p, selector) for rol, fuente, selector in (
                     ("pago_contrato", "egreso", "página 9"), ("egreso_ejecutado", "egreso", "fila 9"),
                     ("nexo_contrato", "puente", "página 1"))}
            def comprobar(respaldos=roles):
                p.write_text(json.dumps(ficha), encoding="utf-8")
                self.validar("pago_contrato", "muestra reproducida", "egreso", p, respaldos)
            comprobar()
            for faltante in roles:
                with self.subTest(falta=faltante[1]), self.assertRaises(ValueError):
                    comprobar(roles - {faltante})
            for cambio in (dict(etapa="adjudicada"), dict(respaldo_vinculo=dict(ref, valor="OC-8")),
                           dict(selector_pago=""), dict(fuente_pago="indice")):
                with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                    ficha["movimientos"] = [dict(movimiento, **cambio)]
                    comprobar()
            ficha["movimientos"] = [movimiento]
            ficha["total_pagado"] = "250"
            with self.assertRaises(ValueError):
                comprobar()
