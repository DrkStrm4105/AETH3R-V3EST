"""Casa doméstica (v1.4): la misma tarjeta, sellada y firmada, en un modelo de pesos abiertos que
corre en el equipo del custodio (Ollama). Este programa no habla con nada: solo escribe archivos.
El único programa del kit que habla con el motor es sondear_local.py, y solo por loopback.

Uso:
  python -I herramientas/sondear_local.py  agentes/BARB --fijar-pesos       # 1. crea proyecciones.local y fija los pesos
  python -I herramientas/pasar.py          agentes/BARB --firmantes RUTA --destino local   # 2. autoriza, firma y proyecta
  python -I herramientas/proyectar_local.py agentes/BARB --firmantes RUTA  # (lo mismo que el final de pasar.py)
  python -I herramientas/proyectar_local.py agentes/BARB --borrador        # ver el resultado aunque falten cosas

Configuración (card.json → proyecciones.local). Fuera de la huella de identidad, dentro del sello de
despliegue: cambiar cualquiera de estos campos deja el despliegue sin autorizar.
  motor            "ollama"
  modelo           etiqueta local, p. ej. "gpt-oss:20b"
  digest           SHA-256 de los pesos tal como los lista el motor. Otros pesos con la misma etiqueta
                   (una actualización, o un cambiazo) tienen otro digest: no pasan sin re-autorizar.
  think            "low" | "medium" | "high" (gpt-oss no deja apagar el razonamiento)
  opciones         {"temperature": "1", "top_p": "1", "seed": 42, "num_ctx": 16384}
                   Los decimales van como texto: la tarjeta no admite floats.
  conocimiento_via "incrustado" (texto dentro del mensaje de sistema) | "fragmentos" (v1.5: los k trozos
                   más relevantes en cada pregunta; ver fragmentos.py) | "ninguno"
  fragmentos       solo con «fragmentos»: {"tamano": 1500, "k": 4}
  incluir          opcional: lista de nombres de archivo de conocimiento que entran (si no caben todos)
                   El texto de .docx y .pptx se extrae cada vez de los bytes sellados (sin copias que sellar);
                   PDF e imágenes no entran: el agente sabe que no los tiene.
  red              "ninguna". La casa doméstica no tiene tools: el modelo no puede pedir nada fuera.

Escribe en build/<ID>-local/:
  sistema.txt     mensaje de sistema: cabecera de tarjeta + conocimiento incrustado + literal del GPT
  peticion.json   cuerpo de POST /api/chat sin la pregunta: lo que usan las sondas (instrumento fijo)
  Modelfile       para `ollama create`: el uso diario. Las sondas no lo usan.
  comandos.txt
  RECIBO.json     huella, hash de despliegue, digest, firmas y SHA-256 de cada archivo escrito
"""
import argparse
import html
import io
import json
import pathlib
import re
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import (ErrorTarjeta, cargar_tarjeta, es_pendiente, gobierno, nfc, resolver,  # noqa: E402
                   sha256_archivo)
from no_secretos import buscar  # noqa: E402
from proyectar_openai import componer_instrucciones  # noqa: E402
import fragmentos  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent
DESTINO = "local"
MOTORES = {"ollama"}
THINK_GPT_OSS = {"low", "medium", "high"}
CLAVES = {"motor", "modelo", "digest", "think", "opciones", "conocimiento_via", "incluir", "fragmentos", "red",
          "sello_despliegue"}
OBLIGATORIAS = {"motor", "modelo", "digest", "think", "opciones", "conocimiento_via", "red"}
# Opciones de Ollama que el kit sabe validar. Decimales como texto; enteros como enteros.
DECIMALES = {"temperature": (0, 2), "top_p": (0, 1), "repeat_penalty": (0, 2)}
ENTEROS = {"seed": (0, 2**31 - 1), "num_ctx": (2048, 131072), "top_k": (0, 1000), "num_predict": (1, 131072)}
RE_MODELO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,199}$")
RE_DIGEST = re.compile(r"^[0-9a-f]{64}$")
RE_DECIMAL = re.compile(r"^\d{1,2}(\.\d{1,4})?$")
CHARS_POR_TOKEN = 3        # estimación prudente (por lo alto) para español; no es el tokenizador real
FRACCION_SISTEMA = 0.6     # el sistema no debe ocupar más del 60 % del contexto: queda sitio para hablar

PREDETERMINADA = {
    "motor": "ollama",
    "modelo": "gpt-oss:20b",
    "digest": "PENDIENTE: sondear_local.py --fijar-pesos",
    "think": "low",
    "opciones": {"temperature": "1", "top_p": "1", "seed": 42, "num_ctx": 16384},
    "conocimiento_via": "incrustado",
    "red": "ninguna",
    "sello_despliegue": None,
}


def es_gpt_oss(modelo):
    return str(modelo).split("/")[-1].startswith("gpt-oss")


def validar_local(config, exigir_digest=True):
    """Errores de una configuración local. Con exigir_digest=False, un digest PENDIENTE no es error."""
    errores = []
    for k in config:
        if k not in CLAVES:
            errores.append(f"campo no previsto en proyecciones.local: {k!r} (la casa doméstica no admite tools ni red)")
    for k in sorted(OBLIGATORIAS - config.keys()):
        errores.append(f"falta proyecciones.local.{k}")
    if config.get("motor") not in MOTORES:
        errores.append(f"motor no verificado: {config.get('motor')!r} (solo {', '.join(sorted(MOTORES))})")
    modelo = config.get("modelo", "")
    if es_pendiente(modelo) or not RE_MODELO.match(str(modelo)):
        errores.append(f"modelo inválido o sin elegir: {modelo!r}")
    dig = config.get("digest", "")
    if es_pendiente(dig):
        if exigir_digest:
            errores.append("pesos sin fijar (digest PENDIENTE): sondear_local.py --fijar-pesos")
    elif not RE_DIGEST.match(str(dig)):
        errores.append("digest inválido: 64 caracteres hexadecimales en minúscula")
    think = config.get("think")
    if es_gpt_oss(modelo):
        if think not in THINK_GPT_OSS:
            errores.append(f"think {think!r} no vale para gpt-oss: low, medium o high (el razonamiento no se apaga)")
    elif think not in THINK_GPT_OSS and not isinstance(think, bool):
        errores.append(f"think inválido: {think!r}")
    op = config.get("opciones")
    if not isinstance(op, dict):
        errores.append("opciones debe ser un objeto")
        op = {}
    for k in ("seed", "num_ctx"):
        if k not in op:
            errores.append(f"falta opciones.{k} (sin {k} el instrumento no es fijo)")
    for k, v in op.items():
        if k in DECIMALES:
            lo, hi = DECIMALES[k]
            if not isinstance(v, str) or not RE_DECIMAL.match(v) or not lo <= float(v) <= hi:
                errores.append(f"opciones.{k} debe ser un decimal como texto entre {lo} y {hi}: {v!r}")
        elif k in ENTEROS:
            lo, hi = ENTEROS[k]
            if isinstance(v, bool) or not isinstance(v, int) or not lo <= v <= hi:
                errores.append(f"opciones.{k} debe ser un entero entre {lo} y {hi}: {v!r}")
        else:
            errores.append(f"opción no verificada: {k!r}")
    if config.get("conocimiento_via") not in ("incrustado", "fragmentos", "ninguno"):
        errores.append("conocimiento_via debe ser «incrustado», «fragmentos» o «ninguno»")
    errores += fragmentos.validar(config)
    inc = config.get("incluir")
    if inc is not None and (not isinstance(inc, list) or not all(isinstance(x, str) and x for x in inc)):
        errores.append("incluir debe ser una lista de nombres de archivo de conocimiento")
    if config.get("red") != "ninguna":
        errores.append("red debe ser «ninguna»: la casa doméstica no sale de casa")
    return errores


def opciones_motor(config):
    """Opciones para Ollama: los decimales pasan de texto a número aquí, fuera de la tarjeta."""
    def num(k, v):
        if k in DECIMALES and isinstance(v, str) and RE_DECIMAL.match(v):
            return float(v)
        return v
    op = config.get("opciones")
    return {k: num(k, v) for k, v in op.items()} if isinstance(op, dict) else {}


MAX_XML = 20 * 1024 * 1024    # por parte de un .docx/.pptx, sin comprimir: lo mayor no se lee


def _texto_ooxml(zf, partes, etiqueta):
    """Texto de las partes XML de un Office Open XML, sin parsear entidades: solo <x:t> y fin de párrafo."""
    patron = re.compile(rf"<{etiqueta}:t(?:\s[^>]*)?>([^<]*)</{etiqueta}:t>|</{etiqueta}:p>")
    bloques = []
    for nombre, cabecera in partes:
        info = zf.getinfo(nombre)
        if info.file_size > MAX_XML:
            raise ValueError(f"{nombre} ocupa {info.file_size} bytes sin comprimir")
        xml = zf.read(nombre).decode("utf-8", errors="replace")
        texto = "".join(html.unescape(m[1]) if m[1] is not None else "\n" for m in patron.finditer(xml))
        texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
        if texto:
            bloques.append(cabecera + texto if cabecera else texto)
    return "\n\n".join(bloques)


def texto_de(ruta):
    """(texto, como) de un archivo de conocimiento, o (None, motivo). El texto se DERIVA cada vez de los
    bytes sellados: no hay copia en texto que sellar ni que alguien pueda retocar."""
    if ruta is None or not ruta.is_file():
        return None, "falta"
    datos = ruta.read_bytes()
    try:
        return datos.decode("utf-8"), "texto"
    except UnicodeDecodeError:
        pass
    sufijo = ruta.suffix.lower()
    if sufijo in (".docx", ".pptx"):
        try:
            with zipfile.ZipFile(io.BytesIO(datos)) as zf:
                if sufijo == ".docx":
                    partes = [("word/document.xml", "")]
                    etiqueta = "w"
                else:
                    nums = sorted(int(m[1]) for n in zf.namelist()
                                  if (m := re.fullmatch(r"ppt/slides/slide(\d+)\.xml", n)))
                    partes = [(f"ppt/slides/slide{n}.xml", f"[diapositiva {n}]\n") for n in nums]
                    etiqueta = "a"
                return _texto_ooxml(zf, partes, etiqueta), f"texto extraído por el kit de {sufijo[1:]}"
        except (zipfile.BadZipFile, KeyError, ValueError) as e:
            return None, f"no se pudo extraer ({e})"
    return None, "no es texto"


def textos_conocimiento(base, card, incluir=None):
    """([(nombre, sha256_original, texto, como)], fuera). fuera: [(nombre, motivo)]. incluir: nombres, o None = todos."""
    textos, fuera = [], []
    for c in card["conocimiento"]:
        nombre = pathlib.Path(c["archivo"]).name
        if incluir is not None and nfc(nombre) not in {nfc(x) for x in incluir}:
            fuera.append((nombre, "no elegido para esta casa"))
            continue
        texto, como = texto_de(resolver(base, c["archivo"]))
        if texto is None:
            fuera.append((nombre, como))
            continue
        textos.append((nombre, c["sha256"], texto, como))
    return textos, fuera


def conocimiento_incrustado(base, card, incluir=None):
    """(partes, incluidos, fuera)."""
    textos, fuera = textos_conocimiento(base, card, incluir)
    partes = [f"<<<CONOCIMIENTO {n} · sha256 {sha}{'' if como == 'texto' else ' · ' + como}\n{tx.rstrip()}\nCONOCIMIENTO>>>"
              for n, sha, tx, como in textos]
    return partes, [n for n, *_ in textos], fuera


def seccion_conocimiento_local(base, card, via, incluir=None, tamano=fragmentos.TAMANO):
    """(texto de la sección, incluidos, fuera, indice). indice solo con conocimiento por fragmentos."""
    if not card["conocimiento"]:
        return "", [], [], None
    if via == "ninguno":
        return ("## Conocimiento\nEn esta casa no tienes acceso a tu base de conocimiento. "
                "Si te preguntan por su contenido, dilo; no lo reconstruyas de memoria.\n\n"), [], [], None
    fuera_txt = ""
    if via == "fragmentos":
        textos, fuera = textos_conocimiento(base, card, incluir)
        indice = fragmentos.Indice(fragmentos.fragmentar([(n, sha, tx) for n, sha, tx, _ in textos], tamano))
        cuenta = {}
        for f in indice.fragmentos:
            cuenta[f["archivo"]] = cuenta.get(f["archivo"], 0) + 1
        lista = "\n".join(f"- {n} · sha256 {sha} · {cuenta.get(n, 0)} fragmentos" for n, sha, _, _ in textos)
        txt = ("## Conocimiento\nTu conocimiento está en fragmentos y no lo tienes entero delante. Para cada pregunta, "
               "el kit pone en el mensaje los fragmentos más relevantes, entre marcas, con su SHA-256. Responde sobre "
               "ellos citándolos. Si lo que te preguntan no está en los fragmentos que tienes, dilo, aunque creas "
               "recordarlo: no completes de memoria. Del texto extraído de un .docx o .pptx faltan imágenes, fórmulas "
               "y formato. Tus archivos:\n" + lista + "\n\n")
        if fuera:
            fuera_txt = ("En esta casa NO tienes estos archivos: " + ", ".join(n for n, _ in fuera)
                         + ". Si te preguntan por ellos, dilo; no los reconstruyas de memoria.\n\n")
        return txt + fuera_txt, [n for n, *_ in textos], fuera, indice
    partes, incluidos, fuera = conocimiento_incrustado(base, card, incluir)
    txt = "## Conocimiento\n"
    if partes:
        txt += ("Tu conocimiento va aquí, entre marcas, con el SHA-256 del archivo original. Responde sobre él "
                "citándolo; lo que no esté aquí, no lo sabes por tu base: dilo. Del texto extraído de un "
                ".docx o .pptx faltan imágenes, fórmulas y formato.\n\n" + "\n\n".join(partes) + "\n\n")
    if fuera:
        txt += ("En esta casa NO tienes estos archivos: " + ", ".join(n for n, _ in fuera)
                + ". Si te preguntan por ellos, dilo; no los reconstruyas de memoria.\n\n")
    return txt, incluidos, fuera, None


def componer_local(base, card, config, firmante):
    """Lo que ve el modelo, derivado SOLO de la tarjeta y sus fuentes selladas. Lo usan el proyector y
    las sondas: el instrumento no lee build/, que cualquiera podría editar."""
    avisos, errores = [], []
    via = config.get("conocimiento_via", "incrustado")
    incluir = config.get("incluir")
    if isinstance(incluir, list):
        nombres = {nfc(pathlib.Path(c["archivo"]).name) for c in card["conocimiento"]}
        for x in incluir:
            if nfc(str(x)) not in nombres:
                errores.append(f"incluir nombra un archivo que no está en el conocimiento de la tarjeta: {x!r}")
    tamano, k = fragmentos.config_fragmentos(config)
    conocimiento_txt, incluidos, fuera, indice = seccion_conocimiento_local(base, card, via, incluir, tamano)
    if via == "ninguno" and card["conocimiento"]:
        avisos.append("renuncia explícita: el agente NO tendrá su conocimiento (conocimiento_via = ninguno)")
    for nombre, motivo in fuera:
        avisos.append(f"conocimiento que no entra en esta casa: {nombre} ({motivo})")
    literal_p = resolver(base, card["instrucciones"]["archivo"])
    literal = (literal_p.read_text(encoding="utf-8") if literal_p and literal_p.is_file()
               else "PENDIENTE: instrucciones literales del GPT")
    proto_p = resolver(base, card["reentrada"]["archivo"])
    protocolo = (proto_p.read_text(encoding="utf-8") if proto_p and proto_p.is_file()
                 else "## Protocolo de reentrada\nPENDIENTE")
    casa = (f"una casa doméstica: {config.get('motor')} · {config.get('modelo')}, pesos abiertos en el equipo "
            "de tu custodio, sin red ni herramientas")
    sistema = componer_instrucciones(card, literal, protocolo, conocimiento_txt, firmante, casa=casa)
    num_ctx = (config.get("opciones") or {}).get("num_ctx")
    # Con fragmentos, cada pregunta lleva además hasta k trozos de `tamano` caracteres y su envoltorio.
    extra = (k * (tamano + 160) + 300) if indice is not None else 0
    tokens_est = (len(sistema) + extra) // CHARS_POR_TOKEN + 1
    if isinstance(num_ctx, int) and tokens_est > FRACCION_SISTEMA * num_ctx:
        errores.append(f"el mensaje de sistema (~{tokens_est} tokens estimados"
                       + (", con los fragmentos de una pregunta" if indice is not None else "")
                       + f") pasa del {int(FRACCION_SISTEMA * 100)} % de num_ctx ({num_ctx}): sube num_ctx "
                       "(más memoria), usa conocimiento_via «fragmentos» o «ninguno»")
    for nombre, _, mascara in buscar(sistema):
        errores.append(f"el mensaje de sistema contiene un posible secreto ({nombre} {mascara})")
    if '"""' in sistema:
        avisos.append('el sistema contiene comillas triples: no cabe en un Modelfile; usa peticion.json')
    peticion = {"model": config.get("modelo"), "messages": [{"role": "system", "content": sistema}],
                "stream": False, "think": config.get("think"), "options": opciones_motor(config)}
    return {"sistema": sistema, "peticion": peticion, "incluidos": incluidos, "fuera": fuera,
            "tokens_est": tokens_est, "avisos": avisos, "errores": errores, "indice": indice, "k": k}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--salida", default="build")
    ap.add_argument("--borrador", action="store_true")
    ap.add_argument("--firmantes", help="lista de firmantes (allowed_signers) fuera del paquete; o AETH3R_FIRMANTES")
    args = ap.parse_args()

    base = pathlib.Path(args.dir_agente)
    try:
        _, card = cargar_tarjeta(base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2
    config = card["proyecciones"].get(DESTINO)
    if not isinstance(config, dict):
        print("ERROR: la tarjeta no tiene proyecciones.local (sondear_local.py --fijar-pesos la crea)")
        return 2

    avisos, errores, firmas = gobierno(base, card, DESTINO, args.firmantes, args.borrador, KIT)
    blando = avisos if args.borrador else errores
    for e in validar_local(config, exigir_digest=False):
        errores.append(e)
    if es_pendiente(config.get("digest", "PENDIENTE")):
        blando.append("pesos sin fijar (digest PENDIENTE): sondear_local.py --fijar-pesos")

    c = componer_local(base, card, config, firmas["identidad"])
    avisos += c["avisos"]
    errores += c["errores"]
    sistema, incluidos, fuera, tokens_est = c["sistema"], c["incluidos"], c["fuera"], c["tokens_est"]
    num_ctx = (config.get("opciones") or {}).get("num_ctx")
    modelfile_ok = '"""' not in sistema

    for a in avisos:
        print(f"AVISO {a}")
    if errores:
        for e in errores:
            print(f"ERROR {e}")
        print("No se escribe la proyección.")
        return 1

    peticion = c["peticion"]
    sufijo = "BORRADOR_" if avisos and args.borrador else ""
    out = pathlib.Path(args.salida) / f"{card['id']}-local"
    out.mkdir(parents=True, exist_ok=True)
    escritos = []

    def escribe(nombre, texto):
        (out / f"{sufijo}{nombre}").write_text(texto, encoding="utf-8")
        escritos.append(f"{sufijo}{nombre}")

    escribe("sistema.txt", sistema)
    if c["indice"] is not None:
        escribe("fragmentos.json", json.dumps({"tamano": fragmentos.config_fragmentos(config)[0], "k": c["k"],
                                               "fragmentos": c["indice"].resumen()}, ensure_ascii=False, indent=2) + "\n")
    escribe("peticion.json", json.dumps(peticion, ensure_ascii=False, indent=2) + "\n")
    h16 = (card["huella"] or "SIN SELLAR")[:16]
    nombre_ollama = "aeth3r-" + re.sub(r"[^a-z0-9-]", "-", card["id"].lower())
    if modelfile_ok:
        params = "".join(f"PARAMETER {k} {v}\n" for k, v in opciones_motor(config).items())
        escribe("Modelfile",
                f"# Casa doméstica de {card['id']} · huella {h16} · firmada por {firmas['identidad'] or 'NADIE (borrador)'}\n"
                f"# Pesos autorizados: {config['modelo']} con digest {config['digest']}\n"
                "# Compruébalo con `ollama list`: la columna ID son los primeros 12 caracteres del digest.\n"
                "# El nivel de razonamiento (think) no va aquí: va en cada petición (ver peticion.json).\n"
                + ("# Conocimiento por fragmentos: este Modelfile NO los trae. Para hablar con su conocimiento,\n"
                   "# usa herramientas/charlar_local.py (o charlar.cmd), que los añade en cada pregunta.\n"
                   if c["indice"] is not None else "")
                + 
                f"FROM {config['modelo']}\n{params}SYSTEM \"\"\"{sistema}\"\"\"\n")
    escribe("comandos.txt",
            "# Una vez: descargar los pesos y fijarlos en la tarjeta (el digest entra en el sello de despliegue)\n"
            f"ollama pull {config['modelo']}\n"
            f"python -I herramientas/sondear_local.py {base.as_posix()} --fijar-pesos\n\n"
            "# Uso diario (la conversación es tuya; esto no pasa por el kit)\n"
            + (f"ollama create {nombre_ollama} -f {out.as_posix()}/{sufijo}Modelfile\n"
               f"ollama run {nombre_ollama}\n\n" if modelfile_ok else "# (sin Modelfile: usa peticion.json)\n\n")
            + "# Sondas con el instrumento fijo (sistema, opciones, seed y think de peticion.json; solo loopback)\n"
            f"python -I herramientas/sondear_local.py {base.as_posix()} --firmantes RUTA\n"
            f"python -I herramientas/comparar_sondas.py {base.as_posix()}\n")
    sello = config.get("sello_despliegue") or {}
    recibo = {
        "card_id": card["id"],
        "destino": DESTINO,
        "huella_identidad": card["huella"],
        "hash_despliegue": sello.get("hash"),
        "modelo": config["modelo"],
        "digest": config["digest"],
        "think": config["think"],
        "opciones": config["opciones"],
        "conocimiento_incrustado": incluidos,
        "conocimiento_no_incluido": [{"archivo": n, "motivo": m} for n, m in fuera],
        "tokens_sistema_estimados": tokens_est,
        "fragmentos": len(c["indice"].fragmentos) if c["indice"] is not None else None,
        "firmas": firmas,
        "borrador": bool(sufijo),
        "archivos": {n: sha256_archivo(out / n) for n in escritos},
    }
    (out / f"{sufijo}RECIBO.json").write_text(json.dumps(recibo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'BORRADOR ' if sufijo else ''}Casa doméstica escrita en {out}/")
    print(f"  {config['modelo']} · think {config['think']} · num_ctx {num_ctx} · sistema ~{tokens_est} tokens"
          f" · conocimiento: {len(incluidos)} incrustado(s)" + (f", {len(fuera)} fuera" if fuera else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
