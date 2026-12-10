"""ES-0037 · u1 · un fotograma del colibrí dentro del universo (Cycles, 16:9).

Uso: ... -P /work/criaturas/a/u1_fotograma.py -- <f02|f03|f04|f05|universo> [prueba] [doble]
El ave es el modelo unificado de ES-0036 (universo.ave); «doble» usa el de ES-0032 y añade -doble al nombre.
Escribe salida/<nombre>.png (1280×720; f03 y f04 a 960×540) y, con «prueba», salida/<nombre>-prueba.png (480×270).
La escena es universo.construir(); cada fotograma solo fija qué cintas se ven, el plato, la pose, la cámara y la luz.
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import criatura_comun as cc  # noqa: E402
import universo as un  # noqa: E402

arg = sys.argv[sys.argv.index("--") + 1:]
cual = arg[0]
prueba = "prueba" in arg
modelo = "doble" if "doble" in arg else "unificado"
ROSA = (1.0, 0.50, 0.46)     # filo cálido rosado
NOMBRE = {"f02": "f02-revelacion", "f03": "f03-vida", "f04": "f04-movimiento", "f05": "f05-ecosistema",
          "universo": "universo"}

# universo: argumentos de universo.construir (qué cintas y con qué fuerza, cuántos filamentos y destellos).
# plato: dónde se rueda y hacia dónde mira la cámara (mundo). ave: estado, giro (rx, rz) y posición local.
# encuadre: sobre=(t, F, dx, dz) centra en el punto t del eje del ave con ancho de cuadro F;
#           k=aire sobre la caja del ave (des lo desplaza); libre=(posición, mira) en el marco del plato.
# luz: principal, borde, relleno (vatios), alto, color del borde; alas=fracción de esa luz que reciben las alas
#      (el resto del ave la recibe entera); extra: [(posición local, vatios, tamaño, color)].
# luz_b: en su lugar, las luces de criatura-b (colibri.luces), que traen el punto de luz del ojo.
F = {
    # el ángulo que criatura-b dio por bueno para la cabeza: tres cuartos frontal (rz=-55), no de frente puro
    "f03": dict(universo=dict(cintas={0: 0.5}, hebras=0, libres=0, sueltos=6, estrellas=30),
                plato=((-6.0, 0.0, 0.1), (-3.4, 17.0, 3.2)), estado="reposo", rz=-55, sobre=(0.86, 0.68, 0.17, -0.09),
                lente=105, el=4, fstop=2.8, exp=0.28, res=(960, 540), muestras=24,
                luz_b=dict(alto=0.35, principal=44, borde=45, filo=0.6, frente=16, alas=0.25)),
    "f02": dict(universo=dict(cintas={1: 1.0}, libres=1, sueltos=6, estrellas=30),
                plato=((-2.0, 0.0, 0.6), (-11.0, 15.0, 4.15)), estado="reposo", rz=-22, k=1.35, lente=85, el=-4,
                fstop=5.6, exp=1.4, luz=dict(principal=0.3, borde=200, relleno=0.2, alto=0.3, alas=0.07),
                extra=[((-1.0, 1.5, 0.9), 95, 0.4, ROSA), ((0.0, 1.6, -0.7), 30, 0.5, (0.85, 0.50, 0.85))]),
    "f05": dict(universo=dict(cintas={0: 1.5, 2: 0.30}, hebras=1, libres=0, sueltos=6, estrellas=40),
                plato=((0.0, -3.4, 0.2), (0.3, 10.0, 0.35)), estado="reposo", rz=38, loc=(-1.20, 4.0, -0.50),
                libre=((0, 0, 0), (0, 10, 0)), lente=32, fstop=8.0, muestras=24,
                luz=dict(principal=14, borde=420, relleno=3, alto=0.5, lado=-1, alas=0.35),
                extra=[((0.9, 1.5, 0.6), 160, 0.4, ROSA)]),
    "f04": dict(universo=dict(cintas={2: 0.8}, hebras=1, libres=1, sueltos=6, estrellas=30),
                plato=((-4.0, -3.0, 0.4), (3.6, 8.2, -0.3)), estado="desplazamiento", rz=22, k=2.5, des=(0.24, 0.02),
                lente=60, el=4, fstop=4.0, res=(960, 540), muestras=32,
                luz=dict(principal=40, borde=300, relleno=5, alto=0.5, lado=-1, alas=0.3)),
    "universo": dict(universo=dict(cintas={0: 1.5, 2: 0.30}, hebras=1, libres=1, sueltos=6, estrellas=40),
                     plato=((0.0, -3.4, 0.2), (0.3, 10.0, 0.55)), libre=((0, 0, 0), (0, 10, 0)), lente=32),
}[cual]

# el tope de 600 s por ejecución en CPU compartida manda sobre resolución y muestras; OIDN limpia el resto
res = (480, 270) if prueba else F.get("res", (1280, 720))
sc = cc.limpiar(res=res, muestras=16 if prueba else F.get("muestras", 32))
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 10
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e:  # noqa: BLE001
    print("AVISO look:", e)
sc.view_settings.exposure = F.get("exp", 0.0)
cc.mundo(un.NOCHE, 1.0)
un.construir(**F.get("universo", {}))
pl = un.plato(*F["plato"])

con_ave = "estado" in F
if con_ave:
    raiz, eje = un.ave(F["estado"], modelo=modelo)
    raiz.rotation_euler = (math.radians(F.get("rx", 0)), 0, math.radians(F["rz"]))
    cen, _a, (lo, hi) = cc.encuadre(raiz)
    loc = F.get("loc", (0, 0, 0))
    raiz.location = loc
    c_luz = (cen[0] + loc[0], loc[1], cen[2] + loc[2])

# cámara (en el marco del plato, antes de colgarla de él)
foco = None
if "libre" in F:
    pos, mira = F["libre"]
    cam = cc.camara(pos, mira, lente=F["lente"])
    m = mira
    if con_ave:
        foco = math.dist(pos, c_luz)
else:
    prof = 0.0
    if "sobre" in F:
        t, ancho, dx, dz = F["sobre"]
        c = eje(t)
        rz = math.radians(F["rz"])
        m = (c[0] * math.cos(rz) + dx * ancho, 0.0, c[1] + dz * ancho)
        prof = c[0] * math.sin(rz)
    else:
        ancho = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * F["k"]
        des = F.get("des", (0.0, 0.0))          # desplaza el encuadre en fracciones del ancho de cuadro
        m = (cen[0] + des[0] * ancho, 0.0, cen[2] + des[1] * ancho)
    d = ancho * F["lente"] / 36
    e = math.radians(F.get("el", 0))
    cam = cc.camara((m[0], m[1] - d * math.cos(e), m[2] + d * math.sin(e)), m, lente=F["lente"])
    foco = d + prof - 0.03
cam.data.clip_end = 400
if foco and F.get("fstop"):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = foco
    cam.data.dof.aperture_fstop = F["fstop"]
    cam.data.dof.aperture_blades = 0

# luces del ave
luces = []
if con_ave and "luz_b" in F and modelo == "doble":
    # el doble (ES-0032) no usa nada de criatura-b: mismas potencias con las luces propias
    B = F["luz_b"]
    F["luz"] = dict(principal=B["principal"], borde=B["borde"], relleno=9, alto=B["alto"], alas=B.get("alas"))
if con_ave and "luz_b" in F and modelo == "unificado":
    import colibri          # su ruta la añadió universo.ave al cargar el modelo unificado
    B = F["luz_b"]
    luces = colibri.luces(c_luz, B["alto"], borde=B["borde"], principal=B["principal"], raiz=raiz, cam=cam, mira=m,
                          filo=B["filo"], frente=B.get("frente", 0.0))
elif con_ave:
    L = F["luz"]
    luces = cc.luz_experiencia(c_luz, k=1.3, lado=L.get("lado", 1), principal=L["principal"], borde=L["borde"],
                               relleno=L["relleno"], alto=L["alto"], color_borde=L.get("color", ROSA))
    for pos, w, tam, col in F.get("extra", []):
        p = tuple(c_luz[i] + pos[i] * 1.3 for i in range(3))
        luces.append(cc.area("extra", p, c_luz, w * 1.69, tam * 1.3, col))
fr_alas = (F.get("luz") or F.get("luz_b") or {}).get("alas")
if con_ave and fr_alas is not None:
    # las alas son translúcidas y claras por debajo: con la luz entera se encienden en blanco. Reciben solo una
    # fracción (enlace de luces): quedan en silueta con un resto de color; el filo fuerte va a cuerpo y cola.
    c_alas, c_resto = bpy.data.collections.new("alas"), bpy.data.collections.new("resto")
    for o in raiz.children_recursive:
        if o.type == "MESH":
            es_ala = o.name.split("-")[-1] in ("vuelo", "coberteras", "vuelo_f", "coberteras_f")
            (c_alas if es_ala else c_resto).objects.link(o)
    for o in list(luces):
        if o.light_linking.receiver_collection is not None or o.name.startswith("ojo"):
            continue            # las que criatura-b ya enlazó a alas o cola, y el punto del ojo, se quedan
        dup = o.copy()
        dup.data = o.data.copy()
        dup.data.energy *= fr_alas
        sc.collection.objects.link(dup)
        o.light_linking.receiver_collection = c_resto
        dup.light_linking.receiver_collection = c_alas
        luces.append(dup)

for o in ([raiz] if con_ave else []) + [cam] + list(luces):
    o.parent = pl

suf = ("-doble" if modelo == "doble" else "") + ("-prueba" if prueba else "")
crudo = cc.render(f"{cc.TMP}/{NOMBRE[cual]}{suf}-crudo.png")
un.acabado(crudo, f"{cc.SAL}/{NOMBRE[cual]}{suf}.png")
