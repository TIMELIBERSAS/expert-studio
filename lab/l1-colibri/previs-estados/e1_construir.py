"""ES-0022 · Monta la escena de los tres estados, hornea, mide y exporta.

    blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e1_construir.py

Lee  /work/malla/colibri_B_heroe.glb y /work/modelado/ (línea media del tentáculo, desde /work/ref/logoisotipo.svg).
Escribe en /work/out/: estados.blend, estados.glb, camaras-estados.json, parametros-estados.json.
Tras exportar, corrige en el JSON del GLB la proporción y el campo vertical de cada cámara (corregir_camaras).

Rig mínimo propio (no es el de ES-0023): alas y cola giran rígidas sobre su raíz; cuerpo y ventosas
van pesados a una armadura de 10 huesos (cuerpo, cabeza y 8 del tentáculo).
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, "/work/modelado")
import estados_comun as C  # noqa: E402

GLB_MALLA = "/work/malla/colibri_B_heroe.glb"
SALIDA = "/work/out"
N_SECC = 120
AZUL = (0.12, 0.27, 0.88, 1.0)
GRIS_1 = (0.24, 0.24, 0.25, 1.0)
GRIS_2 = (0.15, 0.15, 0.165, 1.0)
GRIS_TRAMO = (0.115, 0.118, 0.128, 1.0)
GRIS_SUELO = (0.075, 0.078, 0.085, 1.0)


def limpiar():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def importar_colibri():
    bpy.ops.import_scene.gltf(filepath=GLB_MALLA)
    piezas = {}
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        clave = o.name.replace("colibri_", "").replace("_B_heroe", "")
        o.name = "colibri_" + clave
        o.data.name = o.name
        o.rotation_mode = "QUATERNION"
        o.color = AZUL
        piezas[clave] = o
    falta = {"cuerpo", "ala_izq", "ala_der", "cola", "ventosas"} - set(piezas)
    if falta:
        raise RuntimeError("faltan piezas en el GLB: %s" % sorted(falta))
    return piezas


def linea_media():
    import colibri_malla as M
    D = M.leer()
    E = M.secciones(D, N_SECC)
    c = np.asarray(M.a3([(p[0], p[1], 0.0) for p in E["c"]]), float)
    radio = np.hypot(*E["u"].T) / 400.0
    return c, radio, int(E["j0"])


def parametro(ob, c, radio):
    """Para cada vértice, la sección más cercana (distancia normalizada por el radio del anillo)."""
    n = len(ob.data.vertices)
    co = np.empty(n * 3)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    d = np.linalg.norm(co[:, None, :] - c[None, :, :], axis=2) / np.maximum(radio, 0.012)[None, :]
    return np.argmin(d, axis=1).astype(float)


def pesar(ob, j, j0):
    """Grupos de vértices: cuerpo, cabeza, tent_00..07, con mezcla suave en cada articulación."""
    seg = (N_SECC - j0) / C.N_TENT
    nombres = ["cuerpo", "cabeza"] + ["tent_%02d" % k for k in range(C.N_TENT)]
    grupos = {n: ob.vertex_groups.new(name=n) for n in nombres}
    for i, jj in enumerate(j):
        w = {}
        if jj < j0 - seg * 0.35:
            wc = 1.0 - C.suave((jj - 26.0) / 16.0)
            w["cabeza"], w["cuerpo"] = wc, 1.0 - wc
        else:
            t = (jj - j0) / seg
            k = int(min(C.N_TENT - 1, max(0, round(t))))
            s = C.suave((t - k) / 0.7 + 0.5)
            abajo = "cuerpo" if k == 0 else "tent_%02d" % (k - 1)
            w[abajo], w["tent_%02d" % k] = 1.0 - s, s
        for nombre, valor in w.items():
            if valor > 1e-4:
                grupos[nombre].add([i], float(valor), "REPLACE")


def armadura(c, j0, raiz):
    arm = bpy.data.armatures.new("colibri_armadura")
    ob = bpy.data.objects.new("colibri_armadura", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    b = arm.edit_bones.new("cuerpo")
    b.head, b.tail = (0.12, 0, -0.05), (0.12, 0, 0.07)
    cab = arm.edit_bones.new("cabeza")
    cab.head, cab.tail, cab.parent = Vector(c[34]), Vector(c[0]), b
    previo = b
    seg = (N_SECC - j0) / C.N_TENT
    for k in range(C.N_TENT):
        e = arm.edit_bones.new("tent_%02d" % k)
        e.head = Vector(c[int(round(j0 + k * seg))])
        e.tail = Vector(c[int(round(j0 + (k + 1) * seg))])
        e.parent = previo
        e.use_connect = k > 0
        previo = e
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.parent = raiz
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def origen_en(ob, punto, raiz):
    """Mueve el origen de una pieza rígida a su bisagra y la cuelga de la raíz."""
    ob.data.transform(Matrix.Translation(-Vector(punto)))
    ob.location = punto
    ob.parent = raiz


def volumen(nombre, centro, medidas, giro, forma, color):
    if forma == "cilindro":
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.5, depth=1.0)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.data.name = nombre
    ob.location, ob.scale, ob.rotation_euler = centro, medidas, (0, 0, giro)
    ob.color = color
    return ob


def vacio(nombre, tam=0.1):
    ob = bpy.data.objects.new(nombre, None)
    ob.empty_display_size = tam
    bpy.context.scene.collection.objects.link(ob)
    return ob


def crear_camara(nombre, formato):
    dat = bpy.data.cameras.new(nombre)
    if formato == "16x9":
        dat.sensor_fit, dat.sensor_width = "HORIZONTAL", C.SENSOR
    else:
        dat.sensor_fit, dat.sensor_height = "VERTICAL", C.SENSOR
    dat.clip_start, dat.clip_end = 0.1, 200.0
    ob = bpy.data.objects.new(nombre, dat)
    ob.rotation_mode = "QUATERNION"
    bpy.context.scene.collection.objects.link(ob)
    return ob


class Continuo:
    """Evita el cambio de signo del cuaternión entre fotogramas."""

    def __init__(self):
        self.previo = {}

    def __call__(self, clave, q):
        p = self.previo.get(clave)
        if p is not None and p.dot(q) < 0:
            q = -q
        self.previo[clave] = q.copy()
        return q


def rot(eje, ang):
    return Matrix.Rotation(ang, 3, eje)


def hornear(esc, raiz, arm, piezas, camaras, lentes, miras):
    cont = Continuo()
    reposo = {pb.name: arm.data.bones[pb.name].matrix_local.to_3x3() for pb in arm.pose.bones}
    dirs = {n: (arm.data.bones[n].tail_local - arm.data.bones[n].head_local).normalized() for n in reposo}
    for f in range(C.F_FIN + 1):
        col = C.colibri(f)
        raiz.location = col["pos"]
        R = rot("Z", col["rumbo"]) @ rot("Y", -col["cabeceo"]) @ rot("X", col["alabeo"])
        raiz.rotation_quaternion = cont("raiz", R.to_quaternion())
        raiz.keyframe_insert("location", frame=f)
        raiz.keyframe_insert("rotation_quaternion", frame=f)

        a = C.alas(f)
        for nombre, lado in (("ala_izq", 1.0), ("ala_der", -1.0)):
            Ra = rot("X", lado * a["bate"]) @ rot("Z", -lado * a["barre"]) @ rot("X", -lado * a["abre"])
            piezas[nombre].rotation_quaternion = cont(nombre, Ra.to_quaternion())
            piezas[nombre].keyframe_insert("rotation_quaternion", frame=f)
        piezas["cola"].rotation_quaternion = cont("cola", rot("Y", C.cola(f)).to_quaternion())
        piezas["cola"].keyframe_insert("rotation_quaternion", frame=f)

        cb = C.cabeza(f)
        poses = {"cabeza": rot("Z", cb["gira"]) @ rot("Y", cb["baja"])}
        for k, (enr, lat) in enumerate(C.tentaculo(f)):
            n = "tent_%02d" % k
            eje_lat = Vector((0, 1, 0)).cross(dirs[n]).normalized()
            poses[n] = rot("Y", -enr) @ Matrix.Rotation(lat, 3, eje_lat)
        for n, Q in poses.items():
            pb = arm.pose.bones[n]
            pb.rotation_quaternion = cont(n, (reposo[n].inverted() @ Q @ reposo[n]).to_quaternion())
            pb.keyframe_insert("rotation_quaternion", frame=f)

        for formato, cam in camaras.items():
            k = C.camara(formato, f)
            M = Matrix((k["der"], k["arr"], C.v_esc(k["frente"], -1.0))).transposed()
            cam.location = k["pos"]
            cam.rotation_quaternion = cont(cam.name, M.to_quaternion())
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.lens = k["mm"]
            cam.data.keyframe_insert("lens", frame=f)
            lentes[formato].location = (math.degrees(k["campo_v"]), 0, 0)
            lentes[formato].keyframe_insert("location", frame=f)
            miras[formato].location = k["objetivo"]
            miras[formato].keyframe_insert("location", frame=f)


def campos_blender(cam, aspecto):
    """Campos (h, v) leídos de los datos de cámara de Blender, no de estados_comun."""
    d = cam.data
    if d.sensor_fit == "HORIZONTAL":
        h = 2 * math.atan(d.sensor_width / (2 * d.lens))
        return h, 2 * math.atan(math.tan(h / 2) / aspecto)
    v = 2 * math.atan(d.sensor_height / (2 * d.lens))
    return 2 * math.atan(math.tan(v / 2) * aspecto), v


def caja_en_pantalla(dg, mallas, cam, aspecto):
    """Caja del colibrí deformado en pantalla (-1..1), con la cámara evaluada por Blender."""
    cam_ev = cam.evaluated_get(dg)
    inv = np.array(cam_ev.matrix_world.inverted())
    h, v = campos_blender(cam_ev, aspecto)
    xs, ys = [], []
    for ob in mallas:
        ev = ob.evaluated_get(dg)
        me = ev.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        w = np.c_[co.reshape(n, 3), np.ones(n)] @ np.array(ev.matrix_world).T
        q = w @ inv.T
        if (q[:, 2] > -0.05).any():
            return None
        xs.append(q[:, 0] / (-q[:, 2] * math.tan(h / 2)))
        ys.append(q[:, 1] / (-q[:, 2] * math.tan(v / 2)))
    x, y = np.concatenate(xs), np.concatenate(ys)
    return dict(xmin=float(x.min()), xmax=float(x.max()), ymin=float(y.min()), ymax=float(y.max()))


def medir(esc, mallas, camaras, raiz):
    r3 = lambda t: [round(float(v), 4) for v in t]
    informe = {}
    por_fotograma = {fm: [] for fm in camaras}
    for f in range(C.F_FIN + 1):
        esc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for fm, cam in camaras.items():
            caja = caja_en_pantalla(dg, mallas, cam, C.FORMATOS[fm]["aspecto"])
            por_fotograma[fm].append(caja)
    for fm, cam in camaras.items():
        cajas = por_fotograma[fm]
        claves = []
        for est, momento, f in C.CLAVES:
            k = C.camara(fm, f)
            cj = cajas[f]
            claves.append(dict(
                estado=est, momento=momento, fotograma=f, tiempo_s=round(f / C.FPS, 4),
                posicion=r3(k["pos"]), objetivo=r3(k["objetivo"]), focal_mm=round(k["mm"], 3),
                campo_vertical_grados=round(math.degrees(k["campo_v"]), 4),
                previsto=dict(sx=round(k["sx"], 4), sy=round(k["sy"], 4), alto=list(C.ALTO_PREVISTO[fm][est])),
                caja_medida={a: round(b, 4) for a, b in cj.items()},
                alto_medido=round((cj["ymax"] - cj["ymin"]) / 2, 4),
                ancho_medido=round((cj["xmax"] - cj["xmin"]) / 2, 4),
                area_medida=round((cj["ymax"] - cj["ymin"]) * (cj["xmax"] - cj["xmin"]) / 4, 4),
                acimut_grados=round(k["beta"], 2), distancia_m=round(k["d"], 3)))
        por_estado = {}
        for e in C.ESTADOS:
            fs = [f for f in range(C.F_FIN + 1) if C.estado_de(f) == e["id"]]
            altos = [(cajas[f]["ymax"] - cajas[f]["ymin"]) / 2 for f in fs]
            borde = [max(abs(cajas[f][a]) for a in ("xmin", "xmax", "ymin", "ymax")) for f in fs]
            areas = [(cajas[f]["ymax"] - cajas[f]["ymin"]) * (cajas[f]["xmax"] - cajas[f]["xmin"]) / 4 for f in fs]
            por_estado[e["id"]] = dict(fotogramas=[fs[0], fs[-1]], alto_min=round(min(altos), 4),
                                       alto_max=round(max(altos), 4), area_min=round(min(areas), 4),
                                       area_max=round(max(areas), 4), fotograma_area_min=fs[int(np.argmin(areas))],
                                       borde_max=round(max(borde), 4),
                                       fotograma_borde_max=fs[int(np.argmax(borde))])
        largo = lambda pts: float(sum(C.v_norma(C.v_resta(b, a)) for a, b in zip(pts, pts[1:])))
        e3 = range(C.ESTADOS[2]["inicio"], C.F_FIN + 1)
        m2 = [C.mundo2_en_cuadro(fm, f) for f in range(C.F_FIN + 1)]
        viaje = dict(
            recorrido_colibri_E3_m=round(largo([C.colibri(f)["pos"] for f in e3]), 3),
            recorrido_camara_E3_m=round(largo([C.camara(fm, f)["pos"] for f in e3]), 3),
            distancia_al_colibri_E3_m=[round(min(C.camara(fm, f)["d"] for f in e3), 3),
                                       round(max(C.camara(fm, f)["d"] for f in e3), 3)],
            acimut_E3_grados=[round(min(C.camara(fm, f)["beta"] for f in e3), 2),
                              round(max(C.camara(fm, f)["beta"] for f in e3), 2)],
            mundo2_primer_fotograma_en_cuadro=next((f for f, m in enumerate(m2) if m["asoma"]), None),
            mundo2_primer_fotograma_entero=next((f for f, m in enumerate(m2) if m["entero"]), None),
            mundo2_caja_final=[round(v, 4) for v in m2[-1]["caja"]] if m2[-1]["caja"] else None,
            mundo2_entero_al_final=bool(m2[-1]["entero"]),
            mundo2_fotogramas_cortado=C.mundo2_cortado(fm),
            mundo2_fotogramas_cortado_en_E3=[f for f in C.mundo2_cortado(fm) if f >= C.ESTADOS[2]["inicio"]],
            nota="recorridos, distancia y acimut: derivados de estados_comun; mundo 2: proyección de las esquinas "
                 "de sus cajas, sin oclusión")
        muestras = dict(
            posicion=[r3(C.camara(fm, f)["pos"]) for f in range(C.F_FIN + 1)],
            objetivo=[r3(C.camara(fm, f)["objetivo"]) for f in range(C.F_FIN + 1)],
            campo_vertical_grados=[round(math.degrees(C.camara(fm, f)["campo_v"]), 3) for f in range(C.F_FIN + 1)])
        informe[fm] = dict(camara=cam.name, lente="LENTE_" + C.FORMATOS[fm]["sufijo"],
                           resolucion_video=list(C.FORMATOS[fm]["video"]), claves=claves,
                           por_estado=por_estado, viaje_E3=viaje, por_fotograma=muestras)
    return informe


def exportar(ruta):
    quiero = dict(filepath=ruta, export_format="GLB", export_cameras=True, export_animations=True,
                  export_animation_mode="SCENE", export_force_sampling=True, export_frame_range=True,
                  export_optimize_animation_size=False, export_optimize_animation_keep_anim_armature=True,
                  export_optimize_animation_keep_anim_object=True, export_skins=True, export_extras=True,
                  export_yup=True, export_apply=False, use_selection=False, export_frame_step=1,
                  export_bake_animation=False, export_anim_scene_split_object=False)
    admite = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for k in sorted(set(quiero) - admite):
        print("aviso: el exportador no admite %s" % k)
    bpy.ops.export_scene.gltf(**{k: v for k, v in quiero.items() if k in admite})


def corregir_camaras(ruta, informe):
    """Reescribe el JSON del GLB: cada cámara con la proporción y el campo vertical de su formato.

    El exportador de Blender calcula aspectRatio (y, según el ajuste del sensor, yfov) con la resolución de la
    única escena, que es 16:9; la cámara vertical saldría con 1,778. Devuelve los valores de antes y de después.
    """
    with open(ruta, "rb") as fh:
        dat = fh.read()
    n = struct.unpack_from("<I", dat, 12)[0]
    doc = json.loads(dat[20:20 + n].decode("utf-8"))
    cambios = {}
    for cam in doc["cameras"]:
        fm = next(f for f, d in C.FORMATOS.items() if cam.get("name") == "CAM_estados_" + d["sufijo"])
        p = cam["perspective"]
        antes = dict(aspectRatio=p.get("aspectRatio"), yfov=p.get("yfov"))
        p["aspectRatio"] = C.FORMATOS[fm]["aspecto"]
        p["yfov"] = math.radians(informe[fm]["claves"][0]["campo_vertical_grados"])
        cambios[fm] = dict(camara=cam["name"], exportador=antes, escrito=dict(aspectRatio=p["aspectRatio"], yfov=p["yfov"]))
    js = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    resto = dat[20 + n:]
    with open(ruta, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(resto)))
        fh.write(struct.pack("<I4s", len(js), b"JSON"))
        fh.write(js)
        fh.write(resto)
    return cambios


def principal():
    os.makedirs(SALIDA, exist_ok=True)
    limpiar()
    esc = bpy.context.scene
    esc.frame_start, esc.frame_end = 0, C.F_FIN
    esc.render.fps, esc.render.fps_base = C.FPS, 1.0
    esc.render.resolution_x, esc.render.resolution_y = C.FORMATOS["16x9"]["video"]

    piezas = importar_colibri()
    c, radio, j0 = linea_media()
    raiz = vacio("colibri_raiz", 0.3)
    raiz.rotation_mode = "QUATERNION"
    arm = armadura(c, j0, raiz)
    for nombre in ("cuerpo", "ventosas"):
        ob = piezas[nombre]
        pesar(ob, parametro(ob, c, radio), j0)
        ob.parent = arm
        ob.modifiers.new("armadura", "ARMATURE").object = arm
    origen_en(piezas["ala_izq"], C.HOMBRO, raiz)
    origen_en(piezas["ala_der"], (C.HOMBRO[0], -C.HOMBRO[1], C.HOMBRO[2]), raiz)
    origen_en(piezas["cola"], C.RAIZ_COLA, raiz)

    for nombre, centro, medidas, giro, forma in C.mundos():
        color = GRIS_1 if nombre.startswith("MUNDO1") else GRIS_TRAMO if nombre.startswith("TRAMO") else GRIS_2
        volumen(nombre, centro, medidas, giro, forma, color)
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(5, -4, 0))
    bpy.context.active_object.name = "SUELO"
    bpy.context.active_object.color = GRIS_SUELO

    camaras = {fm: crear_camara("CAM_estados_" + d["sufijo"], fm) for fm, d in C.FORMATOS.items()}
    lentes = {fm: vacio("LENTE_" + d["sufijo"]) for fm, d in C.FORMATOS.items()}
    miras = {fm: vacio("MIRA_" + d["sufijo"]) for fm, d in C.FORMATOS.items()}
    marcadores = []
    for e in C.ESTADOS:
        for momento in ("inicio", "decisivo", "fin"):
            m = vacio("MARCA_%s_%s" % (e["id"], momento))
            m.location = C.colibri(e[momento])["pos"]
            m["fotograma"] = e[momento]
            m["tiempo_s"] = e[momento] / C.FPS
            marcadores.append(dict(nombre=m.name, fotograma=e[momento], tiempo_s=round(e[momento] / C.FPS, 4)))
            esc.timeline_markers.new(m.name, frame=e[momento])
    raiz["estados"] = json.dumps(C.ESTADOS, ensure_ascii=False)

    hornear(esc, raiz, arm, piezas, camaras, lentes, miras)
    esc.camera = camaras["16x9"]
    mundo = bpy.data.worlds.new("fondo")
    mundo.color = (0.028, 0.03, 0.036)
    esc.world = mundo

    mallas = [piezas[n] for n in ("cuerpo", "ala_izq", "ala_der", "cola", "ventosas")]
    informe = medir(esc, mallas, camaras, raiz)
    esc.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SALIDA, "estados.blend"))
    exportar(os.path.join(SALIDA, "estados.glb"))
    cambios = corregir_camaras(os.path.join(SALIDA, "estados.glb"), informe)
    for fm, c in cambios.items():
        informe[fm]["aspecto"] = C.FORMATOS[fm]["aspecto"]
        informe[fm]["camara_en_el_glb"] = c
        print("CÁMARA %s: exportador %s -> escrito %s" % (c["camara"], c["exportador"], c["escrito"]))
    with open(os.path.join(SALIDA, "parametros-estados.json"), "w", encoding="utf-8") as fh:
        json.dump(C.parametros(), fh, ensure_ascii=False, indent=1)
    datos = dict(
        id="ES-0022", provisional=True, fps=C.FPS, fotograma_final=C.F_FIN, duracion_s=C.F_FIN / C.FPS,
        clip="estados", tiempo_del_clip="fotograma / fps",
        unidades="metros nominales; ejes de autoría Z arriba (en el GLB, Y arriba)",
        lente="el GLB no anima la lente: cada cámara lleva el campo vertical del fotograma 0 y la proporción de su "
              "formato (camara_en_el_glb); el consumidor fija fov desde LENTE_H/LENTE_V o por_fotograma, y la "
              "proporción desde su ventana",
        convencion_pantalla="x, y en -1..1 (derecha y arriba positivos); alto y ancho como fracción del encuadre",
        estados=C.ESTADOS, marcadores=marcadores, margen=C.MARGEN, tolerancia_centro=C.TOL_CENTRO,
        nodos=dict(raiz="colibri_raiz", armadura="colibri_armadura",
                   huesos=[b.name for b in arm.data.bones],
                   rigidos=["colibri_ala_izq", "colibri_ala_der", "colibri_cola"],
                   pesados=["colibri_cuerpo", "colibri_ventosas"]),
        recorrido_colibri=[[round(v, 4) for v in C.colibri(f)["pos"]] for f in range(C.F_FIN + 1)],
        formatos=informe)
    with open(os.path.join(SALIDA, "camaras-estados.json"), "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)
    print("CONSTRUIDO: %d objetos, glb %d bytes" % (len(bpy.data.objects), os.path.getsize(os.path.join(SALIDA, "estados.glb"))))
    for fm in informe:
        for e, d in informe[fm]["por_estado"].items():
            print("MEDIDA %s %s alto %.3f-%.3f área %.3f-%.3f borde_max %.3f (f %d)"
                  % (fm, e, d["alto_min"], d["alto_max"], d["area_min"], d["area_max"], d["borde_max"],
                     d["fotograma_borde_max"]))
        print("VIAJE %s %s" % (fm, {k: v for k, v in informe[fm]["viaje_E3"].items() if k != "nota"}))


principal()
