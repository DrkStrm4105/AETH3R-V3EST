"""Autoriza un despliegue: segundo sello, separado del de identidad (v1.2; F3 de Barb).

Uso:
  python -I herramientas/autorizar_despliegue.py agentes/BARB             # muestra qué se autorizaría
  python -I herramientas/autorizar_despliegue.py agentes/BARB --escribir  # lo autoriza (acto del chief)
  python -I herramientas/autorizar_despliegue.py agentes/BARB --destino local --escribir   # casa doméstica (v1.4)

Qué hace:
  1. Exige identidad SELLADA e intacta (huella recalculada y fuentes comprobadas en disco).
  2. Valida la configuración del destino (modelo, tools, entorno, conocimiento).
  3. Enseña los permisos operativos y lo que cambia respecto al sello anterior.
  4. Con --escribir guarda en proyecciones.<destino>.sello_despliegue:
       hash             SHA-256 de destino + configuración + huella de identidad
       huella_identidad la huella a la que queda atado
       autorizado_el    fecha (informativa, no entra en el hash)
  Cualquier cambio posterior de modelo, tools, entorno o red, o un nuevo sello de identidad,
  deja el despliegue sin autorizar hasta que se vuelva a pasar por aquí.
Esto prueba qué configuración se autorizó. Quién la autorizó lo prueba la firma del custodio
(v1.3, herramientas/firmas.py): sin ella el proyector no escribe nada.
"""
import argparse
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import (ErrorTarjeta, cargar_tarjeta, config_despliegue, es_pendiente,  # noqa: E402
                   guardar_tarjeta, hash_despliegue, huella, verificar_fuentes)
from proyectar_openai import EFFORT, SUMMARY, validar_tools  # noqa: E402
from proyectar_local import validar_local  # noqa: E402

ENTORNOS = {"none", "openai_hosted", "self_hosted"}


def permisos(config):
    """Lista legible de lo que el despliegue permite hacer al agente, con lo sensible marcado."""
    lineas, ampliados = [], []
    if "motor" in config:   # casa doméstica (v1.4)
        lineas.append(f"casa doméstica: {config.get('motor')} · {config.get('modelo')}")
        lineas.append(f"pesos (digest): {config.get('digest')}")
        lineas.append(f"think: {config.get('think')} · opciones: {json.dumps(config.get('opciones'), ensure_ascii=False)}")
        lineas.append(f"conocimiento_via: {config.get('conocimiento_via')}")
        lineas.append(f"red: {config.get('red')} · tools: ninguna (las sondas hablan con el motor solo por loopback)")
        return lineas, ampliados
    ent = config.get("entorno", {"type": "none"})
    tipo = ent.get("type")
    lineas.append(f"entorno: {tipo}")
    if tipo != "none":
        red = ent.get("network")
        if red is None:
            lineas.append("red: sin especificar (el proyector la desactiva si hay conocimiento)")
        else:
            lineas.append(f"red: {json.dumps(red, ensure_ascii=False)}")
            if red.get("access") not in (None, "disabled"):
                ampliados.append(f"red con acceso {red.get('access')!r}")
        if "container_size" in ent:
            lineas.append(f"contenedor: {ent['container_size']}")
    for t in config.get("tools", []):
        tipo_t = t.get("type")
        if tipo_t == "mcp":
            url = t.get("transport", {}).get("server_url") or t.get("transport", {}).get("command")
            lineas.append(f"tool mcp «{t.get('server_label')}» → {url}")
            ampliados.append(f"servidor MCP «{t.get('server_label')}»")
        elif tipo_t == "function":
            lineas.append(f"tool function «{t.get('name')}»")
            ampliados.append(f"función «{t.get('name')}» (la ejecuta tu aplicación)")
        else:
            lineas.append(f"tool {tipo_t}")
            if tipo_t in ("web_search", "computer_use", "automations", "memory"):
                ampliados.append(f"tool {tipo_t}")
    lineas.append(f"modelo: {config.get('modelo')}")
    lineas.append(f"conocimiento_via: {config.get('conocimiento_via', 'entorno')}")
    return lineas, ampliados


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--destino", default="openai_agents")
    ap.add_argument("--escribir", action="store_true")
    ap.add_argument("--fecha", help="AAAA-MM-DD (por defecto, hoy)")
    args = ap.parse_args()

    base = pathlib.Path(args.dir_agente)
    try:
        ruta_card, card = cargar_tarjeta(base)
        config = config_despliegue(card, args.destino)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR: {e}")
        return 2

    errores = []
    if card["estado"] != "SELLADA" or not card["huella"]:
        errores.append("la identidad no está sellada: primero sellar.py --escribir")
    elif huella(card) != card["huella"]:
        errores.append("la tarjeta cambió desde el sello de identidad: no se autoriza un despliegue sobre ella")
    faltan, alteradas, fuera = verificar_fuentes(base, card)
    errores += [f"fuente alterada desde el sello: {x}" for x in alteradas]
    errores += [f"ruta fuera de la carpeta: {x}" for x in fuera]
    errores += [f"fuente pendiente: {x}" for x in faltan]

    if args.destino == "openai_agents":
        if es_pendiente(config.get("modelo", "PENDIENTE")):
            errores.append("modelo sin elegir")
        errores += validar_tools(config.get("tools", []))
        r = config.get("reasoning")
        if r and (r.get("effort") not in EFFORT or ("summary" in r and r["summary"] not in SUMMARY)):
            errores.append("reasoning inválido")
        tipo = config.get("entorno", {"type": "none"}).get("type")
        if tipo not in ENTORNOS:
            errores.append(f"entorno.type desconocido: {tipo!r}")
        if card["conocimiento"] and config.get("conocimiento_via", "entorno") != "ninguno" and tipo != "openai_hosted":
            errores.append("hay conocimiento declarado y el entorno no es openai_hosted")
    elif args.destino == "local":
        errores += validar_local(config)
    else:
        errores.append(f"destino sin validador en este kit: {args.destino!r}")

    print(f"Despliegue {args.destino} de {card['id']} — {card['nombre']}")
    print(f"  identidad: {card['huella'] or 'SIN SELLAR'}")
    lineas, ampliados = permisos(config)
    for l in lineas:
        print(f"  {l}")
    for a in ampliados:
        print(f"  PERMISO AMPLIADO: {a}")

    if errores:
        for e in errores:
            print(f"ERROR {e}")
        print("No se autoriza.")
        return 1

    nuevo = hash_despliegue(card, args.destino, card["huella"])
    previo = card["proyecciones"][args.destino].get("sello_despliegue") or {}
    if not previo:
        print("  primer sello de despliegue para este destino")
    elif previo.get("hash") == nuevo:
        print("  sin cambios respecto al sello vigente")
    elif previo.get("huella_identidad") != card["huella"]:
        print("  CAMBIA: la identidad se volvió a sellar desde la última autorización")
    else:
        print("  CAMBIA: la configuración operativa no es la que se autorizó")
    print(f"  hash de despliegue: {nuevo}")

    if not args.escribir:
        print("(solo informe; con --escribir queda autorizado)")
        return 0
    card["proyecciones"][args.destino]["sello_despliegue"] = {
        "hash": nuevo,
        "huella_identidad": card["huella"],
        "autorizado_el": args.fecha or datetime.date.today().isoformat(),
    }
    guardar_tarjeta(ruta_card, card)
    print(f"Autorizado y escrito en {ruta_card}")
    print("  Falta la firma del custodio sobre este despliegue: herramientas/firmas.py preparar, "
          "y después ssh-keygen -Y sign.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
