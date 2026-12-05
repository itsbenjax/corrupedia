"""Pruebas sin red del contrato de integración y del acceso acotado."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.robotparser import RobotFileParser

from auditar import Auditor, HERE, Page, family_links, identity, padron, public_reference, robots_allows
from generar import CHECKS, HOMES, build

def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

class AccessTests(unittest.TestCase):
    def test_identidad_requiere_organismo_y_controles(self):
        article = Page("<title>Página de Puchuncaví</title><p>Municipalidad de Puchuncaví</p>")
        official = Page("<title>Municipalidad de Puchuncaví</title>"
                        "<p>Concejo Municipal, ordenanzas municipales y permisos de circulación</p>"
                        "<img alt='Obras con apoyo de Argentina'>")
        parked = Page("<title>Municipalidad de Puchuncaví</title>"
                      "<p>Concejo municipal, alcaldía. Domain for sale</p>")
        self.assertNotEqual(identity(article, "Puchuncaví")[0], "verificada")
        self.assertEqual(identity(official, "Puchuncaví")[0], "verificada")
        self.assertEqual(identity(parked, "Puchuncaví")[0], "sitio reciclado o aparcado")

    def test_enlace_del_portal_no_equivale_a_documento(self):
        page = Page('<a href="/cuentas/">Cuenta Pública</a>'
                    '<a href="/descarga.pdf">Cuenta Pública 2024</a>'
                    '<a href="https://www.portaltransparencia.cl/PortalPdT/directorio/?org=MU001">'
                    '<img alt="Transparencia Activa"></a>'
                    '<a href="/con-token?token=no-publicar">Actas del Concejo</a>'
                    '<a href="http://192.0.2.1/spp/">Presupuesto</a>'
                    '<a href="https://www.youtube.com/channel/video">Actas del Concejo</a>'
                    '<a href="/component/banners/click/1">Transparencia</a>'
                    f'<a href="/obra/{"0" * 2}.{"0" * 3}.{"0" * 3}-0">Obras municipales</a>'
                    '<a href="/cuenta?rut=12345678%2D9">Cuenta Pública</a>')
        self.assertEqual(family_links(page, "https://municipio.cl/"), {
            "cuenta_publica": "https://municipio.cl/cuentas/",
            "transparencia": "https://www.portaltransparencia.cl/PortalPdT/directorio/?org=MU001",
        })

    def test_reglas_robots_con_comodin_y_precedencia(self):
        parser = RobotFileParser()
        parser.parse(["User-agent: *", "Disallow: /expedientes/*", "Allow: /expedientes/publicos$"])
        self.assertFalse(robots_allows(parser, "https://municipio.cl/expedientes/2025"))
        self.assertTrue(robots_allows(parser, "https://municipio.cl/expedientes/publicos"))
        self.assertFalse(robots_allows(parser, "https://municipio.cl/expedientes/publicos/1"))

    def test_403_robots_detiene_el_dominio(self):
        auditor = Auditor()
        calls = []
        def restricted(url, cap, group, delay=1):
            calls.append(url)
            return 403, {}, b"", ""
        auditor.request = restricted
        for url in ("https://www.municipio.cl/", "https://www.municipio.cl/ta",
                    "https://datos.municipio.cl/ta"):
            self.assertEqual(auditor.get(url)[-1], "robots HTTP 403")
        self.assertEqual(calls, ["https://www.municipio.cl/robots.txt"])

    def test_destinos_restringidos_no_se_consultan(self):
        auditor = Auditor()
        for url in ("https://www.portaltransparencia.cl/", "https://www.camara.cl/verDoc.aspx"):
            self.assertEqual(auditor.get(url)[1], [])
            self.assertIn("restringido", auditor.get(url)[-1])

class DataTests(unittest.TestCase):
    def test_cobertura_y_fuentes(self):
        root = HERE.parents[2]
        portals = read_csv(HERE / "portales.csv")
        municipalities = padron(HERE.parent / "padrones/padron.csv")
        self.assertEqual(len({row["cut"] for row in portals}), 345)
        self.assertEqual({row["cut"] for row in portals}, {row["cut"] for row in municipalities})
        self.assertNotIn("12202", {row["cut"] for row in portals})
        self.assertIn("12201", {row["cut"] for row in portals})
        self.assertEqual(len({row["region"] for row in portals}), 16)

        samples = read_csv(HERE / "muestras.csv")
        self.assertEqual(list(samples[0]), ["cut", "familia", "estado", "fuente", "evidencia", "localizador"])
        sources = json.loads((HERE / "fuentes.json").read_text())
        source_by_id = {row["id"]: row for row in sources}
        self.assertEqual(len(sources), len(source_by_id))
        self.assertEqual(len(sources), len({row["endpoint"] for row in sources}))
        for row in sources:
            self.assertTrue(row["periodo"])
            for field in ("entrada", "endpoint"):
                if row[field]:
                    self.assertTrue(public_reference(row[field]), row["id"])
        for sample in samples:
            self.assertIn(sample["fuente"], source_by_id)
            self.assertTrue((root / sample["evidencia"]).is_file())
            if sample["estado"] == "muestra reproducida":
                self.assertEqual(sample["evidencia"], CHECKS)
                self.assertTrue(sample["localizador"].startswith("documento |"))
                self.assertRegex(source_by_id[sample["fuente"]]["huella"], r"^[0-9a-f]{64}$")
            if sample["localizador"].startswith("ENLACE EN PORTADA"):
                self.assertEqual(sample["estado"], "descubierta")
                self.assertEqual(sample["evidencia"], HOMES)

    def test_generacion_reproducible(self):
        with TemporaryDirectory() as path:
            target = Path(path)
            build(HERE / "evidencia-portadas.json", HERE / "evidencia-muestras.json", target, "2026-12-05")
            for name in ("portales.csv", "muestras.csv", "cobertura-regional.csv", "fuentes.json"):
                self.assertEqual((target / name).read_bytes(), (HERE / name).read_bytes(), name)

if __name__ == "__main__":
    unittest.main()
