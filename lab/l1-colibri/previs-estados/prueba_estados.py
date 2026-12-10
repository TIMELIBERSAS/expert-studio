"""ES-0022 · Pruebas sin Blender de estados_comun.py (tiempos, continuidad, eje y despeje).

    python3 -m unittest discover -s lab/l1-colibri/previs-estados -p "prueba_*.py"
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estados_comun as C  # noqa: E402

FOTOGRAMAS = range(C.F_FIN + 1)


def distancia_a_volumen(p, vol):
    _, centro, medidas, giro, _ = vol
    dx, dy, dz = p[0] - centro[0], p[1] - centro[1], p[2] - centro[2]
    c, s = math.cos(-giro), math.sin(-giro)
    lx, ly = c * dx - s * dy, s * dx + c * dy
    fuera = [max(0.0, abs(v) - m / 2) for v, m in zip((lx, ly, dz), medidas)]
    return math.sqrt(sum(v * v for v in fuera))


class Tiempos(unittest.TestCase):
    def test_duracion_entre_12_y_20_s(self):
        self.assertTrue(12 <= C.F_FIN / C.FPS <= 20)

    def test_estados_contiguos(self):
        self.assertEqual(C.ESTADOS[0]["inicio"], 0)
        self.assertEqual(C.ESTADOS[-1]["fin"], C.F_FIN)
        for a, b in zip(C.ESTADOS, C.ESTADOS[1:]):
            self.assertEqual(a["fin"], b["inicio"])
        for e in C.ESTADOS:
            self.assertTrue(e["inicio"] < e["decisivo"] < e["fin"])

    def test_claves_dentro_de_su_estado(self):
        for est, _, f in C.CLAVES:
            self.assertEqual(C.estado_de(f), est)


class Interpolacion(unittest.TestCase):
    def test_pista_pasa_por_las_claves_y_no_rebota(self):
        claves = [(0, 0.0), (10, 1.0), (20, 1.0), (30, 5.0)]
        for f, v in claves:
            self.assertAlmostEqual(C.pista(claves, f), v)
        previo = -1.0
        for i in range(301):
            v = C.pista(claves, i / 10)
            self.assertGreaterEqual(v, previo - 1e-9)
            previo = v


class Recorrido(unittest.TestCase):
    def test_colibri_sin_saltos(self):
        for f in range(C.F_FIN):
            a, b = C.colibri(f)["pos"], C.colibri(f + 1)["pos"]
            self.assertLess(C.v_norma(C.v_resta(b, a)), 0.12)      # < 2,9 m/s

    def test_el_aleteo_no_va_hacia_atras(self):
        for f in range(150, C.F_FIN):
            self.assertGreater(C.alas(f + 1)["fase"], C.alas(f)["fase"])

    def test_alas_en_pose_del_isotipo_durante_el_reposo(self):
        for f in range(0, 121):
            self.assertLess(abs(math.degrees(C.alas(f)["abre"])), 2.0)


class Camaras(unittest.TestCase):
    def test_sin_saltos_de_camara(self):
        for fm in C.FORMATOS:
            for f in range(C.F_FIN):
                a, b = C.camara(fm, f), C.camara(fm, f + 1)
                self.assertLess(C.v_norma(C.v_resta(b["pos"], a["pos"])), 0.15)
                giro = math.degrees(math.acos(min(1.0, C.v_punto(a["frente"], b["frente"]))))
                self.assertLess(giro, 1.5)

    def test_la_camara_no_cambia_de_lado(self):
        """Siempre a la derecha del rumbo del colibrí: no se salta el eje."""
        for fm in C.FORMATOS:
            for f in FOTOGRAMAS:
                col, cam = C.colibri(f), C.camara(fm, f)
                derecha = (math.sin(col["rumbo"]), -math.cos(col["rumbo"]), 0.0)
                self.assertGreater(C.v_punto(C.v_resta(cam["pos"], col["pos"]), derecha), 0.5)

    def test_sin_alabeo(self):
        for fm in C.FORMATOS:
            for f in FOTOGRAMAS:
                self.assertLess(abs(C.camara(fm, f)["der"][2]), 1e-9)

    def test_referencia_del_colibri_donde_se_previo(self):
        for fm in C.FORMATOS:
            for f in FOTOGRAMAS:
                cam = C.camara(fm, f)
                x, y = C.proyectar(cam, C.colibri(f)["pos"])
                self.assertLess(abs(x - cam["sx"]), 0.005)
                self.assertLess(abs(y - cam["sy"]), 0.005)

    def test_despeje_y_altura(self):
        """La cámara no se acerca a menos de 1,5 m de ningún volumen ni baja de 1 m."""
        vols = C.mundos()
        for fm in C.FORMATOS:
            for f in FOTOGRAMAS:
                p = C.camara(fm, f)["pos"]
                self.assertGreater(p[2], 1.0)
                for v in vols:
                    self.assertGreaterEqual(distancia_a_volumen(p, v), 1.5, "%s f%d %s" % (fm, f, v[0]))

    def test_la_lente_no_rebota(self):
        """La focal solo se abre a lo largo del recorrido (acompaña al alejamiento)."""
        for fm in C.FORMATOS:
            for f in range(C.F_FIN):
                self.assertLessEqual(C.camara(fm, f + 1)["mm"], C.camara(fm, f)["mm"] + 1e-9)


if __name__ == "__main__":
    unittest.main()
