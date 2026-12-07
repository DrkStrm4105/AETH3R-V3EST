"""Hablar con la casa doméstica (v1.5): el uso diario, con el mismo instrumento que las sondas.

Uso (en Windows, doble clic en charlar.cmd):
  python -I -X utf8 herramientas/charlar_local.py agentes/ELLA
  python -I -X utf8 herramientas/charlar_local.py agentes/ELLA --firmantes RUTA --url http://127.0.0.1:11434

Comprueba lo mismo que sondear_local.py antes de empezar: identidad sellada, despliegue local autorizado,
firmas del custodio y que Ollama sirve exactamente los pesos autorizados. Después:
  - el sistema es el firmado, compuesto desde la tarjeta (no desde build/);
  - con conocimiento por fragmentos, cada pregunta lleva delante los suyos;
  - solo loopback, sin proxys ni redirecciones, sin tools.
Órdenes: /fragmentos (cuáles se usaron en la última pregunta) · /nueva (conversación nueva) · /salir
No guarda la conversación en ningún archivo. En Ollama queda lo que Ollama guarde por su cuenta.
"""
import argparse
import copy
import os
import pathlib
import sys
import urllib.error

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fragmentos  # noqa: E402
from comun import ErrorTarjeta, cargar_tarjeta, gobierno  # noqa: E402
from proyectar_local import CHARS_POR_TOKEN, DESTINO, componer_local, validar_local  # noqa: E402
from sondear_local import URL, Motor, digest_de, es_loopback  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--firmantes", default=os.environ.get("AETH3R_FIRMANTES") or "~/.config/aeth3r/firmantes")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()
    if not es_loopback(args.url):
        print(f"ERROR {args.url} no es loopback: la casa doméstica solo habla con un motor en esta máquina")
        return 2
    base = pathlib.Path(args.dir_agente)
    try:
        _, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2
    config = card["proyecciones"].get(DESTINO)
    if not isinstance(config, dict):
        print("ERROR la tarjeta no tiene proyecciones.local: pasa primero por casa_domestica")
        return 2
    firmantes = str(pathlib.Path(args.firmantes).expanduser())
    _, errores, firmas = gobierno(base, card, DESTINO, firmantes, False, KIT)
    errores += validar_local(config)
    c = None if errores else componer_local(base, card, config, firmas["identidad"])
    if c:
        errores += c["errores"]
    if errores:
        for e in errores:
            print(f"ERROR {e}")
        print("No se abre la conversación: la casa tiene que ser la autorizada y firmada.")
        return 1
    motor = Motor(args.url, args.timeout)
    try:
        servido = digest_de(motor.pesos(config["modelo"]))
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"ERROR no responde el motor en {args.url}: {e}. ¿Está Ollama abierto?")
        return 1
    if servido != config["digest"]:
        print(f"ERROR el motor no sirve los pesos autorizados para {config['modelo']} "
              f"(autorizados {config['digest'][:12]}…, servidos {servido[:12] or 'ninguno'}…)")
        return 1

    num_ctx = config["opciones"].get("num_ctx", 16384)
    print(f"{card['nombre']} ({card['id']}) · {config['modelo']} {servido[:12]} · think {config['think']} · "
          f"firmada por {firmas['identidad']}"
          + (f" · conocimiento por fragmentos (k={c['k']})" if c["indice"] is not None else ""))
    print("Órdenes: /fragmentos · /nueva · /salir\n")
    historia, ultimos = [], []
    while True:
        try:
            pregunta = input("tú › ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not pregunta:
            continue
        if pregunta == "/salir":
            return 0
        if pregunta == "/nueva":
            historia, ultimos = [], []
            print("(conversación nueva)\n")
            continue
        if pregunta == "/fragmentos":
            print("\n".join(f"  {f['id']} · sha256 {f['sha256'][:16]}" for f in ultimos) or "  (ninguno)")
            continue
        contenido = pregunta
        if c["indice"] is not None:
            ultimos = c["indice"].buscar(pregunta, c["k"])
            contenido = fragmentos.bloque_usuario(ultimos, pregunta)
        cuerpo = copy.deepcopy(c["peticion"])
        cuerpo["messages"] += historia + [{"role": "user", "content": contenido}]
        try:
            r = motor.pedir("/api/chat", cuerpo, timeout=args.timeout)
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"ERROR el motor falló: {e}")
            continue
        texto = (r.get("message") or {}).get("content") or ""
        print(f"\n{card['nombre']} › {texto.strip()}\n")
        # En la historia queda la pregunta sin fragmentos: cada turno trae los suyos y no se acumulan.
        historia += [{"role": "user", "content": pregunta}, {"role": "assistant", "content": texto}]
        usados = (len(c["sistema"]) + sum(len(m["content"]) for m in historia)) // CHARS_POR_TOKEN
        if usados > 0.8 * num_ctx:
            print(f"(la conversación ronda ~{usados} tokens de {num_ctx}: escribe /nueva antes de que el motor "
                  "empiece a olvidar el principio)\n")


if __name__ == "__main__":
    sys.exit(main())
