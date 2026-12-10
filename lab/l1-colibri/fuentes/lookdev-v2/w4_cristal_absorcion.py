"""ES-0020 V2 · Cristal B sobre el volumen único con dos distancias de absorción (0,065 y 0,025).

Deja medida y versionada la prueba que justificó cambiar la distancia: con la del cuerpo de la
primera parte (0,065) el volumen único sale casi incoloro. Plano héroe 16x9, luz «cristal».

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/w4_cristal_absorcion.py
Escribe /work/v2/out-mallav2/cristal-absorcion-v2.json (no escribe láminas).
"""
import json
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
import w_comun as w  # noqa: E402

COLOR = (0.02, 0.10, 0.70, 1.0)
medidas = {"malla": "colibri_v2_heroe_cristal", "formato": "16x9", "luz": w.LUZ_DE["cristal"], "muestras": 32,
           "guion": "w4_cristal_absorcion.py", "absorcion_color_blender": list(COLOR), "pruebas": {}}
for dist in (0.065, 0.025):
    w.M["cristal-unico"]["absorcion"] = (COLOR, dist)
    v.limpiar()
    raiz, O = w.cargar("cristal")
    v.camara_heroe("16x9")
    z = w.zonas(O)
    w.vestir(O, "cristal")
    v.iluminar(w.LUZ_DE["cristal"])
    m = v.medir(v.render(f"{w.TMP}/cristal-absorcion-{dist}.png"), z)
    medidas["pruebas"][f"distancia_{dist}"] = m
    print("MEDIDA distancia", dist, "croma media", m["croma_media_objeto"], "p95", m["croma_p95_objeto"],
          "fundido", m["objeto_fundido_pct"], "L", m["L_media_objeto"], "borde", m["contraste_borde_pct"])
with open(f"{w.SAL}/cristal-absorcion-v2.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
