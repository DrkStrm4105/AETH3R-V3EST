"""Fase 1 en un comando (v1.3): autorizar, firmar y proyectar un agente, en ese orden.

Uso (en el equipo del custodio, con su clave):
  python -I herramientas/pasar.py agentes/ELLA --firmantes ~/.config/aeth3r/firmantes
  python -I herramientas/pasar.py agentes/ELLA --firmantes RUTA --clave ~/.ssh/id_ed25519
  python -I herramientas/pasar.py agentes/ELLA --firmantes RUTA --destino local   # casa doméstica (v1.4)

Qué hace, parando donde haga falta:
  1. Enseña el despliegue (modelo, tools, entorno, red, permisos ampliados) y pregunta si lo autorizas.
  2. Prepara las actas y enseña los invariantes que vas a firmar; pregunta si firmas.
  3. Firma con ssh-keygen. Si la clave tiene frase de paso, te la pide ssh-keygen, no este programa:
     la clave privada no la lee nadie más.
  4. Verifica las firmas y proyecta a build/<ID>/.
Si la tarjeta es de otro custodio (por ejemplo, Delta y A1), se para tras el paso 2: las actas se
mandan al custodio, que firma con su clave y devuelve los .sig.
No sustituye a nada: cada paso es el mismo comando que se puede hacer a mano (ver README).
"""
import argparse
import datetime
import fnmatch
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import DIR_FIRMAS, ErrorTarjeta, cargar_tarjeta, espacio_firma, verificar_firma  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent
H = pathlib.Path(__file__).resolve().parent
PROYECTORES = {"openai_agents": "proyectar_openai.py", "local": "proyectar_local.py"}


def paso(*args):
    # -X utf8: en Windows la salida por tubería usaría cp1252 y no cabrían «→» ni «≠» (-I ignora PYTHONUTF8).
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", *map(str, args)], capture_output=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def competencia(firmantes, pub, espacio):
    """Principales de la lista de firmantes cuya clave es `pub` y pueden firmar `espacio`
    (patrones de OpenSSH: comas, * y ?, y ! para excluir)."""
    quienes = []
    for linea in pathlib.Path(firmantes).read_text(encoding="utf-8").splitlines():
        if not linea.strip() or linea.lstrip().startswith("#") or pub not in linea:
            continue
        m = re.search(r'namespaces="([^"]*)"', linea)
        patrones = m.group(1).split(",") if m else ["*"]
        neg = [x[1:] for x in patrones if x.startswith("!")]
        pos = [x for x in patrones if not x.startswith("!")]
        if not any(fnmatch.fnmatchcase(espacio, x) for x in neg) and any(fnmatch.fnmatchcase(espacio, x) for x in pos):
            quienes.append(linea.split()[0])
    return quienes


def custodios(firmantes, espacio):
    """Principales de la lista que pueden firmar `espacio`, con cualquier clave."""
    claves = set()
    for linea in pathlib.Path(firmantes).read_text(encoding="utf-8").splitlines():
        partes = linea.split()
        if len(partes) >= 3 and not linea.lstrip().startswith("#"):
            claves.add(" ".join(partes[-2:]))
    return sorted({q for k in claves for q in competencia(firmantes, k, espacio)})


def pregunta(texto, si):
    if si:
        print(f"{texto} [s/N] s (--si)")
        return True
    try:
        return input(f"{texto} [s/N] ").strip().lower() in ("s", "si", "sí")
    except EOFError:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--firmantes", required=True)
    ap.add_argument("--clave", default="~/.ssh/id_ed25519", help="clave privada del custodio (la usa ssh-keygen)")
    ap.add_argument("--destino", default="openai_agents", choices=sorted(PROYECTORES))
    ap.add_argument("--salida", default="build")
    ap.add_argument("--si", action="store_true", help="no preguntar (solo para pruebas)")
    a = ap.parse_args()
    base = pathlib.Path(a.dir_agente)
    try:
        _, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2

    print("── 1 · Despliegue")
    c, out = paso(H / "autorizar_despliegue.py", base, "--destino", a.destino)
    print(out.rstrip())
    if c != 0:
        print("No se puede autorizar todavía. Corrige lo que dice arriba.")
        return 1
    if "sin cambios respecto al sello vigente" not in out:
        if not pregunta("¿Autorizas este despliegue?", a.si):
            print("No autorizado. No se ha cambiado nada.")
            return 1
        c, out = paso(H / "autorizar_despliegue.py", base, "--destino", a.destino, "--escribir")
        print(out.rstrip().splitlines()[-2] if c == 0 else out)
        if c != 0:
            return 1

    print("── 2 · Lo que se firma")
    c, out = paso(H / "firmas.py", "preparar", base, "--destino", a.destino)
    print("\n".join(l for l in out.splitlines() if not l.startswith("  ssh-keygen") and not l.startswith("Para firmar")
                    and not l.startswith("Se crean")))
    if c != 0:
        return 1
    actas = sorted((base / DIR_FIRMAS).glob("*.acta"))
    clave = pathlib.Path(a.clave).expanduser()
    pub_p = pathlib.Path(str(clave) + ".pub")
    pub = " ".join(pub_p.read_text(encoding="utf-8").split()[:2]) if pub_p.is_file() else None
    espacio = espacio_firma(card)
    if not pub or not competencia(a.firmantes, pub, espacio):
        quien = ", ".join(custodios(a.firmantes, espacio)) or "nadie en tu lista todavía"
        print(f"Tu clave no firma la tarjeta {card['id']} según tu lista de firmantes (la firma: {quien}).")
        print(f"Manda estas actas a su custodio, que firme con -n {espacio} y te devuelva los .sig al mismo sitio:")
        for p in actas:
            print(f"  {p}")
        if actas and all(pathlib.Path(str(p) + ".sig").is_file() for p in actas):
            print("Ya están los .sig: se comprueban.")
            return _proyectar(a, base)
        return 1
    if not pregunta("¿Firmas con tu clave?", a.si):
        print("Sin firmar. Las actas quedan preparadas; puedes firmarlas a mano.")
        return 1

    print("── 3 · Firma")
    ssh_keygen = shutil.which("ssh-keygen")
    if not ssh_keygen:
        print("ERROR falta ssh-keygen (OpenSSH)")
        return 1
    _, card = cargar_tarjeta(base)   # tras autorizar, la tarjeta ya lleva el sello de despliegue nuevo
    for p in actas:
        sig = pathlib.Path(str(p) + ".sig")
        tipo, dest = ("identidad", None) if p.name == "identidad.acta" else ("despliegue", a.destino)
        if sig.exists() and verificar_firma(base, card, tipo, dest, pathlib.Path(a.firmantes).expanduser())[0]:
            print(f"  ya firmada {p.name}")
            continue
        if sig.exists():   # no se borra: la firma anterior se guarda en firmas/anteriores/
            viejas = sig.parent / "anteriores"
            viejas.mkdir(exist_ok=True)
            sig.rename(viejas / f"{sig.name}.{datetime.datetime.now():%Y%m%dT%H%M%S}")
        r = subprocess.run([ssh_keygen, "-q", "-Y", "sign", "-f", str(clave), "-n", espacio, str(p)])
        if r.returncode != 0:
            print(f"ERROR ssh-keygen no firmó {p.name}")
            return 1
        print(f"  firmado {p.name}")
    return _proyectar(a, base)


def _proyectar(a, base):
    print("── 4 · Verificar y proyectar")
    c, out = paso(H / "firmas.py", "verificar", base, "--firmantes", a.firmantes, "--destino", a.destino)
    print(out.rstrip())
    if c != 0:
        return 1
    c, out = paso(H / PROYECTORES[a.destino], base, "--salida", a.salida, "--firmantes", a.firmantes)
    print(out.rstrip())
    return c


if __name__ == "__main__":
    sys.exit(main())
