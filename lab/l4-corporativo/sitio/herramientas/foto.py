#!/usr/bin/env python3
"""Capturas y grabación con Chromium sin pantalla, dentro de la jaula (sin red). Solo biblioteca estándar.

Uso:  python3 /work/sitio/recorrido/herramientas/foto.py /work/trabajos.json
La página se sirve desde /work/sitio. OJO: el WebGL es por software (SwiftShader):
sirve para ver la imagen y medir bytes, NO para medir cuadros por segundo.

trabajos.json = {"capturas": [{"nombre", "url", "ancho", "alto", "dpr", "t", "opciones", "espera", "js"}],
                 "videos": [{"url", "ancho", "alto", "fps", "duracion", "subcuadros", "crf", "salida"}]}
Una captura sin "url" reutiliza la página anterior. "js" se evalúa antes de la foto y se imprime.
"""
import base64
import functools
import json
import os
import subprocess
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PUERTO = 8765


class Servidor(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".webp": "image/webp", ".mp4": "video/mp4"}

    def log_message(self, *a):
        pass


def servir():
    s = ThreadingHTTPServer(("127.0.0.1", PUERTO), functools.partial(Servidor, directory="/work/sitio"))
    threading.Thread(target=s.serve_forever, daemon=True).start()


class CDP:
    def __init__(self):
        reservados = []
        while not reservados or reservados[-1] < 4:  # dejar libres de sorpresas los descriptores 3 y 4
            reservados.append(os.open(os.devnull, os.O_RDONLY))
        r_cr, self.w = os.pipe()
        self.r, w_cr = os.pipe()

        def antes():
            os.dup2(r_cr, 3)
            os.dup2(w_cr, 4)

        self.proc = subprocess.Popen(
            ["/usr/lib/chromium/chromium", "--headless=new", "--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
             "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--remote-debugging-pipe", "--user-data-dir=/tmp/perfil",
             "--hide-scrollbars", "--disable-dev-shm-usage", "--no-first-run", "--no-default-browser-check",
             "--disable-background-networking", "--autoplay-policy=no-user-gesture-required", "about:blank"],
            preexec_fn=antes, close_fds=False, stdout=subprocess.DEVNULL, stderr=open("/work/chromium.log", "w"))
        os.close(r_cr)
        os.close(w_cr)
        self.buf = bytearray()
        self.n = 0
        self.eventos = []
        t = self.pedir("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sesion = self.pedir("Target.attachToTarget", {"targetId": t, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Network.enable", "Log.enable"):
            self.pagina(m)

    def leer(self):
        while True:
            i = self.buf.find(b"\0")
            if i >= 0:
                msg = bytes(self.buf[:i])
                del self.buf[: i + 1]
                return json.loads(msg)
            d = os.read(self.r, 1 << 20)
            if not d:
                raise RuntimeError("Chromium se cerró; ver chromium.log")
            self.buf += d

    def pedir(self, metodo, params=None, sesion=None):
        self.n += 1
        mio = self.n
        m = {"id": mio, "method": metodo, "params": params or {}}
        if sesion:
            m["sessionId"] = sesion
        datos = json.dumps(m).encode() + b"\0"
        while datos:
            datos = datos[os.write(self.w, datos):]
        while True:
            r = self.leer()
            if r.get("id") == mio:
                if "error" in r:
                    raise RuntimeError(f"{metodo}: {r['error']}")
                return r.get("result", {})
            self.eventos.append(r)

    def pagina(self, metodo, params=None):
        return self.pedir(metodo, params, self.sesion)

    def js(self, expr):
        r = self.pagina("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", str(r["exceptionDetails"])))
        return r["result"].get("value")

    def abrir(self, url, ancho, alto, dpr):
        self.pagina("Emulation.setDeviceMetricsOverride", {"width": ancho, "height": alto, "deviceScaleFactor": dpr, "mobile": False})
        self.pagina("Page.navigate", {"url": "about:blank"})
        time.sleep(0.2)
        self.eventos.clear()
        self.pagina("Page.navigate", {"url": f"http://127.0.0.1:{PUERTO}/{url}"})
        fin = time.time() + 90
        while time.time() < fin:
            time.sleep(0.4)
            try:
                if self.js("window.__listo === true"):
                    return True
            except RuntimeError:
                pass
        print("  AVISO: la página no avisó que estaba lista")
        return False

    def foto(self, formato="png"):
        p = {"format": formato}
        if formato == "jpeg":
            p["quality"] = 96
        return base64.b64decode(self.pagina("Page.captureScreenshot", p)["data"])

    def cuadro(self, t, opciones):
        self.js(f"window.__cuadro({t}, {json.dumps(opciones)}).then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true)))))")

    def informe(self):
        self.js("1")
        urls, bytes_, ids = [], 0, {}
        for e in self.eventos:
            m, p = e.get("method"), e.get("params", {})
            if m == "Runtime.consoleAPICalled" and p["type"] in ("error", "warning"):
                print("  consola:", p["type"], " ".join(str(a.get("value", a.get("description", ""))) for a in p["args"])[:1500])
            elif m == "Runtime.exceptionThrown":
                print("  EXCEPCIÓN:", p["exceptionDetails"].get("exception", {}).get("description", p["exceptionDetails"])[:1500])
            elif m == "Log.entryAdded" and p["entry"]["level"] == "error":
                print("  log:", p["entry"]["text"][:500], p["entry"].get("url", ""))
            elif m == "Network.requestWillBeSent":
                u = p["request"]["url"]
                ids[p["requestId"]] = u
                urls.append(u)
            elif m == "Network.loadingFinished" and p["requestId"] in ids:
                bytes_ += p["encodedDataLength"]
        fuera = [u for u in urls if not u.startswith((f"http://127.0.0.1:{PUERTO}/", "data:", "blob:", "about:"))]
        print(f"  peticiones: {len(urls)} · bytes recibidos: {int(bytes_)} · externas: {len(fuera)} {fuera[:3]}")


def main():
    trabajos = json.load(open(sys.argv[1]))
    os.makedirs("/work/capturas", exist_ok=True)
    servir()
    c = CDP()
    for j in trabajos.get("capturas", []):
        t0 = time.time()
        print(j["nombre"])
        if "url" in j:
            c.abrir(j["url"], j["ancho"], j["alto"], j.get("dpr", 1))
        if "t" in j:
            try:
                c.cuadro(j["t"], j.get("opciones", {}))
            except RuntimeError as e:
                print("  cuadro:", e)
        if "js" in j:
            try:
                print("  js:", c.js(j["js"]))
            except RuntimeError as e:
                print("  js:", e)
        time.sleep(j.get("espera", 0.3))
        open(f"/work/capturas/{j['nombre']}.png", "wb").write(c.foto())
        c.informe()
        c.eventos.clear()
        print(f"  {time.time() - t0:.1f} s")

    for v in trabajos.get("videos", []):
        fps, dur, sub = v["fps"], v["duracion"], v.get("subcuadros", 1)
        total = int(round(fps * dur))
        c.abrir(v["url"], v["ancho"], v["alto"], 1)
        filtros = []
        if sub > 1:  # desenfoque de movimiento: promedio de subcuadros
            filtros += [f"tmix=frames={sub}", f"select='eq(mod(n\\,{sub})\\,{sub - 1})'", f"setpts=N/{fps}/TB"]
        # resplandor suave, propio de lo prerenderizado
        grafo = (",".join(filtros) + "," if filtros else "") + \
            "format=gbrp,split[a][b];[b]curves=all='0/0 0.55/0.02 1/0.75',gblur=sigma=11[g];[a][g]blend=all_mode=screen:all_opacity=0.55," \
            "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,sidedata=mode=delete:type=ICC_PROFILE"
        ff = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(fps * sub), "-i", "-",
             "-filter_complex", grafo, "-r", str(fps), "-c:v", "libx264", "-preset", "slow", "-crf", str(v.get("crf", 23)),
             # rango y matriz estándar: si no, el navegador aplasta el contraste
             "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-profile:v", "high", "-movflags", "+faststart", "-an", v["salida"]], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(total):
            for s in range(sub):
                t = (i + 0.6 * s / sub) / fps
                c.cuadro(t, {})
                ff.stdin.write(c.foto("jpeg"))
            if i % 30 == 0:
                print(f"  cuadro {i}/{total} · {time.time() - t0:.0f} s", flush=True)
        ff.stdin.close()
        ff.wait()
        c.informe()
        print(f"video: {v['salida']} · {os.path.getsize(v['salida'])} bytes · {time.time() - t0:.0f} s")
    c.proc.kill()


main()
