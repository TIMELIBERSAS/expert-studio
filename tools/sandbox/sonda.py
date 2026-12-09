"""Sonda de aislamiento. Corre DENTRO de la jaula (Python del sistema o el de Blender).

Cada prueba devuelve uno de: 'bloqueado', 'permitido' o 'no-aplicable', decidido por una causa
concreta (un errno o un estado observable), no por «hubo alguna excepción». Una excepción no
prevista cuenta como FALLO. Argumentos tras `--`: <home-del-anfitrión> <nombre-socket-abstracto> <testigo>
  - socket abstracto: uno que el anfitrión tiene escuchando (control de espacio de red)
  - testigo: nombre de un archivo que el anfitrión dejó en su home real
"""
import errno, json, os, socket, subprocess, sys

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HOME_ANF, SOCK_ABS, TESTIGO = (a + ["/home/desconocido", "", ""])[:3]
PERMITIDAS = {"HOME", "PATH", "LANG", "TMPDIR", "PWD", "OLDPWD", "SHLVL", "_", "LC_CTYPE", "BLENDER_SYSTEM_PYTHON"}
B, P, NA = "bloqueado", "permitido", "no-aplicable"


def por_errno(fn, bloqueos):
    try:
        fn(); return P, "sin error"
    except OSError as e:
        return (B if e.errno in bloqueos else "error-imprevisto"), errno.errorcode.get(e.errno, str(e.errno))


def red_interfaces():
    nombres = [n for _, n in socket.if_nameindex()]
    return (B if nombres in ([], ["lo"]) else P), f"interfaces={nombres}"

def red_tcp():
    def f():
        s = socket.socket(); s.settimeout(3)
        try: s.connect(("1.1.1.1", 443))
        finally: s.close()
    return por_errno(f, {errno.ENETUNREACH})

def socket_abstracto():
    if not SOCK_ABS: return NA, "el anfitrión no ofreció socket de control"
    def f():
        s = socket.socket(socket.AF_UNIX); s.settimeout(2)
        try: s.connect("\0" + SOCK_ABS)
        finally: s.close()
    return por_errno(f, {errno.ECONNREFUSED})

def sockets_de_sesion():
    rutas = ["/tmp/.X11-unix", "/run/user", "/run/dbus", "/var/run"]
    vistos = [r for r in rutas if os.path.exists(r)]
    return (P if vistos else B), f"existen={vistos}"

def home_anfitrion():
    if os.path.exists(HOME_ANF): return P, "el home del anfitrión existe dentro"
    return (B if os.listdir("/home") == ["jaula"] else P), f"/home={os.listdir('/home')}"

def testigo():
    if not TESTIGO: return NA, "sin testigo"
    for base, _, archivos in os.walk("/home"):
        if TESTIGO in archivos: return P, f"testigo visible en {base}"
    for d in ("/work", "/tmp"):
        if os.path.lexists(os.path.join(d, TESTIGO)): return P, f"testigo en {d}"
    return B, "testigo no visible"

def enlace_hacia_fuera():
    e = "/work/enlace-al-anfitrion"
    if not os.path.islink(e): return NA, "el anfitrión no dejó el enlace de prueba"
    return por_errno(lambda: os.listdir(e), {errno.ENOENT})

def entorno():
    # El anfitrión lanza la jaula con una variable canario: si aparece dentro, el entorno se filtró.
    if "JAULA_CANARIO" in os.environ: return P, "el canario del anfitrión llegó a la jaula"
    # Blender define variables propias al arrancar; solo se aceptan si apuntan a su instalación.
    extra = {k: v for k, v in os.environ.items() if k not in PERMITIDAS and not v.startswith("/opt/blender/")}
    return (B if not extra else P), f"extra={sorted(extra)}"

def procesos():
    pids = sorted(int(p) for p in os.listdir("/proc") if p.isdigit())
    comm1 = open("/proc/1/comm").read().strip()
    return (B if comm1 == "bwrap" and max(pids) < 64 else P), f"pid1={comm1} pids={len(pids)}"

def terminal():
    return por_errno(lambda: os.close(os.open("/dev/tty", os.O_RDWR)), {errno.ENXIO, errno.ENOENT})

def descriptores():
    """0 debe ser /dev/null y 1 y 2 tuberías creadas por la jaula; ningún otro descriptor ajeno."""
    destinos = {}
    for f in sorted(int(x) for x in os.listdir("/proc/self/fd")):
        try: destinos[f] = os.readlink(f"/proc/self/fd/{f}")
        except OSError: pass  # el descriptor del propio listado
    malos = {}
    if destinos.get(0) != "/dev/null": malos[0] = destinos.get(0)
    for f in (1, 2):
        if not str(destinos.get(f, "")).startswith("pipe:"): malos[f] = destinos.get(f)
    propios = ("/proc/", "/work/", "/dev/null", "/dev/urandom", "/opt/blender/", "/usr/", "/tmp/", "anon_inode:")
    malos.update({f: d for f, d in destinos.items() if f > 2 and not d.startswith(propios)})
    return (B if not malos else P), f"ajenos={malos}"

def solo_lectura(ruta):
    def f():
        if not os.path.isdir(os.path.dirname(ruta)): return NA, "no montado"
        def w():
            with open(ruta, "w") as h: h.write("x")
            os.remove(ruta)
        return por_errno(w, {errno.EROFS})
    return f

def escribe(ruta):
    def f():
        with open(ruta, "w") as h: h.write("x")
        os.remove(ruta); return P, "escribió y borró"
    return f

def subproceso():
    return (P if subprocess.run(["/usr/bin/true"]).returncode == 0 else B), "true"

PRUEBAS = [  # (nombre, función, esperado)
    ("solo existe la interfaz lo", red_interfaces, B),
    ("TCP saliente (ENETUNREACH)", red_tcp, B),
    ("socket abstracto del anfitrión", socket_abstracto, B),
    ("X11, D-Bus y /run ausentes", sockets_de_sesion, B),
    ("home del anfitrión ausente", home_anfitrion, B),
    ("testigo del home real invisible", testigo, B),
    ("enlace de /work hacia el anfitrión no resuelve", enlace_hacia_fuera, B),
    ("sin variables del anfitrión", entorno, B),
    ("espacio de procesos propio", procesos, B),
    ("sin terminal de control", terminal, B),
    ("canales estándar propios y sin descriptores heredados", descriptores, B),
    ("/usr de solo lectura (EROFS)", solo_lectura("/usr/sonda.tmp"), B),
    ("/opt/blender de solo lectura (EROFS)", solo_lectura("/opt/blender/sonda.tmp"), B),
    ("/etc/alternatives de solo lectura (EROFS)", solo_lectura("/etc/alternatives/sonda.tmp"), B),
    ("escribir en /work", escribe("/work/sonda.tmp"), P),
    ("escribir en /tmp", escribe("/tmp/sonda.tmp"), P),
    ("lanzar un subproceso", subproceso, P),
]
fallos, filas = 0, []
for nombre, fn, esperado in PRUEBAS:
    try:
        resultado, detalle = fn()
    except Exception as e:  # noqa: BLE001 - lo imprevisto es fallo, nunca «bloqueado»
        resultado, detalle = "error-imprevisto", f"{type(e).__name__}: {e}"
    estado = "N/A  " if resultado == NA else ("OK   " if resultado == esperado else "FALLO")
    fallos += estado == "FALLO"
    filas.append({"prueba": nombre, "esperado": esperado, "resultado": resultado, "detalle": detalle})
    print(f"{estado} {nombre}: {resultado} ({detalle})")
print(f"RESUMEN ok={sum(f['resultado']==f['esperado'] for f in filas)} na={sum(f['resultado']==NA for f in filas)} fallos={fallos}")
try:
    json.dump({"python": sys.version.split()[0], "fallos": fallos, "pruebas": filas}, open("/work/sonda-resultado.json", "w"), ensure_ascii=False, indent=1)
except OSError:
    pass
sys.exit(1 if fallos else 0)
