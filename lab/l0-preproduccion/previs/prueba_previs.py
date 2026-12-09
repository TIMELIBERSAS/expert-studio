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


def _caja(formato, fotograma, puntos):
    return V.texto_caja(T.envolvente([T.proyectar(formato, fotograma, p) for p in puntos]))


def _punto(formato, fotograma, p):
    return V.texto_punto(T.proyectar(formato, fotograma, p))


def _lineas_de_proyeccion():
    """Dónde cae cada cosa en cada ancla y apoyo, y en la llegada a C."""
    lineas = []
    for formato in ("16x9", "9x16"):
        cuadros = sorted(set([f for _, f in T.ANCLAS] + [f for _, f in T.APOYOS[formato]]
                             + [446, 480, 492, 540]))
        for f in cuadros:
            partes = ["núcleo %s" % _punto(formato, f, T.NUCLEO)]
            for m in "ABC":
                partes.append("Mundo %s %s" % (m, _caja(formato, f, T.vertices_mundo(m))))
            partes.append("hueco de C %s" % _caja(formato, f, T.esquinas_hueco()))
            if T.RELEVO_INICIO <= f <= T.RELEVO_FIN:
                for i in range(T.RELEVO_PIEZAS):
                    partes.append("pieza %d (avance %.2f) %s" % (
                        i, T.avance_relevo(i, f), _punto(formato, f, T.posicion_relevo(i, f))))
            lineas.append("%s f%3d campo %.1f, despeje %.2f m | %s" % (
                formato, f, T.campo_vertical(formato, f), T.despeje(T.posicion(f), f)[0], " | ".join(partes)))
    return lineas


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

    def test_las_piezas_del_relevo_llenan_el_hueco_sin_tocar_los_pilares(self):
        medio_hueco = T.HUECO_C / 2.0
        for i in range(T.RELEVO_PIEZAS):
            self.assertLessEqual(abs(T.carril_relevo(i)) + T.RELEVO_LADO / 2.0, medio_hueco + 1e-9)
            self.assertLess(V.distancia(T.posicion_relevo(i, T.RELEVO_FIN),
                                        T.hueco_relevo(i)[:2] + (T.RELEVO_ALTURA,)), 1e-9)

    def test_detras_de_la_camara_no_hay_posicion_en_pantalla(self):
        f = T.FOTOGRAMA_FINAL
        _derecha, _arriba, frente = T.base("16x9", f)
        camara = T.posicion(f)
        detras = tuple(c - 3.0 * d for c, d in zip(camara, frente))
        self.assertIsNone(T.proyectar("16x9", f, detras))
        self.assertIsNone(T.proyectar("16x9", f, camara))  # profundidad nula: sin división
        self.assertIsNone(T.proyectar_con(camara, T.orientacion("16x9", f), 40.0, "16x9", detras))
        self.assertIsNone(T.envolvente([T.proyectar("16x9", f, T.NUCLEO), None]))
        self.assertEqual(V.texto_punto(None), V.FUERA)
        self.assertEqual(V.texto_caja(None), V.FUERA)

    def test_ninguna_proyeccion_informada_es_nan_ni_infinita(self):
        texto = "\n".join(_lineas_de_proyeccion()).lower()
        self.assertNotIn("nan", texto)
        self.assertNotIn("inf", texto)
        for formato in T.FORMATOS:
            for f in range(T.FOTOGRAMA_FINAL + 1):
                for p in T.vertices_mundo("C") + [T.NUCLEO]:
                    proyeccion = T.proyectar(formato, f, p)
                    if proyeccion is not None:
                        self.assertTrue(all(math.isfinite(v) for v in proyeccion))

    def test_la_camara_guarda_el_despeje_en_todo_el_recorrido(self):
        distancia, volumen, fotograma = T.despeje_minimo()
        self.assertGreaterEqual(distancia, T.DESPEJE_MINIMO,
                                "%.2f m al %s en el fotograma %d" % (distancia, volumen, fotograma))

    def test_el_despeje_de_un_mundo_es_la_distancia_a_su_caja(self):
        cara = T.local_a_mundo("C", 0.0, T.FONDO_PROPIO["C"] / 2.0 + 2.0, 1.0)  # 2 m delante de la cara
        self.assertAlmostEqual(T.distancia_a_mundo("C", cara), 2.0, places=9)
        self.assertEqual(T.distancia_a_mundo("C", T.centro_mundo("C")[:2] + (0.5,)), 0.0)
        encima = T.centro_mundo("A")[:2] + (T.ALTO_MUNDO + 0.7,)
        self.assertAlmostEqual(T.distancia_a_mundo("A", encima), 0.7, places=9)

    def test_las_piezas_de_cada_mundo_no_dependen_del_orden_de_consulta(self):
        c_primero = T.piezas_mundo("C")
        T.piezas_mundo("A")
        self.assertEqual(c_primero, T.piezas_mundo("C"))
        self.assertEqual(len(c_primero), T.PIEZAS_POR_MUNDO)
        for nombre in "ABC":
            for pieza in T.piezas_mundo(nombre):
                lugar, _giro = T.estado_pieza(nombre, pieza, T.FOTOGRAMA_FINAL)
                self.assertLess(V.distancia(lugar, pieza[1]), 1e-9)  # al final, asentada

    def test_imprime_proyecciones(self):
        """No afirma nada: deja a la vista dónde cae cada cosa en cada encuadre."""
        print("")
        for linea in _lineas_de_proyeccion():
            print(linea)
        falta = V.distancia(T.posicion_relevo(T.PIEZA_QUE_LLEGA, T.FOTOGRAMA_LLEGADA),
                            T.hueco_relevo(T.PIEZA_QUE_LLEGA))
        print("en el fotograma %d la pieza %d está a %.2f m de su hueco" % (
            T.FOTOGRAMA_LLEGADA, T.PIEZA_QUE_LLEGA, falta))
        print("despeje mínimo de la fórmula: %.2f m (%s, fotograma %d)" % T.despeje_minimo())
        for m in "ABC":
            minimo, fotograma = min((T.distancia_a_mundo(m, T.posicion(f)), f)
                                    for f in range(T.FOTOGRAMA_FINAL + 1))
            print("distancia mínima cámara-Mundo %s: %.2f m en el fotograma %d" % (m, minimo, fotograma))


class Verificador(unittest.TestCase):
    def _correr(self, datos, glb):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_json = os.path.join(carpeta, "camaras.json")
            ruta_glb = os.path.join(carpeta, "camaras.glb")
            with open(ruta_json, "w", encoding="utf-8") as f:
                json.dump(datos, f)
            with open(ruta_glb, "wb") as f:
                f.write(glb)
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                codigo = V.principal(["--json", ruta_json, "--glb", ruta_glb])
            return codigo, salida.getvalue()

    def test_acepta_datos_correctos(self):
        codigo, salida = self._correr(json_sintetico(), glb_sintetico())
        self.assertEqual(codigo, 0, salida)
        self.assertIn("G. Despeje", salida)
        self.assertNotIn("nan", salida.lower())

    def test_imprime_el_informe_con_datos_sinteticos(self):
        """No afirma nada nuevo: deja a la vista el informe y sus medidas."""
        _codigo, salida = self._correr(json_sintetico(), glb_sintetico())
        print("")
        print(salida)

    def test_rechaza_posicion_desplazada(self):
        self.assertEqual(self._correr(json_sintetico(desfase=0.01), glb_sintetico())[0], 1)

    def test_rechaza_claves_simplificadas(self):
        # Una muestra cada 24 fotogramas: el error ENTRE muestras debe superar la tolerancia.
        self.assertEqual(self._correr(json_sintetico(), glb_sintetico(paso=24))[0], 1)

    def test_rechaza_llegada_mal_encuadrada(self):
        # Si en la llegada la cámara exportada siguiera mirando al núcleo, como en
        # el ancla, el pórtico C quedaría cortado por el borde derecho.
        datos = json_sintetico()
        cuadro = datos["formatos"]["9x16"]["fotogramas"][T.FOTOGRAMA_LLEGADA]
        frente = T.unitario(T.restar(T.NUCLEO, T.posicion(T.FOTOGRAMA_LLEGADA)))
        derecha = T.unitario(T.cruz(frente, (0.0, 0.0, 1.0)))
        cuadro["q"] = list(T.cuaternion_de_base(derecha, T.cruz(derecha, frente), frente))
        informe = V.Informe()
        V.verificar_llegada(datos, informe)
        self.assertTrue(any("Mundo C" in fallo for fallo in informe.fallos), informe.lineas)

    def test_llegada_con_el_portico_detras_se_informa_fuera_de_cuadro(self):
        # Cámara girada de espaldas a C: no debe salir ningún número, solo el aviso.
        datos = json_sintetico()
        cuadro = datos["formatos"]["9x16"]["fotogramas"][T.FOTOGRAMA_LLEGADA]
        c = T.centro_mundo("C")
        frente = T.unitario(T.restar(T.posicion(T.FOTOGRAMA_LLEGADA), (c[0], c[1], 1.0)))
        derecha = T.unitario(T.cruz(frente, (0.0, 0.0, 1.0)))
        cuadro["q"] = list(T.cuaternion_de_base(derecha, T.cruz(derecha, frente), frente))
        informe = V.Informe()
        V.verificar_llegada(datos, informe)
        fallo = next(f for f in informe.fallos if "Mundo C" in f)
        self.assertIn(V.FUERA, fallo)
        self.assertNotIn("nan", "\n".join(informe.lineas).lower())

    def test_rechaza_camara_pegada_a_un_volumen(self):
        # Solo se mueve la posición exportada de un fotograma: a 1 m de la cara de C.
        datos = json_sintetico()
        cerca = T.local_a_mundo("C", 0.0, T.FONDO_PROPIO["C"] / 2.0 + 1.0, 1.0)
        for formato in T.FORMATOS:
            datos["formatos"][formato]["fotogramas"][520]["p"] = list(cerca)
        informe = V.Informe()
        V.verificar_despeje(datos, informe)
        self.assertEqual(len(informe.fallos), 2, informe.lineas)
        self.assertTrue(all("Mundo C, fotograma 520" in fallo for fallo in informe.fallos))
        limpio = V.Informe()
        V.verificar_despeje(json_sintetico(), limpio)
        self.assertEqual(limpio.fallos, [])

    def test_falla_si_falta_el_archivo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(V.principal(["--json", "/no/existe.json", "--sin-glb"]), 1)


if __name__ == "__main__":
    unittest.main()
