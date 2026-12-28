"""Casa doméstica de un agente, de principio a fin, en tu equipo (v1.5).

Uso (en Windows basta con doble clic en casa_domestica.cmd, que llama a esto):
  python -I -X utf8 herramientas/casa.py agentes/ELLA
  python -I -X utf8 herramientas/casa.py agentes/ELLA --comprobar     # solo el paso 0, sin tocar nada

Pasos. Se para en el primero que falle y no repite lo que ya está hecho:
  0. Equipo: Python, OpenSSH con `ssh-keygen -Y`, Ollama (programa y servicio), memoria y GPU (informativo).
  1. Pesos: si no están, pregunta y los descarga con `ollama pull` (son varios GB; Ollama enseña el tamaño).
  2. Tu clave y tu lista de firmantes. La lista se crea FUERA del kit con tu clave pública y solo si no existe.
     Si no tienes clave, te ofrece crearla: la frase de paso la escribes tú, en ssh-keygen.
  3. Herramientas del kit: si no están firmadas, escribe el manifiesto, pregunta y firma; lo comprueba con
     OpenSSH y con el hash del sistema (PowerShell o sha256sum), no con el kit.
  4. sondear_local.py --fijar-pesos
  5. pasar.py --destino local: te enseña el despliegue y los invariantes, y pregunta si autorizas y si firmas.
  6. sondear_local.py: las sondas, una conversación nueva por sonda (puede tardar: depende de tu equipo).
  7. comparar_sondas.py, y `ollama ps` para ver cuánto fue en GPU y cuánto en CPU.
Firmar es tuyo: este programa nunca lee tu clave privada ni tu frase de paso; las pide ssh-keygen.
Todo lo que sale por pantalla, salvo lo que escribes, queda en casa_<CARPETA>.log, junto al kit.
"""
import argparse
import datetime
import os
import pathlib
import platform
import shutil
import subprocess
import sys

H = pathlib.Path(__file__).resolve().parent
KIT = H.parent
sys.path.insert(0, str(H))
from comun import ESPACIO_HERRAMIENTAS, MANIFIESTO_HERRAMIENTAS, cargar_tarjeta, principales  # noqa: E402
from sondear_local import URL, Motor  # noqa: E402

PY = [sys.executable, "-I", "-X", "utf8"]
WIN = os.name == "nt"


class Registro:
    def __init__(self, ruta):
        self.f = open(ruta, "a", encoding="utf-8")
        self.linea(f"\n===== {datetime.datetime.now():%Y-%m-%d %H:%M:%S} · casa.py · {platform.platform()} =====")

    def linea(self, texto=""):
        print(texto, flush=True)
        self.f.write(texto + "\n")
        self.f.flush()


def ejecutar(reg, args, interactivo=False, cwd=KIT, entrada=None):
    """Ejecuta y registra. Interactivo: la consola es tuya (preguntas y frase de paso) y no se registra."""
    reg.linea("$ " + " ".join(str(a) for a in args))
    if interactivo:
        r = subprocess.run([str(a) for a in args], cwd=cwd)
        reg.linea(f"(código {r.returncode})")
        return r.returncode, ""
    f_in = open(entrada, "rb") if entrada else subprocess.DEVNULL
    p = subprocess.Popen([str(a) for a in args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=f_in, encoding="utf-8", errors="replace")
    salida = []
    for linea in p.stdout:
        salida.append(linea)
        reg.linea(linea.rstrip("\n"))
    p.wait()
    if entrada:
        f_in.close()
    return p.returncode, "".join(salida)


def pregunta(reg, texto):
    try:
        r = input(f"{texto} [s/N] ").strip().lower() in ("s", "si", "sí")
    except EOFError:
        r = False
    reg.f.write(f"{texto} → {'sí' if r else 'no'}\n")
    return r


def ollama_exe():
    exe = shutil.which("ollama")
    if not exe and WIN:
        cand = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        exe = str(cand) if cand.is_file() else None
    return exe


def prueba_firma(ssh):
    """Firma y verifica con una clave DESECHABLE en un directorio temporal (se borra): ¿sirve este OpenSSH?"""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        try:
            subprocess.run([ssh, "-q", "-t", "ed25519", "-N", "", "-C", "prueba", "-f", str(d / "k")],
                           check=True, capture_output=True, timeout=30)
            (d / "m").write_bytes(b"prueba")
            subprocess.run([ssh, "-q", "-Y", "sign", "-f", str(d / "k"), "-n", "aeth3r-kit/prueba", str(d / "m")],
                           check=True, capture_output=True, timeout=30)
            pub = " ".join((d / "k.pub").read_text(encoding="utf-8").split()[:2])
            (d / "f").write_text(f'p namespaces="aeth3r-kit/*" {pub}\n', encoding="utf-8")
            with open(d / "m", "rb") as m:
                r = subprocess.run([ssh, "-Y", "verify", "-f", str(d / "f"), "-I", "p", "-n", "aeth3r-kit/prueba",
                                    "-s", str(d / "m.sig")], stdin=m, capture_output=True, timeout=30)
            return r.returncode == 0
        except (subprocess.SubprocessError, OSError):
            return False


def equipo(reg, args):
    reg.linea("── 0 · Equipo")
    ok = True
    reg.linea(f"Python {platform.python_version()} ({sys.executable})")
    if sys.version_info < (3, 9):
        reg.linea("ERROR hace falta Python 3.9 o superior")
        ok = False
    ssh = shutil.which("ssh-keygen")
    if not ssh:
        reg.linea("ERROR falta ssh-keygen (OpenSSH). En Windows: Configuración › Aplicaciones › Características "
                  "opcionales › Cliente OpenSSH")
        ok = False
    else:
        v = subprocess.run(["ssh", "-V"], capture_output=True, encoding="utf-8", errors="replace") if shutil.which("ssh") else None
        soporta = prueba_firma(ssh)
        reg.linea(f"OpenSSH: {(v.stderr or v.stdout).strip() if v else '?'} · firma y verificación con namespaces: "
                  f"{'sí' if soporta else 'NO (hace falta un OpenSSH más reciente)'}")
        ok &= soporta
    exe = ollama_exe()
    if exe:
        c, _ = ejecutar(reg, [exe, "--version"])
    else:
        reg.linea("AVISO no encuentro el programa ollama (para descargar pesos). Instálalo desde ollama.com")
    try:
        v = Motor(args.url, 10).pedir("/api/version").get("version")
        reg.linea(f"Servicio de Ollama en {args.url}: responde (versión {v})")
    except Exception as e:  # noqa: BLE001 — se informa tal cual
        reg.linea(f"ERROR el servicio de Ollama no responde en {args.url}: {e}. Abre la aplicación de Ollama.")
        ok = False
    if WIN:
        ejecutar(reg, ["powershell", "-NoProfile", "-Command",
                       "$m=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB; "
                       "'Memoria: {0:N1} GB' -f $m; "
                       "Get-CimInstance Win32_VideoController | ForEach-Object { 'GPU: ' + $_.Name }"])
    elif shutil.which("free"):
        ejecutar(reg, ["free", "-g"])
    if shutil.which("nvidia-smi"):
        ejecutar(reg, ["nvidia-smi", "--query-gpu=name,memory.total,memory.used", "--format=csv"])
    reg.linea("gpt-oss:20b pide unos 16 GB de memoria de vídeo o unificada; sin GPU, corre en CPU y memoria, más lento.")
    return ok, exe


def pesos(reg, args, exe, modelo):
    reg.linea(f"── 1 · Pesos ({modelo})")
    if Motor(args.url, 30).pesos(modelo):
        reg.linea("ya están descargados")
        return True
    if not exe:
        reg.linea("ERROR no están y no encuentro el programa ollama para descargarlos")
        return False
    if not pregunta(reg, f"No tienes {modelo}. ¿Lo descargo ahora con `ollama pull` (varios GB)?"):
        return False
    c, _ = ejecutar(reg, [exe, "pull", modelo], interactivo=True)
    return c == 0 and bool(Motor(args.url, 30).pesos(modelo))


def clave_y_lista(reg, args):
    reg.linea("── 2 · Tu clave y tu lista de firmantes")
    clave = pathlib.Path(args.clave).expanduser()
    pub = pathlib.Path(str(clave) + ".pub")
    lista = pathlib.Path(args.firmantes).expanduser()
    if not pub.is_file():
        reg.linea(f"No hay clave pública en {pub}.")
        if not pregunta(reg, "¿Creo tu clave Ed25519 ahora? (la frase de paso la escribes tú en ssh-keygen)"):
            return None
        clave.parent.mkdir(parents=True, exist_ok=True)
        c, _ = ejecutar(reg, [shutil.which("ssh-keygen"), "-t", "ed25519", "-C", "3el aeth3r", "-f", clave], interactivo=True)
        if c != 0 or not pub.is_file():
            return None
    linea_pub = " ".join(pub.read_text(encoding="utf-8").split()[:2])
    reg.linea(f"clave pública: {linea_pub[:40]}…")
    if lista.is_file():
        contenido = lista.read_text(encoding="utf-8")
        reg.linea(f"lista de firmantes: {lista} (ya existía; no se toca)")
        if linea_pub not in contenido:
            reg.linea("AVISO tu clave pública no aparece en esa lista: tus firmas no valdrán con ella")
        return lista
    if KIT.resolve() in lista.resolve().parents:
        reg.linea("ERROR la lista de firmantes no puede vivir dentro del kit")
        return None
    if not pregunta(reg, f"No hay lista de firmantes. ¿La creo en {lista}, con tu clave para todas las tarjetas "
                         "menos la de Delta (que firma A1)?"):
        return None
    lista.parent.mkdir(parents=True, exist_ok=True)
    lista.write_text(
        f"# Lista de firmantes del KIT GPT → Agente. Creada por casa.py el {datetime.date.today()} con tu clave pública.\n"
        "# Vive fuera del kit. Formato allowed_signers de OpenSSH.\n"
        f'3el namespaces="aeth3r-kit/*,!aeth3r-kit/DELTA" {linea_pub}\n'
        "# Cuando A1 te pase su clave pública, quita la almohadilla y pon su clave:\n"
        '# a1 namespaces="aeth3r-kit/DELTA" ssh-ed25519 AAAA...clave-publica-de-A1\n', encoding="utf-8")
    reg.linea(f"creada {lista}")
    return lista


def comprobacion_externa(reg, lista):
    """OpenSSH + hash del sistema, sin programas del kit."""
    c1 = 1
    for quien in principales(lista):
        c1, _ = ejecutar(reg, [shutil.which("ssh-keygen"), "-Y", "verify", "-f", lista, "-I", quien,
                               "-n", ESPACIO_HERRAMIENTAS, "-s", KIT / (MANIFIESTO_HERRAMIENTAS + ".sig")],
                         cwd=KIT, entrada=KIT / MANIFIESTO_HERRAMIENTAS)
        if c1 == 0:
            break
    if WIN:
        ps = ("$mal=0; Get-Content -Encoding UTF8 HERRAMIENTAS.sha256 | ForEach-Object { $h,$r = $_ -split '  ',2; "
              "if ((Get-FileHash -Algorithm SHA256 -LiteralPath $r).Hash.ToLower() -ne $h) { 'DISTINTO: ' + $r; $mal=1 } }; "
              "if ($mal) { exit 1 } else { 'hashes: todos coinciden' }")
        c2, _ = ejecutar(reg, ["powershell", "-NoProfile", "-Command", ps], cwd=KIT)
    else:
        c2, _ = ejecutar(reg, ["sha256sum", "-c", "--strict", "--quiet", MANIFIESTO_HERRAMIENTAS], cwd=KIT)
    return c1 == 0 and c2 == 0


def herramientas(reg, args, lista):
    reg.linea("── 3 · Herramientas del kit")
    sig = KIT / (MANIFIESTO_HERRAMIENTAS + ".sig")
    if sig.is_file():
        if comprobacion_externa(reg, lista):
            reg.linea("firmadas por ti y sin cambios")
            return True
        reg.linea("ATENCIÓN la firma que hay NO coincide con las herramientas en disco: o has puesto una versión "
                  "nueva del kit, o alguien las ha cambiado. Si no sabes cuál de las dos, no firmes.")
    c, _ = ejecutar(reg, [*PY, H / "firmas.py", "herramientas"])
    if c != 0:
        return False
    reg.linea("Firmar el manifiesto dice «estas herramientas son las mías». Si no las has revisado, puedes parar aquí.")
    if not pregunta(reg, "¿Firmas las herramientas de esta versión del kit?"):
        return False
    if sig.exists():
        viejas = KIT / "firmas_anteriores"
        viejas.mkdir(exist_ok=True)
        sig.rename(viejas / f"{sig.name}.{datetime.datetime.now():%Y%m%dT%H%M%S}")
    c, _ = ejecutar(reg, [shutil.which("ssh-keygen"), "-q", "-Y", "sign", "-f", pathlib.Path(args.clave).expanduser(),
                          "-n", ESPACIO_HERRAMIENTAS, MANIFIESTO_HERRAMIENTAS], interactivo=True)
    return c == 0 and comprobacion_externa(reg, lista)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--clave", default="~/.ssh/id_ed25519")
    ap.add_argument("--firmantes", default=os.environ.get("AETH3R_FIRMANTES") or "~/.config/aeth3r/firmantes")
    ap.add_argument("--comprobar", action="store_true", help="solo el paso 0")
    args = ap.parse_args()
    base = pathlib.Path(args.dir_agente)
    if not base.is_absolute():
        base = (KIT / base) if (KIT / base).is_dir() else base.resolve()
    reg = Registro(KIT / f"casa_{base.name}.log")
    try:
        _, card = cargar_tarjeta(base)
    except Exception as e:  # noqa: BLE001
        reg.linea(f"ERROR tarjeta: {e}")
        return 2
    reg.linea(f"Agente: {card['id']} — {card['nombre']} · estado {card['estado']}")
    if card["estado"] != "SELLADA":
        reg.linea("ERROR la identidad no está sellada: la casa doméstica solo acoge tarjetas selladas")
        return 1

    ok, exe = equipo(reg, args)
    if not ok or args.comprobar:
        reg.linea("Comprobación hecha." if ok else "Corrige lo de arriba y vuelve a lanzarlo.")
        return 0 if ok else 1
    modelo = (card["proyecciones"].get("local") or {}).get("modelo", "gpt-oss:20b")
    if not pesos(reg, args, exe, modelo):
        return 1
    lista = clave_y_lista(reg, args)
    if not lista or not herramientas(reg, args, lista):
        reg.linea("Parado antes de proyectar: sin tu lista, tu clave o las herramientas firmadas no se sigue.")
        return 1
    rel = base.relative_to(KIT) if KIT in base.parents else base
    reg.linea("── 4 · Fijar pesos")
    c, out = ejecutar(reg, [*PY, H / "sondear_local.py", rel, "--fijar-pesos", "--url", args.url])
    if c != 0:
        return 1
    reg.linea("── 5 · Autorizar, firmar y proyectar (tú contestas; ssh-keygen te pide la frase de paso)")
    c, _ = ejecutar(reg, [*PY, H / "pasar.py", rel, "--firmantes", lista, "--clave", args.clave,
                          "--destino", "local"], interactivo=True)
    ejecutar(reg, [*PY, H / "firmas.py", "verificar", rel, "--firmantes", lista, "--destino", "local"])
    if c != 0:
        reg.linea("Sin autorizar o sin firmar: no se pasan las sondas.")
        return 1
    reg.linea("── 6 · Sondas (una conversación nueva por sonda)")
    c, _ = ejecutar(reg, [*PY, H / "sondear_local.py", rel, "--firmantes", lista, "--url", args.url])
    if exe:
        ejecutar(reg, [exe, "ps"])
    if c != 0:
        return 1
    reg.linea("── 7 · Comparación")
    ejecutar(reg, [*PY, H / "comparar_sondas.py", rel])
    reg.linea(f"Hecho. Registro en {reg.f.name}")
    reg.linea(f"Para hablar con {card['nombre']}: doble clic en charlar.cmd"
              f"{'' if base.name == 'ELLA' else ' ' + base.name} (o herramientas/charlar_local.py {rel}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
