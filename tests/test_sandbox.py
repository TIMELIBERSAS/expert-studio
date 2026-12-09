import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAULA = ROOT / "tools" / "sandbox" / "jaula.sh"
SONDA = ROOT / "tools" / "sandbox" / "sonda.py"


class SandboxTest(unittest.TestCase):
    def test_rechaza_carpetas_amplias(self) -> None:
        for carpeta in ("/", "/home", str(Path.home())):
            r = subprocess.run([str(JAULA), carpeta, "--", "/usr/bin/true"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, f"la jaula aceptó {carpeta}")

    @unittest.skipUnless(shutil.which("bwrap"), "bubblewrap no está instalado")
    def test_sonda_dentro_de_la_jaula(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(SONDA, d)
            r = subprocess.run(
                [str(JAULA), d, "--", "/usr/bin/python3", "-I", "/work/sonda.py", "--", str(Path.home())],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("FALLO", r.stdout)
            self.assertEqual(r.stdout.count("OK   "), 14)

    def test_herramientas_gltf_fijadas(self) -> None:
        import json
        pkg = json.loads((ROOT / "tools" / "gltf" / "package.json").read_text(encoding="utf-8"))
        for nombre, version in pkg["dependencies"].items():
            self.assertRegex(version, r"^\d", f"{nombre} no está fijada a una versión exacta")
        lock = json.loads((ROOT / "tools" / "gltf" / "package-lock.json").read_text(encoding="utf-8"))["packages"]
        for ruta, datos in lock.items():
            if ruta and not datos.get("link"):
                self.assertTrue(datos.get("integrity"), f"sin integridad: {ruta}")
                self.assertFalse(datos.get("hasInstallScript"), f"script de instalación: {ruta}")
                self.assertTrue(datos["resolved"].startswith("https://registry.npmjs.org/"), ruta)


if __name__ == "__main__":
    unittest.main()
