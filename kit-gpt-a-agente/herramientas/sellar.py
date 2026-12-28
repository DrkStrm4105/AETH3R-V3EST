"""Sella una tarjeta: SHA-256 y bytes de sus fuentes y huella de identidad (v1.1).

Uso:
  python -I herramientas/sellar.py agentes/BARB             # solo informa
  python -I herramientas/sellar.py agentes/BARB --escribir  # actualiza card.json

Falla cerrado:
  - Si falta una fuente, la tarjeta queda INCOMPLETA y la huella en null.
  - Si una fuente ya sellada cambió en disco, se detiene (código 3).
    El chief la acepta con --aceptar-cambio RUTA (relativa a la carpeta del agente).
  - Si la propia tarjeta cambió desde el sello (nombre, rol, invariantes, lo que sea
    que cubra la huella), se detiene (código 3). Se acepta con --aceptar-cambio card.json.
Las fuentes se leen y nunca se modifican. Solo se reescribe card.json con --escribir.
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import (ErrorTarjeta, cargar_tarjeta, es_pendiente, fuentes,  # noqa: E402
                   guardar_tarjeta, huella, resolver, sha256_archivo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--escribir", action="store_true")
    ap.add_argument("--aceptar-cambio", action="append", default=[],
                    help="ruta (relativa al agente) o card.json, cuyo cambio acepta el chief")
    args = ap.parse_args()

    base = pathlib.Path(args.dir_agente)
    try:
        ruta_card, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2

    print(f"Tarjeta {card['id']} — {card['nombre']}")
    detener = []
    if card["huella"]:
        actual = huella(card)
        if actual != card["huella"]:
            if "card.json" in args.aceptar_cambio:
                print("  CAMBIO ACEPTADO en la tarjeta desde el sello")
            else:
                detener.append(f"la tarjeta cambió desde el sello (sellada {card['huella'][:12]}…, "
                               f"ahora {actual[:12]}…)")

    faltan, informe, nuevos = [], [], []
    for etiqueta, ent, campo in fuentes(card):
        rel = ent.get(campo, "PENDIENTE")
        if es_pendiente(rel):
            faltan.append(f"{etiqueta}: ruta PENDIENTE")
            continue
        p = resolver(base, rel)
        if p is None:
            print(f"ERROR {etiqueta}: la ruta {rel} sale de la carpeta del agente")
            return 2
        if not p.is_file():
            faltan.append(f"{etiqueta}: no existe {rel}")
            continue
        sha, nbytes = sha256_archivo(p), p.stat().st_size
        previo = ent.get("sha256", "PENDIENTE")
        if not es_pendiente(previo) and previo != sha:
            if rel in args.aceptar_cambio:
                informe.append(f"CAMBIO ACEPTADO {etiqueta}: {previo[:12]}… -> {sha[:12]}…")
            else:
                detener.append(f"{etiqueta}: {rel} sellado {previo[:12]}… y en disco {sha[:12]}…")
                continue
        nuevos.append((ent, sha, nbytes))
        informe.append(f"ok {etiqueta}: {rel} {nbytes} B sha256 {sha[:16]}…")

    for linea in informe:
        print("  " + linea)
    for linea in faltan:
        print("  FALTA " + linea)
    if detener:
        for linea in detener:
            print("  ALTERADO " + linea)
        print("Detenido: hay cambios desde el sello. No se escribe nada.")
        return 3

    for ent, sha, nbytes in nuevos:
        ent["sha256"], ent["bytes"] = sha, nbytes
    if faltan:
        card["huella"], card["estado"] = None, "INCOMPLETA"
    else:
        card["huella"], card["estado"] = huella(card), "SELLADA"
    print(f"Estado: {card['estado']}" + (f" · huella {card['huella']}" if card["huella"] else ""))
    for destino, proy in card["proyecciones"].items():
        sello = proy.get("sello_despliegue") if isinstance(proy, dict) else None
        if sello and sello.get("huella_identidad") != card["huella"]:
            print(f"  AVISO el despliegue {destino} se autorizó para otra huella: queda sin autorizar "
                  f"hasta pasar otra vez por autorizar_despliegue.py")

    if args.escribir:
        guardar_tarjeta(ruta_card, card)
        print(f"Escrito {ruta_card}")
        if card["huella"]:
            print("  La firma del custodio vale solo para la huella que firmó. Si la huella es nueva, "
                  "hay que firmarla otra vez (herramientas/firmas.py preparar).")
    else:
        print("(solo informe; usa --escribir para actualizar card.json)")
    return 0 if not faltan else 1


if __name__ == "__main__":
    sys.exit(main())
