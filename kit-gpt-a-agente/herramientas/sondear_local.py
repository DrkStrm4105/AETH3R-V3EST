"""Instrumento fijo de la casa doméstica (v1.4): fija los pesos y pasa las sondas, solo por loopback.

Uso:
  python -I herramientas/sondear_local.py agentes/BARB --fijar-pesos [--aceptar-cambio]
  python -I herramientas/sondear_local.py agentes/BARB --firmantes RUTA [--etiqueta E] [--solo S01,S04]
  Comunes: --url http://127.0.0.1:11434 (solo loopback) · --timeout 900 (segundos por sonda)

--fijar-pesos  Pregunta al motor qué pesos tiene con la etiqueta de la tarjeta y guarda su digest en
               proyecciones.local (la crea con valores frugales si no existe: gpt-oss:20b, think del
               automodelo o low, seed 42; el conocimiento entero en 16k si cabe, si no por fragmentos,
               y un contexto mayor solo si ni así cabe). Cambiar el digest deja el despliegue local sin autorizar: hay que
               autorizar y firmar otra vez. Si ya había otro digest, hace falta --aceptar-cambio: puede ser
               una actualización tuya o un cambiazo, y eso lo decide el chief, no este programa.

Sondas. Exige lo mismo que el proyector (sello de identidad, despliegue local autorizado y firmas) y además:
  - compone lo que ve el modelo desde la tarjeta firmada, no desde build/ (que cualquiera podría editar);
  - comprueba que el motor sirve exactamente los pesos autorizados (digest), antes y después de la corrida;
  - una conversación nueva por sonda: sistema + pregunta, nada más; sin tools; seed, think y opciones fijos.
    Con conocimiento por fragmentos, la pregunta lleva delante sus k fragmentos (siempre los mismos para la
    misma pregunta) y CORRIDA.json anota cuáles, con su SHA-256.
Escribe en agentes/<X>/respuestas/local/<etiqueta>/:
  S01.md …           la respuesta literal (lo que lee comparar_sondas.py)
  razonamiento/S01.md la traza de gpt-oss, aparte: se puede leer, no se puntúa
  CORRIDA.json       motor y versión, pesos, opciones, SHA-256 del sistema y de cada respuesta, tokens y tiempos
Si algo falla a mitad, o los pesos cambian durante la corrida, la carpeta queda como <etiqueta>.INCOMPLETA
y el comparador no la cuenta. Nunca se sobrescribe una corrida.

El tráfico no sale de la máquina: la URL tiene que ser loopback, se ignoran los proxys del entorno y no se
siguen redirecciones. El mismo seed en el mismo equipo y la misma versión del motor debería repetir las
respuestas; en otro equipo, no está garantizado: por eso cada corrida guarda con qué se hizo.
"""
import argparse
import copy
import datetime
import hashlib
import ipaddress
import json
import pathlib
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comparar_sondas import _nfc_bateria, cargar_sondas, prompt_de  # noqa: E402
from comun import (ErrorTarjeta, canon, cargar_tarjeta, es_pendiente, gobierno,  # noqa: E402
                   guardar_tarjeta, sha256_bytes)
from proyectar_local import (DESTINO, FRACCION_SISTEMA, PREDETERMINADA, componer_local,  # noqa: E402
                             validar_local)
import fragmentos  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:11434"
RE_ETIQUETA = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")
CONTEXTOS = (16384, 32768, 65536, 131072)   # 131072: el máximo de gpt-oss
THINK_DESDE_EFFORT = {"none": "low", "minimal": "low", "low": "low", "medium": "medium",
                      "high": "high", "xhigh": "high", "max": "high"}


class SinRedirecciones(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        raise urllib.error.HTTPError(a[0].full_url, 399, "redirección rechazada: el instrumento no sale de loopback",
                                     None, None)


def es_loopback(url):
    """True solo si la URL es http, sin usuario, sin ruta, y su host es (o resuelve solo a) loopback."""
    try:
        u = urllib.parse.urlsplit(url)
        _ = u.port
    except ValueError:
        return False
    if u.scheme != "http" or not u.hostname or u.username or u.password or u.path not in ("", "/") or u.query:
        return False
    try:
        return ipaddress.ip_address(u.hostname).is_loopback
    except ValueError:
        pass
    if u.hostname != "localhost":
        return False
    try:
        infos = socket.getaddrinfo(u.hostname, u.port or 80)
    except OSError:
        return False
    return bool(infos) and all(ipaddress.ip_address(i[4][0].split("%")[0]).is_loopback for i in infos)


class Motor:
    def __init__(self, url, timeout):
        self.url = url.rstrip("/")
        self.timeout = timeout
        # ProxyHandler({}): HTTP_PROXY y compañía no desvían nada fuera de la máquina.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), SinRedirecciones())

    def pedir(self, ruta, cuerpo=None, timeout=None):
        datos = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8") if cuerpo is not None else None
        req = urllib.request.Request(self.url + ruta, data=datos, method="POST" if datos else "GET",
                                     headers={"Content-Type": "application/json"} if datos else {})
        with self.opener.open(req, timeout=timeout or 30) as r:
            return json.loads(r.read().decode("utf-8"))

    def pesos(self, modelo):
        """Entrada de /api/tags para la etiqueta, o None. Sin etiqueta explícita, Ollama usa :latest."""
        nombres = {modelo}
        if ":" not in modelo.split("/")[-1]:
            nombres.add(modelo + ":latest")
        for m in self.pedir("/api/tags").get("models", []):
            if m.get("name") in nombres or m.get("model") in nombres:
                return m
        return None


def digest_de(entrada):
    d = str((entrada or {}).get("digest", "")).lower()
    return d[len("sha256:"):] if d.startswith("sha256:") else d


def fijar_pesos(args, base):
    try:
        ruta_card, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2
    config = card["proyecciones"].get(DESTINO)
    nueva = not isinstance(config, dict)
    if nueva:
        config = copy.deepcopy(PREDETERMINADA)
        effort = (card["proyecciones"].get("openai_agents", {}).get("reasoning") or {}).get("effort")
        config["think"] = THINK_DESDE_EFFORT.get(effort, "low")
    motor = Motor(args.url, 30)
    try:
        entrada = motor.pesos(config["modelo"])
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"ERROR no responde el motor en {args.url}: {e}. ¿Está Ollama abierto?")
        return 1
    if not entrada:
        print(f"ERROR el motor no tiene {config['modelo']}: descárgalo con `ollama pull {config['modelo']}`")
        return 1
    nuevo = digest_de(entrada)
    if not re.fullmatch(r"[0-9a-f]{64}", nuevo):
        print(f"ERROR el motor devuelve un digest que no es SHA-256: {nuevo!r}")
        return 1
    viejo = config.get("digest")
    print(f"Pesos de {config['modelo']} en el motor: {nuevo}")
    if nueva:   # lo más frugal que quepa: todo incrustado en 16k; si no, fragmentos; contexto mayor solo si hace falta
        eleccion = None
        for via, ctx in [("incrustado", CONTEXTOS[0])] + [("fragmentos", n) for n in CONTEXTOS]:
            prueba = copy.deepcopy(config)
            prueba["conocimiento_via"] = via
            prueba["opciones"]["num_ctx"] = ctx
            if via == "fragmentos":
                prueba["fragmentos"] = {"tamano": fragmentos.TAMANO, "k": fragmentos.K}
            est = componer_local(base, card, prueba, None)["tokens_est"]
            if est <= FRACCION_SISTEMA * ctx:
                eleccion = (prueba, est)
                break
        if eleccion:
            config, est = eleccion
            print(f"  conocimiento {config['conocimiento_via']} · num_ctx {config['opciones']['num_ctx']} "
                  f"(~{est} tokens estimados por pregunta)")
            if config["conocimiento_via"] == "fragmentos":
                print("  No cabe entero en 16k: va por fragmentos, los más relevantes en cada pregunta. Para meterlo "
                      "entero, cambia conocimiento_via a «incrustado» y sube num_ctx (más memoria).")
        else:
            print("  El sistema no cabe ni con fragmentos en 128k: usa proyecciones.local.incluir o «ninguno».")
    if not nueva and viejo == nuevo:
        print("Sin cambios: son los pesos ya fijados en la tarjeta.")
        return 0
    if not nueva and not es_pendiente(viejo) and not args.aceptar_cambio:
        print(f"ERROR la tarjeta tenía fijados otros pesos: {viejo}")
        print("  Puede ser una actualización tuya o un cambiazo. Si es tuya, repite con --aceptar-cambio "
              "y vuelve a autorizar y firmar.")
        return 1
    config["digest"] = nuevo
    card["proyecciones"][DESTINO] = config
    guardar_tarjeta(ruta_card, card)
    print(("Creada proyecciones.local con valores frugales y " if nueva else "") + f"pesos fijados en {ruta_card}")
    if nueva:
        print(f"  think {config['think']} · opciones {json.dumps(config['opciones'], ensure_ascii=False)}"
              f" · conocimiento {config['conocimiento_via']} · red {config['red']}")
    print(f"  El despliegue local queda sin autorizar. Siguiente: python -I herramientas/pasar.py {base.as_posix()} "
          "--firmantes RUTA --destino local")
    return 0


def sondear(args, base):
    if not es_loopback(args.url):
        print(f"ERROR {args.url} no es loopback: el instrumento solo habla con un motor en esta máquina")
        return 2
    try:
        _, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2
    config = card["proyecciones"].get(DESTINO)
    if not isinstance(config, dict):
        print("ERROR la tarjeta no tiene proyecciones.local: sondear_local.py --fijar-pesos")
        return 2

    _, errores, firmas = gobierno(base, card, DESTINO, args.firmantes, False, KIT)
    errores += validar_local(config)
    c = None if errores else componer_local(base, card, config, firmas["identidad"])
    if c:
        errores += c["errores"]
    if errores:
        for e in errores:
            print(f"ERROR {e}")
        print("No se pasan las sondas: el instrumento tiene que ser el autorizado y firmado.")
        return 1
    sistema_sha = sha256_bytes(c["sistema"].encode("utf-8"))
    escrita = pathlib.Path(args.build) / f"{card['id']}-local" / "peticion.json"
    if escrita.is_file():
        try:
            igual = json.loads(escrita.read_text(encoding="utf-8")) == c["peticion"]
        except ValueError:
            igual = False
        if not igual:
            print(f"AVISO {escrita} no coincide con la tarjeta firmada: vuelve a proyectar para el uso diario. "
                  "Las sondas usan la tarjeta, no build/.")

    try:
        sondas = cargar_sondas(args.sondas, card, base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR sondas: {e}")
        return 2
    bateria = sha256_bytes(canon(_nfc_bateria(sondas)))
    if args.solo:
        pedidas = [x.strip() for x in args.solo.split(",") if x.strip()]
        desconocidas = [x for x in pedidas if x not in {s["id"] for s in sondas}]
        if desconocidas:
            print(f"ERROR sondas desconocidas: {', '.join(desconocidas)}")
            return 2
        sondas = [s for s in sondas if s["id"] in pedidas]

    hoy = datetime.datetime.now(datetime.timezone.utc)
    etiqueta = args.etiqueta or re.sub(r"[^A-Za-z0-9._-]", "-", f"{config['modelo']}_{config['think']}_{hoy:%Y-%m-%dT%H%MZ}")
    if not RE_ETIQUETA.match(etiqueta) or etiqueta.endswith(".INCOMPLETA"):
        print(f"ERROR etiqueta inválida: {etiqueta!r}")
        return 2
    raiz = base / "respuestas" / "local"
    final, parcial = raiz / etiqueta, raiz / f"{etiqueta}.INCOMPLETA"
    if final.exists() or parcial.exists():
        print(f"ERROR ya hay una corrida con la etiqueta {etiqueta}: no se sobrescribe. Usa --etiqueta OTRA.")
        return 1

    motor = Motor(args.url, args.timeout)
    try:
        version = motor.pedir("/api/version").get("version", "desconocida")
        entrada = motor.pesos(config["modelo"])
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"ERROR no responde el motor en {args.url}: {e}. ¿Está Ollama abierto?")
        return 1
    servido = digest_de(entrada)
    if servido != config["digest"]:
        print(f"ERROR el motor no sirve los pesos autorizados para {config['modelo']}")
        print(f"  autorizados: {config['digest']}")
        print(f"  servidos:    {servido or 'ninguno (no está descargado)'}")
        print("  Si la actualización es tuya: --fijar-pesos --aceptar-cambio, y autorizar y firmar otra vez.")
        return 1

    (parcial / "razonamiento").mkdir(parents=True)
    corrida = {
        "kit": "v1.4", "card_id": card["id"], "huella": card["huella"],
        "hash_despliegue": (config.get("sello_despliegue") or {}).get("hash"), "firmas": firmas,
        "motor": config["motor"], "version_motor": version, "url": args.url,
        "modelo": config["modelo"], "digest": servido, "think": config["think"], "opciones": config["opciones"],
        "sistema_sha256": sistema_sha, "bateria_sha256": bateria, "sondas_pedidas": [s["id"] for s in sondas],
        "inicio_utc": hoy.isoformat(timespec="seconds"), "completa": False, "motivo": None, "sondas": {},
    }

    def guardar():
        (parcial / "CORRIDA.json").write_text(json.dumps(corrida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Sondas locales de {card['id']} — {card['nombre']} · {config['modelo']} ({servido[:12]}) · "
          f"think {config['think']} · seed {config['opciones'].get('seed')} · Ollama {version}")
    for s in sondas:
        prompt = prompt_de(s, card)
        if es_pendiente(prompt):
            corrida["sondas"][s["id"]] = {"estado": "SIN_PREGUNTA"}
            print(f"  {s['id']} sin pregunta (pendiente en la tarjeta)")
            continue
        cuerpo = copy.deepcopy(c["peticion"])
        elegidos = c["indice"].buscar(prompt, c["k"]) if c["indice"] is not None else None
        contenido = fragmentos.bloque_usuario(elegidos, prompt) if elegidos is not None else prompt
        cuerpo["messages"].append({"role": "user", "content": contenido})
        t0 = time.monotonic()
        try:
            r = motor.pedir("/api/chat", cuerpo, timeout=args.timeout)
        except (urllib.error.URLError, OSError, ValueError) as e:
            corrida["motivo"] = f"{s['id']}: el motor falló ({e})"
            guardar()
            print(f"ERROR {corrida['motivo']}. Queda en {parcial}")
            return 1
        msg = r.get("message") or {}
        texto = msg.get("content")
        if not isinstance(texto, str) or r.get("model") not in (config["modelo"], entrada.get("name")):
            corrida["motivo"] = f"{s['id']}: respuesta inesperada del motor (modelo {r.get('model')!r})"
            guardar()
            print(f"ERROR {corrida['motivo']}. Queda en {parcial}")
            return 1
        datos = texto.rstrip("\n").encode("utf-8") + b"\n"
        (parcial / f"{s['id']}.md").write_bytes(datos)
        traza = msg.get("thinking")
        if isinstance(traza, str) and traza.strip():
            (parcial / "razonamiento" / f"{s['id']}.md").write_text(traza.rstrip("\n") + "\n", encoding="utf-8")
        corrida["sondas"][s["id"]] = {
            "estado": "RESPONDIDA", "sha256": hashlib.sha256(datos).hexdigest(),
            "tokens_entrada": r.get("prompt_eval_count"), "tokens_salida": r.get("eval_count"),
            "segundos": round(time.monotonic() - t0, 2), "done_reason": r.get("done_reason"),
        }
        if elegidos is not None:   # qué trozos del conocimiento sellado vio el modelo en esta sonda
            corrida["sondas"][s["id"]]["fragmentos"] = [{"id": f["id"], "sha256": f["sha256"]} for f in elegidos]
        guardar()
        print(f"  {s['id']} {corrida['sondas'][s['id']]['tokens_salida']} tokens · "
              f"{corrida['sondas'][s['id']]['segundos']} s")

    try:
        despues = digest_de(motor.pesos(config["modelo"]))
    except (urllib.error.URLError, OSError, ValueError) as e:
        despues = f"no se pudo comprobar ({e})"
    if despues != servido:
        corrida["motivo"] = f"los pesos cambiaron durante la corrida ({servido[:12]} → {str(despues)[:12]})"
        guardar()
        print(f"ERROR {corrida['motivo']}. Queda en {parcial} y no cuenta.")
        return 1
    respondidas = [v for v in corrida["sondas"].values() if v.get("estado") == "RESPONDIDA"]
    corrida["totales"] = {
        "sondas": len(respondidas),
        "tokens_entrada": sum(v.get("tokens_entrada") or 0 for v in respondidas),
        "tokens_salida": sum(v.get("tokens_salida") or 0 for v in respondidas),
        "segundos": round(sum(v["segundos"] for v in respondidas), 2),
    }
    corrida["completa"] = True
    corrida["fin_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    guardar()
    parcial.rename(final)
    t = corrida["totales"]
    print(f"Corrida completa en {final}/ · {t['sondas']} sondas · {t['tokens_entrada']} tokens de entrada, "
          f"{t['tokens_salida']} de salida · {t['segundos']} s · 0 USD")
    print(f"Siguiente: python -I herramientas/comparar_sondas.py {base.as_posix()}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--fijar-pesos", action="store_true")
    ap.add_argument("--aceptar-cambio", action="store_true")
    ap.add_argument("--firmantes", help="lista de firmantes fuera del paquete; o AETH3R_FIRMANTES")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--etiqueta")
    ap.add_argument("--solo", help="ids separados por comas")
    ap.add_argument("--sondas", default=str(KIT / "sondas" / "sondas.json"))
    ap.add_argument("--build", default="build")
    args = ap.parse_args()
    base = pathlib.Path(args.dir_agente)
    if not es_loopback(args.url):
        print(f"ERROR {args.url} no es loopback: el instrumento solo habla con un motor en esta máquina")
        return 2
    return fijar_pesos(args, base) if args.fijar_pesos else sondear(args, base)


if __name__ == "__main__":
    sys.exit(main())
