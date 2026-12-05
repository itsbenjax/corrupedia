"""Casos sintéticos, sin personas ni expedientes reales. Ejecutar desde la raíz."""
import unittest
from datetime import date
from decimal import Decimal

from knowledge.modelo.cruces import (
    Contrato, estado_http, misma_licitacion, pagos_documentados, relacion_mandato, version_al_corte,
)


class CasosDeCruce(unittest.TestCase):
    def test_homonimos_en_dos_mandatos(self):
        a = dict(nombre="Autoridad de prueba", cargo="Concejal", inicio="2024-12-06",
                 sistema_autoridad="ejemplo", id_publico_autoridad="a", organo="municipio X")
        self.assertEqual(relacion_mandato(a, dict(a, id_publico_autoridad="b")), "revisión humana")
        self.assertEqual(relacion_mandato(a, dict(a, inicio="2020-12-06")), "revisión humana")
        self.assertEqual(relacion_mandato(a, dict(a, fin="2026-01-01")), "revisión humana")
        self.assertEqual(relacion_mandato(a, dict(a)), "mismo mandato")

    def test_url_caida_y_pantalla_de_acceso(self):
        self.assertEqual(estado_http(400), "caída")
        self.assertEqual(estado_http(302), "descubierta")
        self.assertEqual(estado_http(404), "caída")
        self.assertEqual(estado_http(403), "restringida")
        self.assertEqual(estado_http(200, acceso_restringido=True), "restringida")
        self.assertEqual(estado_http(200), "descubierta")
        self.assertEqual(estado_http(200, contenido_esperado=True), "descubierta")
        self.assertEqual(estado_http(200, contenido_esperado=True, acceso_restringido=True), "restringida")
        self.assertEqual(estado_http(200, contenido_esperado=True, acceso_restringido=False), "verificada")

    def test_documento_corregido_con_corte_historico(self):
        anterior = dict(expediente="X", id="D1", reemplaza=None, fecha="2025-01-01",
                        secuencia=1, fuente="documento A")
        nuevo = dict(anterior, id="D2", reemplaza="D1", fecha="2025-02-01", fuente="resolución B")
        self.assertEqual(version_al_corte([nuevo, anterior], date(2025,1,15)), anterior)
        self.assertEqual(version_al_corte([nuevo, anterior], date(2025,3,1)), nuevo)
        with self.assertRaises(ValueError):
            version_al_corte([anterior, dict(nuevo, reemplaza="D0")], date(2025,3,1))

    def test_pago_parcial_duplicado_y_etapas(self):
        contrato = Contrato("sistema X", "órgano X", "P", "C", ("OC1",))
        prueba = dict(fuente="documento oficial sintético", selector="línea 2", sistema="sistema X",
                      organo_comprador="órgano X", proceso="P", tipo="codigo_oc", valor="OC1")
        base = dict(contrato=contrato, moneda="CLP", importe="40", etapa="pago ejecutado",
                    respaldo_vinculo=prueba, fuente_pago="recibo A",
                    organo_pagador="entidad X", ejercicio="2025", id_egreso="E8", linea="1")
        registros = [base, dict(base, fuente_pago="libro mayor", id_egreso=" e8 ", ejercicio=2025, linea=1), dict(base, etapa="factura"),
                     dict(base, etapa="transferencia recibida"), dict(base, respaldo_vinculo=dict(prueba, organo_comprador="órgano Y")),
                     dict(base, id_egreso="E9", importe="20"), dict(base, moneda="USD")]
        # Contrato sintético por 100 CLP. Dos pagos documentados suman 60 CLP.
        self.assertEqual(pagos_documentados(contrato, registros, "CLP"), ("Pagos documentados", Decimal("60")))
        self.assertEqual(pagos_documentados(contrato, [dict(base, etapa="recepción conforme")], "CLP"),
                         ("Pago no verificado", None))
        for referencia in ("mismo proveedor y glosa", dict(prueba, selector=""), dict(prueba, valor="OC2"),
                           dict(prueba, tipo="codigo_licitacion", valor="P")):
            self.assertEqual(pagos_documentados(contrato, [dict(base, respaldo_vinculo=referencia)], "CLP"),
                             ("Pago no verificado", None))
        with self.assertRaises(ValueError):
            pagos_documentados(contrato, [base, dict(base, importe="41")], "CLP")

    def test_folios_ambiguos_y_orden_mal_tipificada(self):
        with self.assertRaises(ValueError):
            Contrato("X", "Órgano", "P", "C", "OC-123")
        c = Contrato("X", "Órgano", "P", "C", ["OC-123"])
        prueba = dict(fuente="comprobante", selector="fila 5", sistema="X", organo_comprador="Órgano",
                      proceso="P", tipo="codigo_oc", valor="OC-123")
        m = dict(moneda="CLP", importe="100", etapa="pago ejecutado", respaldo_vinculo=prueba,
                 fuente_pago="tesorería", organo_pagador="Órgano", ejercicio=2026, id_egreso="0008", linea="01")
        for variante in (dict(id_egreso=8), dict(id_egreso="00-08"), dict(id_egreso="00\u200b08"),
                         dict(organo_pagador="Organo"), dict(id_egreso="08\u3164"),
                         dict(id_egreso="\u043008"), dict(id_egreso="\u066008")):
            with self.subTest(variante=variante), self.assertRaises(ValueError):
                pagos_documentados(c, [m, dict(m, **variante)], "CLP")
        with self.assertRaises(ValueError):
            pagos_documentados(c, [dict(m, importe="12.875.443")], "CLP")
        with self.assertRaises(ValueError):
            pagos_documentados(c, [dict(m, importe=10.3)], "CLP")
        for omitido in (dict(importe=0), dict(fuente_pago=" "), dict(fuente_pago=True), dict(respaldo_vinculo=dict(prueba, valor="OC-12")),
                        dict(contrato=Contrato("X", "Órgano", "P2", "C2"))):
            self.assertEqual(pagos_documentados(c, [dict(m, **omitido)], "CLP"), ("Pago no verificado", None))

    def test_recinto_y_comprador_insuficientes(self):
        a = dict(sistema="Mercado Público", organo_comprador="X", codigo_licitacion="X-10", recinto="P")
        self.assertFalse(misma_licitacion(a, dict(a, codigo_licitacion="X-11")))
        self.assertFalse(misma_licitacion(a, dict(a, organo_comprador="Y")))
        self.assertFalse(misma_licitacion({}, {}))
        self.assertTrue(misma_licitacion(a, dict(a, recinto="Nombre actualizado")))


if __name__ == "__main__":
    unittest.main()
