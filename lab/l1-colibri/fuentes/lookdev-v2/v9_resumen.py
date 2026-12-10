"""ES-0020 · Resumen: reúne las cifras clave de los JSON de /work/v2/out/ en uno solo, legible.

No renderiza nada. Uso:
blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v9_resumen.py
Escribe /work/v2/out/resumen-medidas.json e imprime las mismas filas.
"""
import json
import os

SAL = "/work/v2/out"
CLAVES = ["objeto_pct_del_encuadre", "objeto_fundido_pct", "delta_L_medio_objeto", "L_media_objeto",
          "contraste_borde_pct", "croma_media_objeto", "croma_p95_objeto", "pixeles_quemados_pct", "lima_pct",
          "brillo_pct_del_objeto", "manchas_de_brillo", "manchas_menores_de_6_px",
          "cobertura_medida_pct", "distancia_camara", "el_sujeto_toca_el_borde", "luz"]
resumen = {}
for archivo in sorted(os.listdir(SAL)):
    if not archivo.endswith(".json") or archivo in ("resumen-medidas.json", "portabilidad.json", "sonda.json"):
        continue
    with open(os.path.join(SAL, archivo), encoding="utf-8") as f:
        doc = json.load(f)
    filas = {}
    for k, m in doc.items():
        if not isinstance(m, dict) or "objeto_fundido_pct" not in m:
            continue
        fila = {c: m[c] for c in CLAVES if c in m}
        for zona, zz in m.get("zonas", {}).items():
            if "fundido_pct" in zz:
                fila[f"fundido_{zona}"] = zz["fundido_pct"]
        filas[k] = fila
        print(archivo, "|", k, "|", json.dumps(fila, ensure_ascii=False))
    resumen[archivo] = filas
with open(os.path.join(SAL, "resumen-medidas.json"), "w", encoding="utf-8") as f:
    json.dump(resumen, f, indent=1, ensure_ascii=False)
