import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ventanas as v  # noqa: E402


class SesionesDeDesktop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "a" / "b"
        self.dir.mkdir(parents=True)
        self.parches = [mock.patch.object(v, "DESKTOP_SESIONES", self.tmp.name), mock.patch.object(v, "ES_MAC", True)]
        for p in self.parches:
            p.start()

    def tearDown(self):
        for p in self.parches:
            p.stop()
        self.tmp.cleanup()

    def escribir(self, local, cli, archivada=False):
        (self.dir / f"{local}.json").write_text(json.dumps(
            {"sessionId": local, "cliSessionId": cli, "isArchived": archivada}), encoding="utf-8")

    def test_busca_el_id_local(self):
        self.escribir("local_1", "11111111-aaaa")
        self.assertEqual(v.sesion_de_desktop("11111111-aaaa"), "local_1")
        self.assertEqual(v.sesion_de_desktop("22222222-bbbb"), "")
        self.assertEqual(v.sesion_de_desktop("../x"), "")

    def test_archivadas_y_borradas_salen_de_la_lista(self):
        self.escribir("local_1", "11111111-aaaa")
        self.escribir("local_2", "22222222-bbbb", archivada=True)
        ix = v.IndiceDesktop(cada=0)
        self.assertEqual(ix.ocultas(1.0), {"22222222-bbbb"})  # la de terminal ("33333333-cccc") no se toca
        (self.dir / "local_1.json").unlink()                  # se borró en la app
        self.escribir("local_3", "33333333-cccc")
        self.assertEqual(ix.ocultas(2.0), {"11111111-aaaa", "22222222-bbbb"})

    def test_sin_archivos_no_oculta_nada(self):
        self.assertEqual(v.IndiceDesktop(cada=0).ocultas(1.0), set())


if __name__ == "__main__":
    unittest.main()
