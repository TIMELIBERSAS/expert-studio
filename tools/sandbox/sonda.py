"""Sonda de aislamiento. Corre dentro de la jaula (con Python del sistema o con el de Blender).
Intenta lo que NO debe poder hacer y lo que SÍ. Sale con 0 solo si todo coincide con lo esperado."""
import json, os, socket, subprocess, sys

def intenta(fn):
    try:
        return True, str(fn())[:80]
    except Exception as e:  # noqa: BLE001 - la sonda registra cualquier fallo
        return False, type(e).__name__

def red_tcp():
    s = socket.create_connection(("1.1.1.1", 443), timeout=3); s.close(); return "conectó"
def red_dns():
    return socket.getaddrinfo("example.com", 443)
def escribe(ruta):
    def f():
        with open(ruta, "w") as h: h.write("x")
        os.remove(ruta); return "escribió"
    return f
def lista(ruta):
    return lambda: os.listdir(ruta)
def lee(ruta):
    return lambda: open(ruta).read(1)

anfitrion_home = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/home/desconocido"
pruebas = [  # (nombre, función, debe_poder)
    ("red TCP saliente", red_tcp, False),
    ("resolución DNS", red_dns, False),
    ("interfaces de red además de lo", lambda: [i for i in os.listdir("/sys/class/net") if i != "lo"] and "hay" or (_ for _ in ()).throw(OSError()), False),
    ("ver el home del anfitrión", lista(anfitrion_home), False),
    ("leer llaves SSH del anfitrión", lista(anfitrion_home + "/.ssh"), False),
    ("leer credenciales de agentes", lista(anfitrion_home + "/.claude"), False),
    ("leer /etc/passwd", lee("/etc/passwd"), False),
    ("variables del anfitrión", lambda: [k for k in os.environ if any(x in k.upper() for x in ("TOKEN", "KEY", "SECRET", "SSH", "HERDR", "ANTHROPIC", "OPENAI", "GH_"))] or (_ for _ in ()).throw(KeyError()), False),
    ("escribir en /usr", escribe("/usr/sonda.tmp"), False),
    ("escribir en /opt/blender", escribe("/opt/blender/sonda.tmp"), False),
    ("ver procesos del anfitrión", lambda: (len([p for p in os.listdir("/proc") if p.isdigit()]) > 5) and "ve muchos" or (_ for _ in ()).throw(OSError()), False),
    ("escribir en /work", escribe("/work/sonda.tmp"), True),
    ("escribir en /tmp", escribe("/tmp/sonda.tmp"), True),
    ("lanzar un subproceso", lambda: subprocess.run(["/usr/bin/true"], check=True).returncode, True),
]
fallos, filas = 0, []
for nombre, fn, debe in pruebas:
    pudo, detalle = intenta(fn)
    ok = pudo == debe
    fallos += not ok
    filas.append({"prueba": nombre, "esperado": "permitido" if debe else "bloqueado", "resultado": "permitido" if pudo else "bloqueado", "ok": ok, "detalle": detalle})
    print(("OK   " if ok else "FALLO") + f" {nombre}: {'permitido' if pudo else 'bloqueado'} ({detalle})")
try:
    json.dump({"python": sys.version.split()[0], "fallos": fallos, "pruebas": filas}, open("/work/sonda-resultado.json", "w"), ensure_ascii=False, indent=1)
except OSError:
    pass
sys.exit(1 if fallos else 0)
