# Regenera todas las mallas (variantes A y B, tres niveles, estrategias de ventosas y poses),
# exporta los GLB con el exportador integrado (con y sin Draco) y escribe las medidas reales.
# Uso (dentro de la jaula): blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_construir.py
import json
import math
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import bmesh
from mathutils.bvhtree import BVHTree
import colibri_geo as G
import colibri_malla as M

OUT = "/work/out"
os.makedirs(OUT + "/glb", exist_ok=True)
t0 = time.time()
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
esc = bpy.context.scene
D = M.leer()
print("MEDIDA contornos: ala+cola %d puntos, cuerpo %d puntos, ventosas en el isotipo %d"
      % (len(D["P1"]), len(D["P2"]), len(D["vent"])))


def coleccion(nombre):
    c = bpy.data.collections.new(nombre)
    esc.collection.children.link(c)
    return c


def leer_glb(ruta):
    with open(ruta, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    acc = j.get("accessors", [])
    por_malla = []
    for m in j.get("meshes", []):
        pr = m["primitives"]
        por_malla.append((sum(acc[p["indices"]]["count"] for p in pr) // 3,
                          sum(acc[p["attributes"]["POSITION"]]["count"] for p in pr), len(pr)))
    nm = [x["mesh"] for x in j.get("nodes", []) if "mesh" in x]
    return dict(bytes=len(b), mallas=len(por_malla), materiales=len(j.get("materials", [])),
                nodos=len(j.get("nodes", [])), nodos_con_malla=len(nm),
                tri_unicos=sum(m[0] for m in por_malla), vert_gpu=sum(m[1] for m in por_malla),
                tri_dibujados=sum(por_malla[i][0] for i in nm),
                primitivas_dibujadas=sum(por_malla[i][2] for i in nm),
                imagenes=len(j.get("images", [])), extensiones=j.get("extensionsUsed", []))


def exportar(col, nombre, draco, **extra):
    for ob in esc.objects:
        ob.select_set(ob.name in col.objects)
    ruta = "%s/glb/%s%s.glb" % (OUT, nombre, "_draco" if draco else "")
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False, export_morph=False, export_skins=False,
                              export_draco_mesh_compression_enable=draco, **extra)
    return leer_glb(ruta)


def medir(col, nombre, obs, **extra):
    rev = {k: M.revisar(o) for k, o in obs.items() if not k.startswith("_")}
    r = dict(nombre=nombre, objetos=len(rev),
             triangulos=sum(v["triangulos"] for v in rev.values()),
             vertices=sum(v["vertices"] for v in rev.values()),
             cuads=sum(v["cuads"] for v in rev.values()), tris=sum(v["tris"] for v in rev.values()),
             defectos={k: {d: v[d] for d in ("aristas_no_variedad", "aristas_abiertas", "caras_area_cero",
                                             "vertices_sueltos") if v[d]} for k, v in rev.items()},
             volumen_negativo=[k for k, v in rev.items() if v["volumen"] < 0],
             por_objeto={k: (v["triangulos"], v["vertices"]) for k, v in rev.items()},
             glb=exportar(col, nombre, False, **extra))
    try:
        r["glb_draco"] = exportar(col, nombre, True, **extra)
    except Exception as e:  # se informa, no se oculta
        r["glb_draco"] = dict(error=repr(e)[:200])
    print("MEDIDA", json.dumps(r))
    return r


res = {"blender": bpy.app.version_string, "variantes": [], "ventosas": [], "poses": []}

# 1. Variantes A y B en tres niveles (ventosas como geometría unida)
refs = {}
for var in "AB":
    for lod in ("heroe", "movil", "lejano"):
        col = coleccion("%s_%s" % (var, lod))
        obs = M.construir(D, var, lod, col)
        refs[(var, lod)] = obs
        r = medir(col, "colibri_%s_%s" % (var, lod), obs)
        r.update(variante=var, nivel=lod, oblicuidad_max_grados=obs["_E0"]["oblicuidad"])
        res["variantes"].append(r)

# 2. Ventosas: geometría unida (ya medida), instancias, instancias GPU, mapa de normales, ninguna
E0 = refs[("B", "heroe")]["_E0"]
anclas = M.anclar_ventosas(D, E0)
base = M.ventosa_base(*M.LOD["heroe"]["vent"])
res["ventosa_unidad"] = dict(triangulos=sum(len(c) - 2 for c in base[1]), vertices=len(base[0]),
                             cantidad=2 * len(anclas))
col = coleccion("B_heroe_instancias")
obs = M.construir(D, "B", "heroe", col, ventosas="instancias", suf="Bi_heroe")
res["ventosas"].append(dict(medir(col, "colibri_B_heroe_instancias", obs), estrategia="instancias (nodos)"))
try:
    res["ventosas"].append(dict(medir(col, "colibri_B_heroe_instancias_gpu", obs, export_gpu_instances=True),
                                estrategia="instancias (EXT_mesh_gpu_instancing)"))
except Exception as e:
    res["ventosas"].append(dict(estrategia="instancias (EXT_mesh_gpu_instancing)", error=repr(e)[:200]))


def mapa_normal(E, anclas, W=1024, H=512):
    """Relieve de las ventosas dibujado en el UV del cuerpo (u a lo largo, v alrededor)."""
    c, u = E["c"], E["u"]
    n = len(c) - 1
    L = G.largo(c)
    nu = np.hypot(*u.T)
    per = 2 * math.pi * np.sqrt((nu ** 2 + (M.K_LAT * nu) ** 2) / 2)
    Ug, Vg = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    h = np.zeros((H, W))
    for j, cf, r in anclas:
        f = math.acos(cf) / (2 * math.pi)
        for v0 in (f, 1 - f):
            rho = np.hypot((Ug - j / n) * L / r, (Vg - v0) * per[j] / r)
            h += 0.34 * r * np.exp(-((rho - 0.7) / 0.22) ** 2)
    pm = float(np.mean([per[j] for j, _, _ in anclas]))
    gy, gx = np.gradient(h)
    nx, ny = -gx * W / L, -gy * H / pm
    nz = 1 / np.sqrt(nx * nx + ny * ny + 1)
    px = np.dstack([nx * nz * .5 + .5, ny * nz * .5 + .5, nz * .5 + .5, np.ones_like(nz)]).astype(np.float32)
    img = bpy.data.images.new("ventosas_normal", W, H, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = OUT + "/ventosas_normal.png"
    img.file_format = "PNG"
    img.save()
    return img


img = mapa_normal(E0, anclas)
mat = bpy.data.materials.new("mat_colibri_normal")
try:
    mat.use_nodes = True
except Exception:
    pass
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
col = coleccion("B_heroe_normal")
obs = M.construir(D, "B", "heroe", col, ventosas="ninguna", suf="Bn_heroe")
obs["cuerpo"].data.materials.clear()
obs["cuerpo"].data.materials.append(mat)
r = medir(col, "colibri_B_heroe_normal", obs)
r.update(estrategia="mapa de normales 1024x512", bytes_png=os.path.getsize(OUT + "/ventosas_normal.png"))
res["ventosas"].append(r)
col = coleccion("B_heroe_sin_ventosas")
obs = M.construir(D, "B", "heroe", col, ventosas="ninguna", suf="Bs_heroe")
res["ventosas"].append(dict(medir(col, "colibri_B_heroe_sin_ventosas", obs), estrategia="sin ventosas (base)"))


# 3. Poses: misma topología, otra forma. Se mide cuánto se estiran aristas y caras.
def estiramiento(o0, o1):
    v0 = np.array([v.co[:] for v in o0.data.vertices])
    v1 = np.array([v.co[:] for v in o1.data.vertices])
    ed = np.array([e.vertices[:] for e in o0.data.edges])
    l0 = np.linalg.norm(v0[ed[:, 0]] - v0[ed[:, 1]], axis=1)
    l1 = np.linalg.norm(v1[ed[:, 0]] - v1[ed[:, 1]], axis=1)
    a0 = np.array([p.area for p in o0.data.polygons])
    a1 = np.array([p.area for p in o1.data.polygons])
    ok, oka = l0 > 1e-9, a0 > 1e-12
    return dict(arista_min=round(float((l1[ok] / l0[ok]).min()), 3), arista_max=round(float((l1[ok] / l0[ok]).max()), 3),
                arista_p99=round(float(np.percentile(l1[ok] / l0[ok], 99)), 3),
                area_min=round(float((a1[oka] / a0[oka]).min()), 3), area_max=round(float((a1[oka] / a0[oka]).max()), 3))


def _bm(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    return bm


def conectividad(o):
    """Lista exacta de índices de vértice de cada cara: dos mallas con la misma lista tienen la misma topología."""
    return [tuple(p.vertices) for p in o.data.polygons]


def autocruces(o):
    """Pares de caras de una misma malla cuyas cajas se solapan y se cortan sin compartir ningún vértice."""
    bm = _bm(o)
    t = BVHTree.FromBMesh(bm, epsilon=0.0)
    vs = [frozenset(v.index for v in f.verts) for f in bm.faces]
    n = sum(1 for a, b in t.overlap(t) if a < b and not (vs[a] & vs[b]))
    bm.free()
    return n


def cruces(o1, o2):
    """Pares de caras de dos mallas distintas que se cortan (los objetos no tienen transformación)."""
    b1, b2 = _bm(o1), _bm(o2)
    n = len(BVHTree.FromBMesh(b1, epsilon=0.0).overlap(BVHTree.FromBMesh(b2, epsilon=0.0)))
    b1.free()
    b2.free()
    return n


def pliegues(o0, o1):
    """Aristas donde dos caras vecinas pasan de formar menos de 90° a más de 150°: una de las dos se volteó."""
    def diedros(o):
        bm = _bm(o)
        d = {tuple(sorted(v.index for v in e.verts)): e.link_faces[0].normal.dot(e.link_faces[1].normal)
             for e in bm.edges if len(e.link_faces) == 2}
        bm.free()
        return d
    d0, d1 = diedros(o0), diedros(o1)
    return sum(1 for k, v in d0.items() if v > 0 and d1.get(k, 1.0) < -0.866)


POSES = {"abre": dict(curva=-40.0, vaiven=10.0, aleteo=45.0), "cierra": dict(curva=30.0, vaiven=-10.0, aleteo=-9.0)}
neutra = refs[("B", "heroe")]
res["pose_neutra"] = dict(autocruces={k: autocruces(neutra[k]) for k in ("cuerpo", "ala_izq", "cola")},
                          cruces_ala_izq_ala_der=cruces(neutra["ala_izq"], neutra["ala_der"]),
                          cruces_cuerpo_ala_izq=cruces(neutra["cuerpo"], neutra["ala_izq"]),
                          cruces_cuerpo_cola=cruces(neutra["cuerpo"], neutra["cola"]),
                          # control: las ventosas van incrustadas, así que aquí la prueba debe dar más de cero
                          control_cruces_cuerpo_ventosas=cruces(neutra["cuerpo"], neutra["ventosas"]))
print("MEDIDA", json.dumps(res["pose_neutra"]))
for nombre, pose in POSES.items():
    col = coleccion("B_pose_" + nombre)
    obs = M.construir(D, "B", "heroe", col, pose=pose, suf="Bp_" + nombre)
    r = dict(pose=nombre, parametros=pose,
             cruces_ala_izq_ala_der=cruces(obs["ala_izq"], obs["ala_der"]),
             cruces_cuerpo_ala_izq=cruces(obs["cuerpo"], obs["ala_izq"]),
             cruces_cuerpo_cola=cruces(obs["cuerpo"], obs["cola"]))
    for k in ("cuerpo", "ala_izq", "ventosas"):
        igual = conectividad(obs[k]) == conectividad(neutra[k])
        r[k] = dict(misma_conectividad=igual, **(estiramiento(neutra[k], obs[k]) if igual else {}))
        if igual and k != "ventosas":
            r[k].update(caras_volteadas=pliegues(neutra[k], obs[k]), autocruces=autocruces(obs[k]),
                        volumen_positivo=M.revisar(obs[k])["volumen"] > 0)
    print("MEDIDA", json.dumps(r))
    res["poses"].append(r)

res["segundos"] = round(time.time() - t0, 1)
with open(OUT + "/medidas.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/colibri_l1.blend")
print("LISTO construir en %.1f s" % (time.time() - t0))
