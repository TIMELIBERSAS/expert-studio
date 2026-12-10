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

    def test_la_camara_viaja_con_el_colibri(self):
        """En E3 la cámara recorre casi lo mismo que el colibrí y no se aleja de él: lo sigue, no panea."""
        f0, f1 = C.ESTADOS[2]["inicio"], C.F_FIN
        largo = lambda pts: sum(C.v_norma(C.v_resta(b, a)) for a, b in zip(pts, pts[1:]))
        ave = largo([C.colibri(f)["pos"] for f in range(f0, f1 + 1)])
        for fm in C.FORMATOS:
            cam = largo([C.camara(fm, f)["pos"] for f in range(f0, f1 + 1)])
            self.assertGreater(cam, 0.8 * ave, "%s cámara %.2f m, colibrí %.2f m" % (fm, cam, ave))
            ds = [C.camara(fm, f)["d"] for f in range(f0, f1 + 1)]
            self.assertLess(max(ds) - min(ds), 0.8)
            self.assertLess(max(ds), 5.0)

    def test_nunca_de_espalda(self):
        """La cámara no pasa de BETA_MAX_ATRAS grados por detrás del perfil."""
        for fm in C.FORMATOS:
            for f in FOTOGRAMAS:
                self.assertGreaterEqual(C.camara(fm, f)["beta"], -C.BETA_MAX_ATRAS - 1e-9, "%s f%d" % (fm, f))

    def test_el_mundo_2_asoma_antes_del_final_y_acaba_entero(self):
        for fm in C.FORMATOS:
            for f in range(C.MUNDO2_ASOMA_ANTES_DE, C.F_FIN + 1):
                m = C.mundo2_en_cuadro(fm, f)
                self.assertTrue(m["asoma"], "%s f%d %s" % (fm, f, m["caja"]))
            m = C.mundo2_en_cuadro(fm, C.F_FIN)
            self.assertTrue(m["entero"], "%s final: caja %s" % (fm, m["caja"]))
            x0, x1, y0, y1 = m["caja"]
            self.assertLess((x1 - x0) * (y1 - y0) / 4, 0.12, "%s: el mundo 2 ocupa demasiado" % fm)
            self.assertGreater(x0, C.camara(fm, C.F_FIN)["sx"], "%s: el mundo 2 debe quedar delante del colibrí" % fm)

    def test_el_mundo_2_nunca_cortado_en_E3(self):
        """En TODOS los fotogramas de E3, en ambos formatos, el mundo 2 está o fuera de cuadro o entero."""
        for fm in C.FORMATOS:
            malos = [f for f in C.mundo2_cortado(fm) if f >= C.ESTADOS[2]["inicio"]]
            self.assertEqual(malos, [], "%s: cortado en %s" % (fm, malos))

    def test_la_entrada_del_mundo_2_es_un_solo_tramo_breve(self):
        """Antes de E3 el mundo 2 entra una sola vez; el tramo en que un borde lo corta no pasa de 1 s."""
        for fm in C.FORMATOS:
            malos = C.mundo2_cortado(fm)
            if malos:
                self.assertEqual(malos, list(range(malos[0], malos[-1] + 1)),
                                 "%s: %d fotogramas de f%d a f%d, con huecos" % (fm, len(malos), malos[0], malos[-1]))
                self.assertLessEqual(len(malos), C.FPS, "%s: cortado de f%d a f%d" % (fm, malos[0], malos[-1]))

    def test_el_mundo_2_no_se_monta_sobre_el_colibri(self):
        """En todo E3 el mundo 2 queda a la derecha del colibrí, separado de su punto de referencia."""
        for fm in C.FORMATOS:
            for f in range(C.ESTADOS[2]["inicio"], C.F_FIN + 1):
                m = C.mundo2_en_cuadro(fm, f)
                self.assertIsNotNone(m["caja"], "%s f%d" % (fm, f))
                hueco = m["caja"][0] - C.camara(fm, f)["sx"]
                self.assertGreater(hueco, 0.18, "%s f%d hueco %.3f" % (fm, f, hueco))

    def test_hay_referencias_del_trayecto_en_cuadro(self):
        """En todo E3, algún umbral o hito del trayecto tiene su centro dentro del encuadre."""
        tramo = [v for v in C.mundos() if v[0].startswith("TRAMO")]
        self.assertGreaterEqual(len(tramo), 6)
        for fm in C.FORMATOS:
            for f in range(C.ESTADOS[2]["inicio"], C.F_FIN + 1):
                cam = C.camara(fm, f)
                ps = [C.proyectar(cam, v[1]) for v in tramo]
                n = sum(1 for p in ps if p and abs(p[0]) < 0.95 and abs(p[1]) < 0.95)
                self.assertGreaterEqual(n, 1, "%s f%d sin referencias" % (fm, f))

    def test_la_lente_no_rebota(self):
        """La focal solo se abre a lo largo del recorrido (acompaña al alejamiento)."""
        for fm in C.FORMATOS:
            for f in range(C.F_FIN):
                self.assertLessEqual(C.camara(fm, f + 1)["mm"], C.camara(fm, f)["mm"] + 1e-9)


if __name__ == "__main__":
    unittest.main()
