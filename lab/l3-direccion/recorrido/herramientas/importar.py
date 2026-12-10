#!/usr/bin/env python3
"""Importa las capas en 4K que entregan los especialistas y actualiza momentos.json.

Uso:  python3 importar.py <carpeta con una subcarpeta por momento> <carpeta de la página>

En cada subcarpeta (apertura, universo, gastro, travel, operis, ecosistema) espera:
  fondo-16x9.png (3840x2160, opaco) · sujeto-16x9.png (alfa) · frente-16x9.png (opcional, alfa)
  y lo mismo con -9x16 (2160x3840).
Escribe local/capas/<momento>/<capa>-<formato>-<ancho>.webp en varios tamaños y reescribe el bloque
de ese momento. Un momento sin fondo-16x9.png se deja como estaba. Solo biblioteca estándar y ffmpeg.
"""
import json
import os
import struct
import subprocess
import sys

ANCHOS = {"16x9": [1280, 1920, 2560, 3840], "9x16": [720, 1080, 1440, 2160]}
CALIDAD = {"fondo": 82, "sujeto": 90, "frente": 82}


def medidas(ruta):
    """(ancho, alto, tiene_alfa) leídos de la cabecera PNG."""
    with open(ruta, "rb") as f:
        cabecera = f.read(26)
    if cabecera[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("no es un PNG")
    ancho, alto = struct.unpack(">II", cabecera[16:24])
    return ancho, alto, cabecera[25] in (4, 6)


def convertir(png, destino, ancho, alto, capa):
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", png, "-vf", f"scale={ancho}:{alto}:flags=lanczos",
         "-c:v", "libwebp", "-quality", str(CALIDAD[capa]), "-pix_fmt", "yuv420p" if capa == "fondo" else "yuva420p", destino],
        check=True)


def importar(origen, pagina, momento):
    capas = {}
    for formato, anchos in ANCHOS.items():
        for capa in CALIDAD:
            png = os.path.join(origen, f"{capa}-{formato}.png")
            if not os.path.isfile(png):
                continue
            ancho, alto, alfa = medidas(png)
            esperado = 16 / 9 if formato == "16x9" else 9 / 16
            if abs(ancho / alto - esperado) > 0.02:
                print(f"  {capa}-{formato}: mide {ancho}x{alto}, no es {formato}; se ignora")
                continue
            if capa != "fondo" and not alfa:
                print(f"  {capa}-{formato}: no tiene transparencia y taparía todo; se ignora")
                continue
            sale = [a for a in anchos if a <= ancho] or [ancho - ancho % 2]
            if ancho < anchos[-1]:
                print(f"  {capa}-{formato}: llegó a {ancho} px, no a {anchos[-1]}")
            ruta = f"local/capas/{momento}/{capa}-{formato}"
            os.makedirs(os.path.join(pagina, os.path.dirname(ruta)), exist_ok=True)
            for a in sale:
                destino = os.path.join(pagina, f"{ruta}-{a}.webp")
                convertir(png, destino, a, round(a * alto / ancho / 2) * 2, capa)
                print(f"  {ruta}-{a}.webp · {os.path.getsize(destino) // 1024} KB")
            capas.setdefault(formato, {})[capa] = {"ruta": ruta, "anchos": sale}
    return capas


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    entrega, pagina = sys.argv[1], sys.argv[2]
    ruta_config = os.path.join(pagina, "momentos.json")
    with open(ruta_config, encoding="utf-8") as f:
        config = json.load(f)
    cambiados = []
    for m in config["momentos"]:
        origen = os.path.join(entrega, m["id"])
        if not os.path.isdir(origen):
            continue
        print(m["id"])
        capas = importar(origen, pagina, m["id"])
        if "fondo" not in capas.get("16x9", {}):
            print("  falta fondo-16x9.png: el momento sigue como estaba")
            continue
        if "9x16" not in capas:
            print("  sin versión vertical: en móvil se verá la horizontal recortada")
        m.pop("ave", None)
        m["capas"] = capas
        m["provisional"] = False
        cambiados.append(m["id"])
    with open(ruta_config, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Actualizados:", ", ".join(cambiados) or "ninguno")


if __name__ == "__main__":
    main()
