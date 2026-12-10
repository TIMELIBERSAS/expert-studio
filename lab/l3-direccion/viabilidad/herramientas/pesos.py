#!/usr/bin/env python3
"""Suma lo que descarga cada enfoque, sin comprimir y con gzip (solo el texto se comprime).

Uso:  python3 pesos.py <carpeta de la página>
"""
import gzip
import os
import sys

base = sys.argv[1]
PAGINA = ["index.html", "estilo.css", "js/app.js"]
MOTOR = ["js/comun.js", "js/hilos.js", "js/ave-capas.js", "js/ambiente.js", "local/three.module.js", "local/three.core.js"]
ENFOQUES = {
    "1 tiempo real": PAGINA + MOTOR + ["js/ave-3d.js"],
    "2 video horizontal": ["local/bucle-16x9.mp4"],
    "2 video vertical": ["local/bucle-9x16.mp4"],
    "3 híbrido": PAGINA + MOTOR + ["local/fondo.webp", "local/cuerpo.webp", "local/ala_cerca.webp", "local/ala_lejos.webp"],
}
for nombre, archivos in ENFOQUES.items():
    crudo = comprimido = 0
    for a in archivos:
        ruta = os.path.join(base, a)
        if not os.path.exists(ruta):
            print(f"  falta {a}")
            continue
        datos = open(ruta, "rb").read()
        crudo += len(datos)
        comprimido += len(gzip.compress(datos, 6)) if a.endswith((".js", ".css", ".html")) else len(datos)
    print(f"{nombre:22s} sin comprimir {crudo / 1e6:5.2f} MB · con gzip {comprimido / 1e6:5.2f} MB")
for a in sorted(os.listdir(os.path.join(base, "local"))):
    print(f"  local/{a}: {os.path.getsize(os.path.join(base, 'local', a))} bytes")
