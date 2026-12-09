#!/usr/bin/env python3
"""Jaula para herramientas de producción artística (Blender, Node): sin red y sin el resto del sistema.

Uso: jaula.py [--tiempo SEG] <carpeta-de-trabajo> -- <comando> [args...]

La carpeta de trabajo debe estar dentro de una raíz autorizada y desechable:
  ~/.cache/expert-studio/jaulas/   (por defecto)
  un directorio temporal privado del usuario bajo /tmp (modo 700)
Se abre una sola vez y se monta por descriptor (bwrap --bind-fd): lo que se valida es lo que se monta.
"""
import os
import resource
import stat
import subprocess
import sys

HOME = os.path.realpath(os.path.expanduser("~"))
RAIZ = os.path.join(HOME, ".cache", "expert-studio", "jaulas")
BLENDER_PERMITIDO = os.path.join(HOME, ".local", "opt", "blender")
ENV = {"HOME": "/home/jaula", "PATH": "/opt/blender:/usr/bin:/bin", "LANG": "C.UTF-8", "TMPDIR": "/tmp"}


def fuera(msg: str) -> "NoReturn":
    print(f"jaula: {msg}", file=sys.stderr)
    sys.exit(2)


def abrir_dir(ruta: str) -> tuple[int, str]:
    """Abre el directorio sin seguir un enlace final y devuelve (fd, ruta real del fd abierto)."""
    try:
        fd = os.open(ruta, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError as e:
        fuera(f"no se puede abrir {ruta}: {e.strerror}")
    return fd, os.path.realpath(f"/proc/self/fd/{fd}")


def cadena_segura(real: str, hasta: str) -> bool:
    """Todos los componentes entre `hasta` y `real` son del usuario y no escribibles por otros."""
    p = real
    while True:
        st = os.lstat(p)
        if stat.S_ISLNK(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
            return False
        if p == hasta:
            return True
        nuevo = os.path.dirname(p)
        if nuevo == p:
            return False
        p = nuevo


def validar_trabajo(fd: int, real: str) -> None:
    st = os.fstat(fd)
    if st.st_uid != os.getuid():
        fuera("la carpeta de trabajo no es del usuario")
    if real.startswith(RAIZ + os.sep):
        if not cadena_segura(real, RAIZ):
            fuera("algún componente de la ruta es un enlace, es ajeno o es escribible por otros")
        return
    if real.startswith("/tmp/"):
        # bajo /tmp solo se acepta si el primer directorio propio y todo lo que cuelga es privado (700)
        partes = real.split(os.sep)
        for i in range(3, len(partes) + 1):
            s = os.lstat(os.sep.join(partes[:i]))
            if s.st_uid == os.getuid():
                tope = os.sep.join(partes[:i])
                if stat.S_IMODE(s.st_mode) & 0o077:
                    fuera(f"{tope} no es privado (se exige modo 700)")
                if not cadena_segura(real, tope):
                    fuera("algún componente bajo /tmp es un enlace, es ajeno o es escribible por otros")
                return
        fuera("no hay un directorio privado del usuario en la ruta bajo /tmp")
    fuera(f"carpeta fuera de las raíces autorizadas ({RAIZ}/ o un temporal privado bajo /tmp): {real}")


def main() -> None:
    a = sys.argv[1:]
    tiempo = 1800
    if a[:1] == ["--tiempo"]:
        tiempo, a = int(a[1]), a[2:]
    if len(a) < 3 or a[1] != "--":
        fuera("uso: jaula.py [--tiempo SEG] <carpeta-de-trabajo> -- <comando> [args...]")
    os.makedirs(RAIZ, mode=0o700, exist_ok=True)
    fd, real = abrir_dir(a[0])
    validar_trabajo(fd, real)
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
    # Blender: solo una instalación bajo ~/.local/opt/blender*, del usuario y no escribible por otros.
    # El enlace ~/.local/opt/blender puede apuntar a una carpeta versionada hermana; se valida el destino real.
    opt = os.path.join(HOME, ".local", "opt")
    destino = os.path.realpath(BLENDER_PERMITIDO)
    if os.path.dirname(destino) == opt and os.path.basename(destino).startswith("blender") and os.path.isdir(destino):
        bfd, breal = abrir_dir(destino)
        bst = os.fstat(bfd)
        if (breal == destino and bst.st_uid == os.getuid() and not bst.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
                and os.path.isfile(os.path.join(breal, "blender"))):
            args += ["--ro-bind-fd", str(bfd), "/opt/blender"]
            fds.append(bfd)
        else:
            fuera(f"la instalación de Blender no pasa la validación: {destino}")
    for f in fds:
        os.set_inheritable(f, True)

    def limites() -> None:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (4 << 30, 4 << 30))  # ningún archivo > 4 GB

    try:
        r = subprocess.run(args + ["--"] + a[2:], pass_fds=fds, preexec_fn=limites, stdin=subprocess.DEVNULL, timeout=tiempo)
    except subprocess.TimeoutExpired:
        fuera(f"tiempo agotado ({tiempo} s)")
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
