"""ES-0016 · 4 · Qué se hornea: material completo (Cycles) frente a versión barata (MatCap + oclusión).

La versión barata es emisión pura: una MatCap capturada desde la vista A, indexada por la normal en
espacio de cámara, multiplicada por oclusión. Es lo que haría un MeshMatcapMaterial con mapa de AO.
La oclusión aquí sale del nodo AO de Cycles (no se comparó con una textura horneada): NO se horneó a textura en esta ronda.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/04_horneado.py
"""
import json
import sys

sys.path.insert(0, "/work")
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
import comun as c  # noqa: E402

CENTRO = Vector((-0.53, 0.0, -0.10))
VISTA_A = dict(lente=70, pos=(-1.6, -9.0, 0.9), mira=tuple(CENTRO), res=(320, 185))
VISTA_B = dict(lente=70, pos=(7.2, 5.2, 2.2), mira=tuple(CENTRO), res=(320, 185))

sc = c.limpiar()
principales, acentos = c.sustituto()
objetos = principales + acentos
c.iluminar("estudio")


def capturar_matcap(mat, nombre):
    """Esfera con el material completo, cámara ortográfica en la dirección de la vista A."""
    for o in objetos:
        o.hide_render = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=96, ring_count=48, location=CENTRO)
    esf = bpy.context.object
    bpy.ops.object.shade_smooth()
    esf.data.materials.append(mat)
    cam = c.camara(**VISTA_A)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.0
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.view_settings.view_transform = "AgX"
    rgba = c.leer(c.render(f"{c.TMP}/matcap-{nombre}-crudo.png", 32))
    cam.data.type = "PERSP"
    bpy.data.objects.remove(esf, do_unlink=True)
    for o in objetos:
        o.hide_render = False
    ruta = f"{c.SALIDA}/matcap-{nombre}.png"
    c.guardar(rgba[..., :3] * rgba[..., 3:4], ruta)
    return ruta


def material_matcap(ruta, nombre, ao=0.75, alfa=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type = "NORMAL"
    vt.convert_from, vt.convert_to = "WORLD", "CAMERA"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (0.485, 0.485, 0.0)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(ruta)
    tex.extension = "EXTEND"
    occ = nt.nodes.new("ShaderNodeAmbientOcclusion")
    occ.inputs["Distance"].default_value = 0.6
    occ.samples = 16
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 1.0 - ao
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(geo.outputs["Normal"], vt.inputs[0])
    L(vt.outputs[0], mp.inputs["Vector"])
    L(mp.outputs[0], tex.inputs["Vector"])
    L(occ.outputs["AO"], mr.inputs["Value"])
    L(tex.outputs["Color"], mul.inputs[0])
    L(mr.outputs["Result"], mul.inputs["Scale"])
    L(mul.outputs["Vector"], em.inputs["Color"])
    if alfa < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = alfa
        L(tr.outputs[0], mix.inputs[1])
        L(em.outputs[0], mix.inputs[2])
        L(mix.outputs[0], out.inputs["Surface"])
    else:
        L(em.outputs[0], out.inputs["Surface"])
    return m


def poner(m1, m2):
    for o in principales:
        o.data.materials.clear()
        o.data.materials.append(m1)
    for o in acentos:
        o.data.materials.clear()
        o.data.materials.append(m2)


def tesela(nombre, vista, transform, miniaturas=()):
    c.camara(**vista)
    sc.view_settings.view_transform = transform
    rgba = c.leer(c.render(f"{c.TMP}/horno-{nombre}.png"))
    crudos[nombre] = rgba
    comp = c.sobre_fondo(rgba)
    x = 4 if vista is VISTA_A else comp.shape[1] - 4 - 68 * len(miniaturas)
    y = comp.shape[0] - 68
    for ruta in miniaturas:  # la textura usada, a la vista en una esquina vacía
        mini = c.leer(ruta)[..., :3].reshape(64, 4, 64, 4, 3).mean(axis=(1, 3))
        comp[y:y + 64, x:x + 64] = mini
        x += 68
    return comp


crudos, medidas = {}, {}
teselas = []
for fam, alfa in (("iridiscente", 1.0), ("vidrio", 0.6)):
    completo = c.vestir(principales, acentos, fam, "marca")
    mc1 = capturar_matcap(completo[0], f"{fam}-azul")
    mc2 = capturar_matcap(completo[1], f"{fam}-lima")
    vistas = (("A", VISTA_A), ("B", VISTA_B)) if fam == "iridiscente" else (("A", VISTA_A),)
    barato = (material_matcap(mc1, f"{fam}-mc", alfa=alfa), material_matcap(mc2, f"{fam}-mc-acento", alfa=alfa))
    rot = c.ROTULOS[fam].split(" · ")[0]
    for letra, vista in vistas:
        poner(*completo)
        nota = "vista de captura" if letra == "A" else "cámara al otro lado"
        teselas.append((tesela(f"{fam}-{letra}-completo", vista, "AgX"), f"{rot} completo · {nota}"))
        poner(*barato)
        que = "MatCap + oclusión" if alfa == 1.0 else "MatCap + alfa 0,6, sin refracción"
        teselas.append((tesela(f"{fam}-{letra}-barato", vista, "Standard", (mc1, mc2)), f"{rot} barato · {que}"))
        d, la, lb = c.diferencia(crudos[f"{fam}-{letra}-completo"], crudos[f"{fam}-{letra}-barato"])
        medidas[f"{fam}-{letra}"] = {"delta_L_medio": round(d, 3), "L_media_completo": round(la, 3),
                                     "L_media_barato": round(lb, 3)}
        print("MEDIDA", fam, letra, medidas[f"{fam}-{letra}"])

with open(f"{c.SALIDA}/horneado-medidas.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
c.hoja(teselas, 2, f"{c.SALIDA}/05-horneado.png", "Completo (izquierda) frente a barato para móvil (derecha)")
