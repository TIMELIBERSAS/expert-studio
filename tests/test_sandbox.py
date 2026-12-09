import json
import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAULA = ROOT / "tools" / "sandbox" / "jaula.sh"
SONDA = ROOT / "tools" / "sandbox" / "sonda.py"
RAIZ = Path.home() / ".cache" / "expert-studio" / "jaulas"
HAY_BWRAP = shutil.which("bwrap") is not None
PRUEBAS_SONDA = 17


def jaula(carpeta, *cmd, env=None):
    return subprocess.run([str(JAULA), str(carpeta), "--", *cmd], capture_output=True, text=True, timeout=120, env=env)


class RechazosTest(unittest.TestCase):
    """La jaula valida la carpeta antes de llamar a bwrap: estas pruebas no necesitan bwrap."""

    def test_rechaza_carpetas_sensibles_o_amplias(self) -> None:
        home = Path.home()
        candidatas = ["/", "/home", "/tmp", "/usr", "/tmp/claude-1000", str(home), str(home / ".ssh"), str(home / ".config"),
                      str(home / ".cache"), f"/run/user/{os.getuid()}", str(ROOT), str(RAIZ)]
        for carpeta in candidatas:
            if not Path(carpeta).is_dir():
                continue
            r = jaula(carpeta, "/usr/bin/true")
            self.assertEqual(r.returncode, 2, f"la jaula aceptó {carpeta}")
            self.assertIn("jaula:", r.stderr)

    def test_rechaza_enlace_como_carpeta(self) -> None:
        RAIZ.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.TemporaryDirectory(dir=RAIZ) as d:
            enlace = Path(d) / "enlace"
            enlace.symlink_to(Path.home())
            self.assertEqual(jaula(enlace, "/usr/bin/true").returncode, 2)

    def test_rechaza_temporal_bajo_tmp(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(jaula(d, "/usr/bin/true").returncode, 2)

    def test_rechaza_enlace_en_un_componente_intermedio(self) -> None:
        RAIZ.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.TemporaryDirectory(dir=RAIZ) as d:
            (Path(d) / "real" / "sub").mkdir(parents=True)
            (Path(d) / "atajo").symlink_to(Path(d) / "real")
            r = jaula(Path(d) / "atajo" / "sub", "/usr/bin/true")
            self.assertEqual(r.returncode, 2)
            self.assertIn("sin seguir enlaces", r.stderr)

    def test_validacion_de_ruta_sin_sello(self) -> None:
        """Sin un directorio privado por encima, un componente escribible por otros se rechaza."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("jaula", ROOT / "tools" / "sandbox" / "jaula.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with self.assertRaises(SystemExit) as cm:
            mod.abrir_validado("/tmp")          # root, 1777: escribible por otros y sin sello
        self.assertEqual(cm.exception.code, 2)
        with self.assertRaises(SystemExit):
            mod.abrir_validado("/usr")          # root, no escribible, pero nunca sellado
        fd = mod.abrir_validado(str(Path.home()))
        os.close(fd)


@unittest.skipUnless(HAY_BWRAP, "bubblewrap no está instalado")
class SondaTest(unittest.TestCase):
    def _correr(self, carpeta: Path, testigo: str, nombre_socket: str):
        shutil.copy(SONDA, carpeta)
        (carpeta / "enlace-al-anfitrion").symlink_to(Path.home())
        env = dict(os.environ, JAULA_CANARIO="secreto-del-anfitrion")
        return jaula(carpeta, "/usr/bin/python3", "-I", "/work/sonda.py", "--", str(Path.home()), nombre_socket, testigo, env=env)

    def test_sonda_dentro_de_la_jaula(self) -> None:
        RAIZ.mkdir(parents=True, exist_ok=True, mode=0o700)
        s = socket.socket(socket.AF_UNIX)
        nombre = f"expert-studio-sonda-{os.getpid()}"
        s.bind("\0" + nombre)
        s.listen(1)
        testigo = Path.home() / f".testigo-jaula-{os.getpid()}"
        testigo.touch()
        try:
            with tempfile.TemporaryDirectory(dir=RAIZ) as d:
                r = self._correr(Path(d), testigo.name, nombre)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("FALLO", r.stdout)
                datos = json.loads((Path(d) / "sonda-resultado.json").read_text(encoding="utf-8"))
        finally:
            testigo.unlink()
            s.close()
        resultados = {p["prueba"]: p["resultado"] for p in datos["pruebas"]}
        self.assertEqual(len(resultados), PRUEBAS_SONDA)
        # Sin Blender instalado, su montaje es «no-aplicable»; todo lo demás debe tener resultado real.
        na = [n for n, r in resultados.items() if r == "no-aplicable"]
        self.assertLessEqual(set(na), {"/opt/blender de solo lectura (EROFS)"}, na)

    def test_control_la_sonda_detecta_un_entorno_abierto(self) -> None:
        """Fuera de la jaula la sonda debe fallar: demuestra que no da «bloqueado» por defecto."""
        r = subprocess.run(["/usr/bin/python3", "-I", str(SONDA), "--", str(Path.home()), "", ""],
                           capture_output=True, text=True, timeout=60, cwd=tempfile.gettempdir())
        self.assertNotEqual(r.returncode, 0)
        self.assertGreaterEqual(r.stdout.count("FALLO"), 5, r.stdout)

    def test_canales_y_descriptores_del_invocador_no_entran(self) -> None:
        """Se lanza la jaula con un socket como salida y un descriptor extra heredable: no deben llegar."""
        RAIZ.mkdir(parents=True, exist_ok=True, mode=0o700)
        nuestro, del_hijo = socket.socketpair()
        extra = os.open(str(Path.home()), os.O_RDONLY | os.O_DIRECTORY)
        os.set_inheritable(extra, True)
        try:
            with tempfile.TemporaryDirectory(dir=RAIZ) as d:
                shutil.copy(SONDA, d)
                r = subprocess.run(
                    [str(JAULA), d, "--", "/usr/bin/python3", "-I", "/work/sonda.py", "--", str(Path.home()), "", ""],
                    stdin=del_hijo, stdout=del_hijo, stderr=del_hijo, pass_fds=(extra,), timeout=120)
                datos = json.loads((Path(d) / "sonda-resultado.json").read_text(encoding="utf-8"))
        finally:
            os.close(extra)
            del_hijo.close()
            nuestro.close()
        fila = next(p for p in datos["pruebas"] if p["prueba"].startswith("canales estándar"))
        self.assertEqual(fila["resultado"], "bloqueado", fila["detalle"])
        self.assertEqual(r.returncode, 0)

    def test_tiempo_agotado(self) -> None:
        RAIZ.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.TemporaryDirectory(dir=RAIZ) as d:
            r = subprocess.run([str(JAULA), "--tiempo", "1", d, "--", "/usr/bin/sleep", "20"], capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 2)
            self.assertIn("tiempo agotado", r.stderr)


class GltfTest(unittest.TestCase):
    def test_herramientas_gltf_fijadas(self) -> None:
        base = ROOT / "tools" / "gltf"
        pkg = json.loads((base / "package.json").read_text(encoding="utf-8"))
        lock = json.loads((base / "package-lock.json").read_text(encoding="utf-8"))["packages"]
        for nombre, version in pkg["dependencies"].items():
            self.assertRegex(version, r"^\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?$", f"{nombre} no está fijada a una versión exacta")
            self.assertEqual(lock[f"node_modules/{nombre}"]["version"], version, f"{nombre}: lockfile distinto")
        self.assertEqual(lock[""]["dependencies"], pkg["dependencies"])
        for ruta, datos in lock.items():
            if ruta and not datos.get("link"):
                self.assertTrue(datos.get("integrity", "").startswith("sha512-"), f"sin integridad: {ruta}")
                self.assertFalse(datos.get("hasInstallScript"), f"script de instalación: {ruta}")
                self.assertTrue(datos["resolved"].startswith("https://registry.npmjs.org/"), ruta)
        # ES-0012: la CLI y su cadena (caporal -> glob -> minimatch) no vuelven al árbol.
        nombres = {ruta.split("node_modules/")[-1] for ruta in lock if ruta}
        self.assertFalse(nombres & {"glob", "minimatch", "@donmccurdy/caporal", "@gltf-transform/cli"}, nombres)
        # La variante WebAssembly se impone en la instalación y el optimizador no resuelve recursos externos.
        npmrc = (base / ".npmrc").read_text(encoding="utf-8").split()
        self.assertIn("cpu=wasm32", npmrc)
        self.assertIn("ignore-scripts=true", npmrc)
        opt = (base / "optimizar.mjs").read_text(encoding="utf-8")
        self.assertIn("readBinary(", opt)
        self.assertNotIn("io.read(", opt)
        self.assertIn(".endsWith('.node')", opt)
        # El bloqueo de complementos nativos va antes de cualquier import de dependencias.
        self.assertIn("process.dlopen = ", opt)
        self.assertLess(opt.index("process.dlopen = "), opt.index("await import("))
        # Los binarios nativos de sharp solo pueden figurar como opcionales (se instala con --cpu=wasm32).
        for ruta, datos in lock.items():
            if "/@img/sharp-" in ruta:
                self.assertTrue(datos.get("optional"), f"binario de sharp no opcional: {ruta}")


if __name__ == "__main__":
    unittest.main()
