"""Pruebas de trayectoria.py y verificar.py con datos sintéticos (sin Blender).

    python3 -m unittest discover -s lab/l0-preproduccion/previs -p "prueba_*.py" -v

No sustituyen a la ejecución real: comprueban que la fórmula es coherente con
la tabla del documento y que el verificador acepta datos correctos y rechaza
datos alterados.
"""

import contextlib
import io
import json
import math
import os
import struct
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import trayectoria as T  # noqa: E402
import verificar as V  # noqa: E402

RAIZ = math.sqrt(0.5)
Q_EJES = (RAIZ, -RAIZ, 0.0, 0.0)  # Blender (Z arriba) -> glTF (Y arriba)


def json_sintetico(desfase=0.0):
    datos = {"fps": T.FPS, "fotograma_final": T.FOTOGRAMA_FINAL, "formatos": {}}
    for formato in T.FORMATOS:
        def cuadro(f):
            p = T.posicion(f)
            return {
                "f": f,
                "p": [p[0] + desfase, p[1], p[2]],
                "q": list(T.orientacion(formato, f)),
                "focal": T.focal(formato, f),
                "campo": T.campo_vertical(formato, f),
            }
        anclas = []
        for plano, f in T.ANCLAS:
            c = cuadro(f)
            anclas.append({
                "plano": plano, "fotograma": f, "segundo": f / float(T.FPS),
                "posicion": c["p"], "cuaternion": c["q"],
                "focal_mm": c["focal"], "campo_vertical_grados": c["campo"],
            })
        datos["formatos"][formato] = {
            "anclas": anclas,
            "fotogramas": [cuadro(f) for f in range(T.FOTOGRAMA_FINAL + 1)],
        }
    return datos


def glb_sintetico(paso=1):
    """GLB mínimo con dos cámaras, dos vacíos de lente y cinco anclas."""
    cuadros = list(range(0, T.FOTOGRAMA_FINAL + 1, paso))
    binario = bytearray()
    vistas, accesores = [], []

    def agregar(valores, tipo):
        n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[tipo]
        inicio = len(binario)
        for v in valores:
            binario.extend(struct.pack("<%df" % n, *((v,) if n == 1 else v)))
        vistas.append({"buffer": 0, "byteOffset": inicio, "byteLength": len(binario) - inicio})
        accesores.append({"bufferView": len(vistas) - 1, "componentType": 5126, "count": len(valores), "type": tipo})
        return len(accesores) - 1

    tiempos = agregar([f / float(T.FPS) for f in cuadros], "SCALAR")
    nodos, muestreadores, canales = [], [], []

    def animar(nodo, propiedad, salida):
        muestreadores.append({"input": tiempos, "output": salida, "interpolation": "LINEAR"})
        canales.append({"sampler": len(muestreadores) - 1, "target": {"node": nodo, "path": propiedad}})

    for k, formato in enumerate(("16x9", "9x16")):
        suf = T.SUFIJO[formato]
        nodos.append({"name": "CAM_recorrido_%s" % suf, "camera": k})
        rotaciones, previo = [], None
        for f in cuadros:
            w, x, y, z = V._q_mul(Q_EJES, T.orientacion(formato, f))
            q = (x, y, z, w)
            if previo is not None and sum(a * b for a, b in zip(q, previo)) < 0.0:
                q = tuple(-a for a in q)
            previo = q
            rotaciones.append(q)
        animar(len(nodos) - 1, "translation", agregar([V.a_gltf(T.posicion(f)) for f in cuadros], "VEC3"))
        animar(len(nodos) - 1, "rotation", agregar(rotaciones, "VEC4"))
    for formato in ("16x9", "9x16"):
        nodos.append({"name": "LENTE_%s" % T.SUFIJO[formato]})
        campos = [(math.radians(T.campo_vertical(formato, f)), 0.0, 0.0) for f in cuadros]
        animar(len(nodos) - 1, "translation", agregar(campos, "VEC3"))
    for n, (_plano, f) in enumerate(T.ANCLAS):
        nodos.append({"name": "ANCLA_P%02d" % (n + 1), "translation": list(V.a_gltf(T.posicion(f)))})

    gltf = {
        "asset": {"version": "2.0"},
        "nodes": nodos,
        "cameras": [{"type": "perspective", "perspective": {"yfov": 0.8, "znear": 0.1}}] * 2,
        "animations": [{"name": "recorrido", "samplers": muestreadores, "channels": canales}],
        "buffers": [{"byteLength": len(binario)}],
        "bufferViews": vistas,
        "accessors": accesores,
    }
    texto = json.dumps(gltf).encode("utf-8")
    texto += b" " * (-len(texto) % 4)
    binario.extend(b"\x00" * (-len(binario) % 4))
    total = 12 + 8 + len(texto) + 8 + len(binario)
    return (struct.pack("<4sII", b"glTF", 2, total)
            + struct.pack("<I4s", len(texto), b"JSON") + texto
            + struct.pack("<I4s", len(binario), b"BIN\x00") + bytes(binario))


class Formula(unittest.TestCase):
    def test_anclas_coinciden_con_la_tabla(self):
        for f, esperado in V.TABLA_POSICION.items():
            self.assertLess(V.distancia(T.posicion(f), esperado), V.TOL_TABLA_M)
        for formato, tabla in V.TABLA_CAMPO.items():
            for f, campo in tabla.items():
                self.assertLess(abs(T.campo_vertical(formato, f) - campo), V.TOL_TABLA_CAMPO)

    def test_orientacion_mira_al_objetivo_sin_alabeo(self):
        for formato in T.FORMATOS:
            for f in range(0, T.FOTOGRAMA_FINAL + 1, 3):
                q = T.orientacion(formato, f)
                frente = T.girar(q, (0.0, 0.0, -1.0))
                hacia = T.restar(T.mira(formato, f), T.posicion(f))
                self.assertLess(T.angulo_entre(frente, hacia), 1e-6)
                self.assertLess(abs(T.girar(q, (1.0, 0.0, 0.0))[2]), 1e-9)

    def test_relevo_en_el_ancla(self):
        avances = [T.avance_relevo(i, 432) for i in range(T.RELEVO_PIEZAS)]
        for obtenido, esperado in zip(avances, (0.925, 0.75, 0.575, 0.4, 0.225)):
            self.assertAlmostEqual(obtenido, esperado, places=6)
        self.assertEqual(T.avance_relevo(4, T.RELEVO_FIN), 1.0)

    def test_imprime_proyecciones(self):
        """No afirma nada: deja a la vista dónde cae cada cosa en cada encuadre."""
        puntos = {"núcleo": T.NUCLEO}
        for m in "ABC":
            c = T.centro_mundo(m)
            puntos["Mundo " + m] = (c[0], c[1], T.ALTO_MUNDO / 2.0)
        print("")
        for formato in ("16x9", "9x16"):
            cuadros = sorted([f for _, f in T.ANCLAS] + [f for _, f in T.APOYOS[formato]])
            for f in cuadros:
                partes = []
                for nombre, p in puntos.items():
                    x, y, prof = T.proyectar(formato, f, p)
                    partes.append("%s %+.2f %+.2f" % (nombre, x, y))
                if 360 <= f <= 504:
                    for i in range(T.RELEVO_PIEZAS):
                        x, y, _ = T.proyectar(formato, f, T.posicion_relevo(i, f))
                        partes.append("pieza%d %+.2f %+.2f" % (i, x, y))
                print("%s f%3d campo %.1f | %s" % (formato, f, T.campo_vertical(formato, f), " | ".join(partes)))


class Verificador(unittest.TestCase):
    def _correr(self, datos, glb):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_json = os.path.join(carpeta, "camaras.json")
            ruta_glb = os.path.join(carpeta, "camaras.glb")
            with open(ruta_json, "w", encoding="utf-8") as f:
                json.dump(datos, f)
            with open(ruta_glb, "wb") as f:
                f.write(glb)
            with contextlib.redirect_stdout(io.StringIO()):
                return V.principal(["--json", ruta_json, "--glb", ruta_glb])

    def test_acepta_datos_correctos(self):
        self.assertEqual(self._correr(json_sintetico(), glb_sintetico()), 0)

    def test_rechaza_posicion_desplazada(self):
        self.assertEqual(self._correr(json_sintetico(desfase=0.01), glb_sintetico()), 1)

    def test_rechaza_claves_simplificadas(self):
        # Una muestra cada 24 fotogramas: el error ENTRE muestras debe superar la tolerancia.
        self.assertEqual(self._correr(json_sintetico(), glb_sintetico(paso=24)), 1)

    def test_falla_si_falta_el_archivo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(V.principal(["--json", "/no/existe.json", "--sin-glb"]), 1)


if __name__ == "__main__":
    unittest.main()
