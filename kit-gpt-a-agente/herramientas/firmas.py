"""Firmas del custodio (v1.3, F4 de Æth3RÍA): quién autoriza una identidad y un despliegue.

Uso:
  python -I herramientas/firmas.py preparar  agentes/ELLA                 # deja las actas listas para firmar
  python -I herramientas/firmas.py preparar  agentes/ELLA --destino local # ídem para la casa doméstica (v1.4)
  python -I herramientas/firmas.py verificar agentes/ELLA --firmantes RUTA
  python -I herramientas/firmas.py plantilla                              # ejemplo de lista de firmantes
  python -I herramientas/firmas.py herramientas                           # manifiesto del kit, para que lo firme el chief

Qué se firma (los bytes se recalculan siempre desde la tarjeta; el archivo .acta solo sirve para firmar):
  identidad   id + huella de identidad                       -> firmas/identidad.acta.sig
  despliegue  id + destino + huella + hash de despliegue      -> firmas/despliegue_<destino>.acta.sig

Cómo firma el custodio (con su clave Ed25519; la privada nunca entra en el paquete):
  ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n aeth3r-kit/<ID> agentes/<X>/firmas/identidad.acta

La lista de firmantes es un archivo allowed_signers de OpenSSH, fuera del paquete, que escribe el chief.
Cada línea dice qué clave puede firmar qué tarjeta, por ejemplo:
  3el namespaces="aeth3r-kit/*,!aeth3r-kit/DELTA" ssh-ed25519 AAAA...
  a1  namespaces="aeth3r-kit/DELTA"              ssh-ed25519 AAAA...

Volver a sellar la identidad o re-autorizar el despliegue invalida la firma correspondiente:
el custodio tiene que firmar otra vez. Eso es lo que cierra F4.

Quién firma qué no lo dice la tarjeta: lo dice la lista de firmantes, fuera del paquete (F5).
Y el propio kit va firmado: HERRAMIENTAS.sha256 + .sig, que el chief comprueba con OpenSSH y
sha256sum sin fiarse de ningún programa del paquete (ver README).
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import (DIR_FIRMAS, ESPACIO_HERRAMIENTAS, MANIFIESTO_HERRAMIENTAS, ErrorTarjeta,  # noqa: E402
                   acta_firma, cargar_tarjeta, comprobar_despliegue, contenido_manifiesto, espacio_firma,
                   huella, nombre_acta, ruta_firmantes, verificar_firma, verificar_fuentes,
                   verificar_herramientas)

KIT = pathlib.Path(__file__).resolve().parent.parent

PLANTILLA = """# Lista de firmantes del KIT GPT → Agente (formato allowed_signers de OpenSSH).
# Guárdala FUERA del paquete (por ejemplo ~/.config/aeth3r/firmantes) y pásala con --firmantes
# o con la variable AETH3R_FIRMANTES. La clave pública de cada línea es la que el custodio
# publica también en su perfil de GitHub (https://github.com/<usuario>.keys), para poder cotejarla.
#
# principal   qué tarjetas puede firmar                         clave pública (una línea de id_ed25519.pub)
3el namespaces="aeth3r-kit/*,!aeth3r-kit/DELTA" ssh-ed25519 AAAA...clave-publica-del-chief
a1  namespaces="aeth3r-kit/DELTA" ssh-ed25519 AAAA...clave-publica-de-A1
#
# Con estas dos líneas el chief firma todas las tarjetas menos la de Delta, y solo A1 firma la de Delta
# (invariante 10 de Delta: A1 decide sobre su participación y su canon). Quitar «,!aeth3r-kit/DELTA»
# permitiría al chief firmarla también; es decisión suya y de A1.
"""


def comprobar_tarjeta(base, card):
    """Errores que impiden firmar: no se firma lo que no está sellado e intacto."""
    errores = []
    faltan, alteradas, fuera = verificar_fuentes(base, card)
    errores += [f"fuente pendiente: {x}" for x in faltan]
    errores += [f"fuente alterada desde el sello: {x}" for x in alteradas]
    errores += [f"ruta fuera de la carpeta: {x}" for x in fuera]
    if card["estado"] != "SELLADA" or not card["huella"]:
        errores.append("tarjeta sin sellar (ejecuta sellar.py --escribir)")
    elif huella(card) != card["huella"]:
        errores.append("la tarjeta cambió desde el sello: vuelve a sellar antes de firmar")
    return errores


def preparar(base, card, destino):
    errores = comprobar_tarjeta(base, card)
    if errores:
        for e in errores:
            print(f"ERROR {e}")
        print("No se prepara nada para firmar.")
        return 1
    d = base / DIR_FIRMAS
    d.mkdir(exist_ok=True)
    ns = espacio_firma(card)
    actas = [("identidad", None)]
    motivo = comprobar_despliegue(card, destino) if destino in card["proyecciones"] else "SIN_DESTINO"
    if motivo is None:
        actas.append(("despliegue", destino))
    print(f"Tarjeta {card['id']} — {card['nombre']}")
    print(f"  huella de identidad: {card['huella']}")
    print("  invariantes que firmas:")
    for i, x in enumerate(card["invariantes"], 1):
        print(f"    {i}. {x}")
    if motivo is None and "motor" in card["proyecciones"][destino]:
        conf = card["proyecciones"][destino]
        print(f"  despliegue {destino}: {conf.get('motor')} · {conf.get('modelo')} · pesos {conf.get('digest')}"
              f" · think {conf.get('think')} · red {conf.get('red')} · sin tools")
    elif motivo is None:
        conf = card["proyecciones"][destino]
        red = (conf.get("entorno") or {}).get("network", {"access": "disabled"})
        print(f"  despliegue {destino}: modelo {conf.get('modelo')} · tools {[t.get('type') for t in conf.get('tools', [])]}"
              f" · entorno {(conf.get('entorno') or {}).get('type')} · red {red}")
    elif motivo == "SIN_SELLO":
        print(f"  despliegue {destino}: sin autorizar todavía; solo se prepara la identidad")
    elif motivo != "SIN_DESTINO":
        print(f"  despliegue {destino}: {motivo}; solo se prepara la identidad")
    print("Para firmar, con tu clave (la privada no sale de tu equipo):")
    for tipo, dest in actas:
        acta = d / nombre_acta(tipo, dest)
        acta.write_bytes(acta_firma(card, tipo, dest))
        print(f"  ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n {ns} {acta.as_posix()}")
    print(f"Se crean los .sig al lado. Comprueba con: python -I herramientas/firmas.py verificar "
          f"{base.as_posix()} --firmantes RUTA")
    return 0


def verificar(base, card, destino, firmantes_arg):
    firmantes, motivo = ruta_firmantes(firmantes_arg, KIT)
    if motivo:
        print(f"ERROR {motivo}")
        return 1
    errores = comprobar_tarjeta(base, card)
    for e in errores:
        print(f"ERROR {e}")
    malos = bool(errores)
    quien, motivo = verificar_herramientas(KIT, firmantes)
    if quien:
        print(f"  ok    herramientas del kit: firmadas por {quien}")
    else:
        malos = True
        print("  FALTA firma de las herramientas del kit: "
              + ("sin firmar todavía (firmas.py herramientas)" if motivo == "SIN_FIRMA" else motivo))
    pares = [("identidad", None)]
    if destino in card["proyecciones"] and card["proyecciones"][destino].get("sello_despliegue"):
        pares.append(("despliegue", destino))
    for tipo, dest in pares:
        quien, motivo = verificar_firma(base, card, tipo, dest, firmantes)
        if quien:
            print(f"  ok    firma de {tipo}{' ' + dest if dest else ''}: {quien}")
        else:
            malos = True
            print(f"  FALTA firma de {tipo}{' ' + dest if dest else ''}: "
                  + ("sin firmar todavía" if motivo == "SIN_FIRMA" else motivo))
    print("FIRMADA" if not malos else "SIN FIRMA VÁLIDA")
    return 0 if not malos else 1


def herramientas():
    m = KIT / MANIFIESTO_HERRAMIENTAS
    m.write_bytes(contenido_manifiesto(KIT))
    n = len(m.read_text(encoding="utf-8").splitlines())
    print(f"Escrito {MANIFIESTO_HERRAMIENTAS}: {n} archivos (herramientas, pruebas y sondas).")
    print("Revisa el código antes de firmarlo: firmar dice «estas herramientas son las mías».")
    print(f"  ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n {ESPACIO_HERRAMIENTAS} {MANIFIESTO_HERRAMIENTAS}")
    print("Comprobación sin fiarse del paquete (OpenSSH y sha256sum):")
    print(f"  ssh-keygen -Y verify -f RUTA_FIRMANTES -I 3el -n {ESPACIO_HERRAMIENTAS} "
          f"-s {MANIFIESTO_HERRAMIENTAS}.sig < {MANIFIESTO_HERRAMIENTAS} && sha256sum -c --strict {MANIFIESTO_HERRAMIENTAS}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["preparar", "verificar", "plantilla", "herramientas"])
    ap.add_argument("dir_agente", nargs="?")
    ap.add_argument("--destino", default="openai_agents")
    ap.add_argument("--firmantes")
    args = ap.parse_args()
    if args.accion == "plantilla":
        print(PLANTILLA, end="")
        return 0
    if args.accion == "herramientas":
        return herramientas()
    if not args.dir_agente:
        ap.error("falta la carpeta del agente")
    base = pathlib.Path(args.dir_agente)
    try:
        _, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2
    if args.accion == "preparar":
        return preparar(base, card, args.destino)
    return verificar(base, card, args.destino, args.firmantes)


if __name__ == "__main__":
    sys.exit(main())
