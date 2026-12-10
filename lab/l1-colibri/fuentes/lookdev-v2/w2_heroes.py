"""ES-0020 V2 · Planos héroe sobre la malla V2: A, B (volumen único), C1, C2, C3 y N, color y gris.

Misma cámara héroe que la V1 y la primera parte. Cada reparto con su luz (w_comun.LUZ_DE). En 16x9
se repite cada reparto «sin fondo»: solo las luces delanteras, nada luminoso detrás del colibrí.
Es el sustituto en Cycles de lo que vio el visor (el cristal refracta un fondo casi negro); no es
una medida en navegador.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w2_heroes.py -- 16x9
     blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w2_heroes.py -- 9x16
Escribe en /work/v2/out-mallav2/: heroe-v2-<formato>-<reparto>.png, heroes-v2-<formato>.json y las
láminas 11, 14, 15 y 16 (16x9) o 12 (9x16).
"""
import json
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
import w_comun as w  # noqa: E402
from v2_comun import c  # noqa: E402

formato = sys.argv[sys.argv.index("--") + 1]
assert formato in ("16x9", "9x16"), formato

medidas, comp, sinf = {"formato": formato, "malla": "colibri_v2_heroe", "sin_fondo_luces": sorted(w.SIN_FONDO)}, {}, {}
for reparto in w.ORDEN:
    v.limpiar()
    raiz, O = w.cargar(reparto)
    v.camara_heroe(formato)
    z = w.zonas(O)
    w.vestir(O, reparto)
    v.iluminar(w.LUZ_DE[reparto])
    rgba = v.render(f"{w.TMP}/heroe-v2-{formato}-{reparto}.png")
    m = v.medir(rgba, z)
    m.update(v.brillos(rgba))
    m["luz"] = w.LUZ_DE[reparto]
    m["malla"] = O["archivo"]
    comp[reparto] = c.sobre_fondo(rgba)
    c.guardar(comp[reparto], f"{w.SAL}/heroe-v2-{formato}-{reparto}.png")
    if formato == "16x9":
        v.iluminar(w.LUZ_DE[reparto], solo=w.SIN_FONDO)
        r2 = v.render(f"{w.TMP}/heroe-v2-sinfondo-{reparto}.png")
        s = v.medir(r2, z)
        m["sin_fondo"] = {k: s[k] for k in ("objeto_fundido_pct", "delta_L_medio_objeto", "L_media_objeto",
                                              "contraste_borde_pct", "croma_media_objeto", "zonas")}
        sinf[reparto] = c.sobre_fondo(r2)
    medidas[reparto] = m
    print("MEDIDA", formato, reparto, "fundido", m["objeto_fundido_pct"], "dL", m["delta_L_medio_objeto"], "borde", m["contraste_borde_pct"],
          "croma", m["croma_media_objeto"], m["croma_p95_objeto"], "quemados", m["pixeles_quemados_pct"], "manchas", m["manchas_de_brillo"],
          "zonas", {k: d.get("fundido_pct") for k, d in m["zonas"].items()},
          "SIN FONDO", {k: val for k, val in m.get("sin_fondo", {}).items() if k != "zonas"},
          {k: d.get("fundido_pct") for k, d in m.get("sin_fondo", {}).get("zonas", {}).items()})


def zf(m, k):
    d = m["zonas"].get(k, {})
    return v.n(d["fundido_pct"], 0) + " %" if d.get("pixeles") else "—"


def pie(r):
    m = medidas[r]
    return f"fundido {v.n(m['objeto_fundido_pct'], 0)} % · cuerpo {zf(m, 'cuerpo')} · tent. {zf(m, 'tentaculo')} · alas {zf(m, 'alas')}"


if formato == "16x9":
    c.hoja([(v.reducir(comp[r], 2), w.ROTULOS[r]) for r in w.ORDEN], 2, f"{w.SAL}/11-v2-heroes-16x9.png",
           "Malla V2 · seis repartos · misma cámara · exploración")
    c.hoja([(v.reducir(c.gris(comp[r]), 2), f"{w.CORTO[r]} · {pie(r)}") for r in w.ORDEN], 2, f"{w.SAL}/16-v2-heroes-16x9-gris.png",
           "Malla V2 · los mismos en gris · «fundido» = parte que no se separa del fondo")
    t = []
    for r in w.ORDEN:
        s = medidas[r]["sin_fondo"]
        t.append((v.reducir(sinf[r], 2), f"{w.CORTO[r]} sin luz detrás · fundido {v.n(s['objeto_fundido_pct'], 0)} % · L {v.n(s['L_media_objeto'], 2)}"))
    c.hoja(t, 2, f"{w.SAL}/14-v2-sin-fondo.png", "Malla V2 · solo luces delanteras (sustituto en Cycles del fondo negro del visor)")
    t = []
    for r, nombre in (("cristal", "B · Cristal"), ("hibrido-alas", "C1 · Alas de cristal")):
        antes = c.leer(f"/work/v2/out/heroe-16x9-{r}.png")
        t.append((v.reducir(antes[..., :3], 2), f"{nombre} · malla V1"))
        t.append((v.reducir(comp[r], 2), f"{nombre} · malla V2"))
    c.hoja(t, 2, f"{w.SAL}/15-v2-malla-antes-despues.png", "Malla V1 frente a V2 · misma luz · C1 mismo material; B con absorción 0,065 (V1) y 0,025 (V2)")
else:
    c.hoja([(v.reducir(comp[r], 3), f"{w.CORTO[r]} · fund. {v.n(medidas[r]['objeto_fundido_pct'], 0)} %") for r in w.ORDEN],
           3, f"{w.SAL}/12-v2-heroes-9x16.png", "Malla V2 · seis repartos en 9:16 · exploración")
with open(f"{w.SAL}/heroes-v2-{formato}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
