#!/usr/bin/env python3
"""Jaula para herramientas de producción artística (Blender, Node): sin red y sin el resto del sistema.

Uso: jaula.py [--tiempo SEG] <carpeta-de-trabajo> -- <comando> [args...]

La carpeta de trabajo debe estar dentro de ~/.cache/expert-studio/jaulas/ (única raíz autorizada).
Se abre componente a componente desde / sin seguir enlaces, se valida cada descriptor abierto y se
monta ese mismo descriptor (bwrap --bind-fd): lo que se valida es lo que se monta.
"""
import os
import resource
import stat
import subprocess
import sys
import threading

HOME = os.path.normpath(os.path.expanduser("~"))
RAIZ = os.path.join(HOME, ".cache", "expert-studio", "jaulas")
ENV = {"HOME": "/home/jaula", "PATH": "/opt/blender:/usr/bin:/bin", "LANG": "C.UTF-8", "TMPDIR": "/tmp"}


def fuera(msg: str) -> "NoReturn":
    print(f"jaula: {msg}", file=sys.stderr)
    sys.exit(2)


def abrir_validado(ruta: str, privado_desde: str | None = None) -> int:
    """Abre `ruta` componente a componente desde `/`, sin seguir enlaces, y valida cada descriptor abierto.

    Cada componente debe ser un directorio de root o del usuario. Hasta cruzar un directorio del usuario
    en modo 700 («sellado») ninguno puede ser escribible por grupo ni otros; la ruta debe quedar sellada.
    A partir de `privado_desde` (inclusive) todo debe ser del usuario. Devuelve el descriptor del último:
    lo validado es exactamente lo que después se monta.
    """
    ruta = os.path.normpath(ruta)
    if not os.path.isabs(ruta):
        fuera(f"ruta no absoluta: {ruta}")
    yo, banderas = os.getuid(), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    sellado = False  # ya se cruzó un directorio del usuario sin ningún permiso para grupo ni otros

    def comprobar(descriptor: int, donde: str) -> None:
        nonlocal sellado
        st = os.fstat(descriptor)
        if st.st_uid not in (0, yo):
            fuera(f"{donde} es de otro usuario")
        if st.st_uid == yo and not stat.S_IMODE(st.st_mode) & 0o077:
            sellado = True
        # Bajo un directorio sellado nadie más puede entrar: sus permisos de grupo ya no importan.
        if not sellado and st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
            fuera(f"{donde} es escribible por otros y ningún directorio superior lo cierra")
        if privado_desde and (donde == privado_desde or donde.startswith(privado_desde + os.sep)) and st.st_uid != yo:
            fuera(f"{donde} no es del usuario")

    fd, actual = os.open("/", banderas), "/"
    comprobar(fd, actual)
    for parte in [x for x in ruta.split(os.sep) if x]:
        try:
            nuevo = os.open(parte, banderas, dir_fd=fd)
        except OSError as e:
            fuera(f"no se puede abrir {os.path.join(actual, parte)} sin seguir enlaces: {e.strerror}")
        os.close(fd)
        fd, actual = nuevo, os.path.join(actual, parte)
        comprobar(fd, actual)
    if not sellado:
        fuera(f"ningún directorio de la ruta es privado del usuario (modo 700): {actual}")
    return fd


def main() -> None:
    a = sys.argv[1:]
    tiempo = 1800
    if a[:1] == ["--tiempo"]:
        tiempo, a = int(a[1]), a[2:]
    if len(a) < 3 or a[1] != "--":
        fuera("uso: jaula.py [--tiempo SEG] <carpeta-de-trabajo> -- <comando> [args...]")
    os.makedirs(RAIZ, mode=0o700, exist_ok=True)
    trabajo = os.path.normpath(os.path.abspath(a[0]))
    if not trabajo.startswith(RAIZ + os.sep):
        fuera(f"la carpeta de trabajo debe estar dentro de {RAIZ}/ : {trabajo}")
    fd = abrir_validado(trabajo, privado_desde=RAIZ)
    fds = [fd]
    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin", "--symlink", "usr/sbin", "/sbin",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--ro-bind", "/etc/ld.so.cache", "/etc/ld.so.cache", "--ro-bind", "/etc/fonts", "/etc/fonts",
            "--ro-bind", "/etc/alternatives", "/etc/alternatives",
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", "/home", "--dir", "/home/jaula",
            "--bind-fd", str(fd), "/work", "--chdir", "/work", "--hostname", "jaula"]
    for k, v in ENV.items():
        args += ["--setenv", k, v]
    # Blender: solo una instalación directamente bajo ~/.local/opt, del usuario. El nombre `blender`
    # puede ser un enlace a una carpeta versionada hermana: se lee el enlace y se valida el destino.
    opt = os.path.join(HOME, ".local", "opt")
    nombre = "blender"
    try:
        destino = os.readlink(os.path.join(opt, nombre))
        nombre = destino if os.sep not in destino else os.path.basename(destino) if os.path.dirname(destino) == opt else ""
    except OSError:
        pass
    if nombre.startswith("blender") and os.path.isdir(os.path.join(opt, nombre)):
        bfd = abrir_validado(os.path.join(opt, nombre), privado_desde=opt)
        try:
            ejecutable = os.stat("blender", dir_fd=bfd, follow_symlinks=False)
        except OSError:
            fuera("la instalación de Blender no contiene el ejecutable")
        if not stat.S_ISREG(ejecutable.st_mode) or ejecutable.st_uid != os.getuid():
            fuera("el ejecutable de Blender no pasa la validación")
        args += ["--ro-bind-fd", str(bfd), "/opt/blender"]
        fds.append(bfd)
    for f in fds:
        os.set_inheritable(f, True)

    def limites() -> None:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (4 << 30, 4 << 30))  # ningún archivo > 4 GB

    # Canales estándar: la jaula nunca recibe los del invocador (podrían ser un socket o un terminal).
    # Entrada desde /dev/null; salida y error por tuberías propias que este proceso retransmite.
    p = subprocess.Popen(args + ["--"] + a[2:], pass_fds=fds, preexec_fn=limites, close_fds=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for f in fds:
        os.close(f)

    def retransmitir(origen, destino: int) -> None:
        while True:
            bloque = origen.read1(65536)
            if not bloque:
                return
            try:
                os.write(destino, bloque)
            except OSError:
                return

    hilos = [threading.Thread(target=retransmitir, args=(p.stdout, 1), daemon=True),
             threading.Thread(target=retransmitir, args=(p.stderr, 2), daemon=True)]
    for h in hilos:
        h.start()
    try:
        codigo = p.wait(timeout=tiempo)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
        fuera(f"tiempo agotado ({tiempo} s)")
    for h in hilos:
        h.join(timeout=5)
    sys.exit(codigo)

if __name__ == "__main__":
    main()
