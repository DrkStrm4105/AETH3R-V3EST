"""Utilidades comunes del kit GPT -> Agente (v1.3).

Perfil canónico: aeth-canon-0
  - JSON UTF-8, claves ordenadas, separadores compactos, sin escapar no-ASCII.
  - Claves solo ASCII (evita la divergencia UTF-16 / punto de código entre Python y JS).
  - Sin floats (evita 1.0 / -0.0 / exponentes). Enteros dentro de +-(2^53 - 1).
  - Claves duplicadas: error. Cadenas en NFC antes de calcular la huella.

Huella (v1.1, por exclusión): protege TODA la tarjeta salvo la lista EXCLUIDOS_DE_HUELLA.
Un campo nuevo queda protegido por defecto. Corrige el hallazgo F1 de Barb (5-dic):
en v1 nombre, rol, alias, descripción y acciones quedaban fuera.

Sello de despliegue (v1.2): segundo hash, independiente, por destino. Cubre la configuración
operativa (modelo, tools, entorno, red, vía del conocimiento) y queda atado a una huella de
identidad concreta. Corrige el hallazgo F3 de Barb (5-dic): en v1.1 tools y red podían
cambiar tras el sello sin que nada lo notara.
  identidad sellada (huella)  ≠  despliegue autorizado (hash de despliegue)  ≠  autoría (firma del custodio, v1.3)

Las fuentes (instrucciones, conocimiento, esquemas) se abren solo en lectura.
"""
import copy
import hashlib
import json
import pathlib
import unicodedata

CANON = "aeth-canon-0"
CARD_VERSION = 2
PENDIENTE = "PENDIENTE"
ENTERO_SEGURO = 2**53 - 1

# Lo único que NO entra en la huella: estado de sellado, destinos (casa, modelo, plugin),
# material de evaluación y notas de trabajo. Todo lo demás, sí.
EXCLUIDOS_DE_HUELLA = ("huella", "estado", "proyecciones", "sonda_voz", "sondas_propias", "reentrada_estado")
NOTAS_EXCLUIDAS = ("nota",)   # dentro de conocimiento[] y acciones_gpt[]


class ErrorTarjeta(Exception):
    pass


def _rechaza_float(texto):
    raise ErrorTarjeta(f"float prohibido en la tarjeta ({texto}); perfil {CANON}")


def _sin_duplicados(pares):
    obj = {}
    for k, v in pares:
        if k in obj:
            raise ErrorTarjeta(f"clave duplicada: {k!r}")
        obj[k] = v
    return obj


def comprobar_perfil(obj, ruta="$"):
    if obj is None or isinstance(obj, (bool, str)):
        return
    if isinstance(obj, float):
        raise ErrorTarjeta(f"float prohibido en {ruta}")
    if isinstance(obj, int):
        if abs(obj) > ENTERO_SEGURO:
            raise ErrorTarjeta(f"entero fuera de rango seguro en {ruta}")
        return
    if isinstance(obj, list):
        for i, x in enumerate(obj):
            comprobar_perfil(x, f"{ruta}[{i}]")
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str) or not k.isascii():
                raise ErrorTarjeta(f"clave no ASCII en {ruta}: {k!r}")
            comprobar_perfil(v, f"{ruta}.{k}")
        return
    raise ErrorTarjeta(f"tipo no admitido en {ruta}: {type(obj).__name__}")


def nfc(texto: str) -> str:
    return unicodedata.normalize("NFC", texto)


def _nfc_profundo(obj):
    if isinstance(obj, str):
        return nfc(obj)
    if isinstance(obj, list):
        return [_nfc_profundo(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _nfc_profundo(v) for k, v in obj.items()}
    return obj


def canon(obj) -> bytes:
    comprobar_perfil(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_archivo(ruta) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def es_pendiente(valor) -> bool:
    return isinstance(valor, str) and valor.startswith(PENDIENTE)


REQUERIDOS = {
    "canon": str, "card_version": int, "id": str, "nombre": str, "alias": list,
    "rol": str, "descripcion": str, "linaje": dict, "instrucciones": dict,
    "arranques": list, "conocimiento": list, "capacidades_gpt": dict,
    "acciones_gpt": list, "invariantes": list, "reentrada": dict,
    "estado": str, "proyecciones": dict,
}


def cargar_tarjeta(dir_agente):
    ruta = pathlib.Path(dir_agente) / "card.json"
    with open(ruta, encoding="utf-8") as f:
        card = json.load(f, parse_float=_rechaza_float, object_pairs_hook=_sin_duplicados)
    comprobar_perfil(card)
    for campo, tipo in REQUERIDOS.items():
        if campo not in card:
            raise ErrorTarjeta(f"falta el campo {campo!r}")
        if not isinstance(card[campo], tipo):
            raise ErrorTarjeta(f"{campo!r} debe ser {tipo.__name__}")
    if card["canon"] != CANON:
        raise ErrorTarjeta(f"perfil canónico desconocido: {card['canon']!r}")
    if card["card_version"] != CARD_VERSION:
        raise ErrorTarjeta(f"card_version {card['card_version']} no es la de este kit ({CARD_VERSION})")
    if "migrate_to_plugin" in card["linaje"]:
        raise ErrorTarjeta("linaje.migrate_to_plugin se movió en v1.1 a proyecciones.chatgpt_plugin")
    if not card["id"] or not card["id"].isascii():
        raise ErrorTarjeta("el id debe ser ASCII y no vacío")
    if "huella" not in card:
        raise ErrorTarjeta("falta el campo 'huella' (null si no está sellada)")
    return ruta, card


def guardar_tarjeta(ruta, card):
    comprobar_perfil(card)
    texto = json.dumps(card, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    pathlib.Path(ruta).write_text(texto, encoding="utf-8")


def nucleo_protegido(card):
    """Lo que cubre la huella: la tarjeta entera menos EXCLUIDOS_DE_HUELLA y las notas."""
    nucleo = {k: copy.deepcopy(v) for k, v in card.items() if k not in EXCLUIDOS_DE_HUELLA}
    for lista in ("conocimiento", "acciones_gpt"):
        for entrada in nucleo.get(lista, []):
            if isinstance(entrada, dict):
                for n in NOTAS_EXCLUIDAS:
                    entrada.pop(n, None)
    return _nfc_profundo(nucleo)


def huella(card) -> str:
    """Huella de identidad: independiente de casa, modelo y destino; cubre todo lo demás."""
    return sha256_bytes(canon({"canon": CANON, "nucleo": nucleo_protegido(card)}))


def fuentes(card):
    """(etiqueta, entrada) de cada archivo sellable. 'entrada' es el dict de la tarjeta
    que guarda archivo/esquema, sha256 y bytes."""
    yield "instrucciones", card["instrucciones"], "archivo"
    for i, c in enumerate(card["conocimiento"]):
        yield f"conocimiento[{i}]", c, "archivo"
    yield "reentrada", card["reentrada"], "archivo"
    for i, a in enumerate(card["acciones_gpt"]):
        if "esquema" in a:
            yield f"acciones_gpt[{i}]", a, "esquema"


def resolver(base, rel):
    """Ruta absoluta dentro de la carpeta del agente; None si se sale de ella."""
    base = pathlib.Path(base).resolve()
    p = (base / rel).resolve()
    return p if base in p.parents else None


def verificar_fuentes(base, card):
    """Compara cada fuente en disco con lo sellado. Devuelve (faltan, alteradas, fuera)."""
    faltan, alteradas, fuera = [], [], []
    for etiqueta, ent, campo in fuentes(card):
        rel = ent.get(campo, PENDIENTE)
        if es_pendiente(rel):
            faltan.append(f"{etiqueta}: ruta PENDIENTE")
            continue
        p = resolver(base, rel)
        if p is None:
            fuera.append(f"{etiqueta}: {rel} sale de la carpeta del agente")
            continue
        if not p.is_file():
            faltan.append(f"{etiqueta}: no existe {rel}")
            continue
        sellado = ent.get("sha256", PENDIENTE)
        if es_pendiente(sellado):
            faltan.append(f"{etiqueta}: {rel} sin sellar")
        elif sha256_archivo(p) != sellado:
            alteradas.append(f"{etiqueta}: {rel}")
    return faltan, alteradas, fuera


# Fuera del sello de despliegue: el propio sello y lo que devuelve la casa al crear el agente.
EXCLUIDOS_DE_DESPLIEGUE = ("sello_despliegue", "agent_id")


def config_despliegue(card, destino):
    proy = card["proyecciones"].get(destino)
    if not isinstance(proy, dict):
        raise ErrorTarjeta(f"la tarjeta no tiene proyecciones.{destino}")
    return _nfc_profundo({k: copy.deepcopy(v) for k, v in proy.items() if k not in EXCLUIDOS_DE_DESPLIEGUE})


def hash_despliegue(card, destino, huella_identidad):
    """Hash del despliegue: destino + configuración operativa + la huella de identidad a la que se ata."""
    return sha256_bytes(canon({"canon": CANON, "destino": destino, "huella_identidad": huella_identidad,
                               "config": config_despliegue(card, destino)}))


def comprobar_despliegue(card, destino):
    """None si el sello de despliegue vale para la tarjeta actual; si no, el motivo."""
    sello = card["proyecciones"].get(destino, {}).get("sello_despliegue")
    if not sello:
        return "SIN_SELLO"
    if sello.get("huella_identidad") != card.get("huella"):
        return (f"el sello de despliegue es de otra identidad (huella {str(sello.get('huella_identidad'))[:12]}…, "
                f"tarjeta {str(card.get('huella'))[:12]}…): re-autoriza el despliegue")
    if sello.get("hash") != hash_despliegue(card, destino, card["huella"]):
        return ("la configuración de despliegue cambió desde que se autorizó (modelo, tools, entorno, red o "
                "conocimiento_via): re-autoriza el despliegue")
    return None


# ── Firmas (v1.3) ─────────────────────────────────────────────────────────────────────────────
# F4 de Æth3RÍA (6-dic): «¿quién autoriza al autorizador?». El sello de identidad y el de despliegue
# son hashes: cualquiera con acceso de escritura puede recalcularlos (falsador ejecutado en el
# ACTA EXT-RECON VI). Desde v1.3, para proyectar hace falta además la FIRMA del custodio de la
# tarjeta sobre esos dos sellos. Ed25519 con `ssh-keygen -Y sign/verify` (OpenSSH estándar).
# La lista de firmantes (formato allowed_signers de OpenSSH) vive FUERA del paquete y la escribe
# el chief: ahí decide qué clave puede firmar qué tarjeta, con namespaces="aeth3r-kit/<ID>".
# Nada dentro del paquete puede ampliar esa lista.
import os  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

PREFIJO_FIRMA = "aeth3r-kit/"
DIR_FIRMAS = "firmas"


def espacio_firma(card) -> str:
    return PREFIJO_FIRMA + card["id"]


def acta_firma(card, tipo, destino=None) -> bytes:
    """Bytes exactos que firma el custodio. Se recalculan siempre desde la tarjeta actual:
    el archivo .acta que se deja para firmar no se lee nunca al verificar."""
    if tipo == "identidad":
        doc = {"canon": CANON, "tipo": "identidad", "id": card["id"], "huella": card["huella"]}
    elif tipo == "despliegue":
        doc = {"canon": CANON, "tipo": "despliegue", "id": card["id"], "destino": destino,
               "huella_identidad": card["huella"],
               "hash_despliegue": hash_despliegue(card, destino, card["huella"])}
    else:
        raise ValueError(f"tipo de firma desconocido: {tipo}")
    return canon(doc)


def nombre_acta(tipo, destino=None) -> str:
    return "identidad.acta" if tipo == "identidad" else f"despliegue_{destino}.acta"


def ruta_firmantes(valor, kit_raiz):
    """Ruta de la lista de firmantes, o (None, motivo). Debe existir y estar FUERA del paquete."""
    valor = valor or os.environ.get("AETH3R_FIRMANTES")
    if not valor:
        return None, "falta la lista de firmantes (--firmantes RUTA o AETH3R_FIRMANTES)"
    p = pathlib.Path(valor).expanduser().resolve()
    raiz = pathlib.Path(kit_raiz).resolve()
    if p == raiz or raiz in p.parents:
        return None, "la lista de firmantes no puede vivir dentro del paquete: la custodia el chief fuera de él"
    if not p.is_file():
        return None, f"no existe la lista de firmantes: {p}"
    return p, None


def principales(ruta_firmantes_):
    """Principales declarados en un allowed_signers (primer campo de cada línea; lista separada por comas)."""
    vistos = []
    for linea in pathlib.Path(ruta_firmantes_).read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        for p in linea.split()[0].split(","):
            if p and p not in vistos and not any(ch in p for ch in "*?!"):
                vistos.append(p)
    return vistos


def verificar_firma(base, card, tipo, destino, firmantes):
    """(principal, None) si la firma vale; (None, 'SIN_FIRMA') si no hay; (None, motivo) si no vale."""
    ssh_keygen = shutil.which("ssh-keygen")
    if not ssh_keygen:
        return None, "falta ssh-keygen (OpenSSH): sin él no se puede verificar ninguna firma"
    sig = pathlib.Path(base) / DIR_FIRMAS / (nombre_acta(tipo, destino) + ".sig")
    if not sig.is_file():
        return None, "SIN_FIRMA"
    datos = acta_firma(card, tipo, destino)
    for p in principales(firmantes):
        r = subprocess.run([ssh_keygen, "-Y", "verify", "-f", str(firmantes), "-I", p,
                            "-n", espacio_firma(card), "-s", str(sig)],
                           input=datos, capture_output=True, timeout=30)
        if r.returncode == 0:
            return p, None
    return None, (f"la firma de {tipo} no vale: no la hizo una clave autorizada para {espacio_firma(card)} "
                  "en la lista de firmantes, o firma otra huella u otra configuración")


# Firma del propio kit (v1.3, observación de Æth3RÍA al proponer F5): si alguien cambia el programa
# que verifica, puede quitar la comprobación. El chief firma el manifiesto de las herramientas, y lo
# comprueba con OpenSSH y sha256sum, sin fiarse de ningún programa del paquete (ver README).
# El proyector repite esa comprobación como alarma, pero el ancla es la comprobación externa.
MANIFIESTO_HERRAMIENTAS = "HERRAMIENTAS.sha256"
ESPACIO_HERRAMIENTAS = PREFIJO_FIRMA + "herramientas"


def contenido_manifiesto(kit) -> bytes:
    """Formato sha256sum: todas las herramientas, pruebas, lanzadores (.cmd) y la batería de sondas, en orden."""
    kit = pathlib.Path(kit)
    rutas = sorted([*kit.glob("herramientas/*.py"), *kit.glob("pruebas/*.py"), *kit.glob("*.cmd"),
                    kit / "sondas" / "sondas.json"])
    return "".join(f"{sha256_archivo(p)}  {p.relative_to(kit).as_posix()}\n" for p in rutas if p.is_file()).encode()


def verificar_herramientas(kit, firmantes):
    """(principal, None) si el manifiesto firmado coincide con las herramientas en disco; si no, (None, motivo)."""
    kit = pathlib.Path(kit)
    sig = kit / (MANIFIESTO_HERRAMIENTAS + ".sig")
    if not sig.is_file():
        return None, "SIN_FIRMA"
    ssh_keygen = shutil.which("ssh-keygen")
    if not ssh_keygen:
        return None, "falta ssh-keygen (OpenSSH): sin él no se puede verificar ninguna firma"
    datos = contenido_manifiesto(kit)
    for p in principales(firmantes):
        r = subprocess.run([ssh_keygen, "-Y", "verify", "-f", str(firmantes), "-I", p, "-n", ESPACIO_HERRAMIENTAS,
                            "-s", str(sig)], input=datos, capture_output=True, timeout=30)
        if r.returncode == 0:
            return p, None
    return None, ("las herramientas del kit no son las que firmó el chief (o la firma no es de una clave "
                  f"autorizada para {ESPACIO_HERRAMIENTAS}): no te fíes de este paquete")


# ── Gobierno común a todas las proyecciones (v1.4) ─────────────────────────────────────────────
# Lo mismo que exigía proyectar_openai.py, sacado aquí para que la casa doméstica (local) pase
# exactamente por las mismas puertas: sello de identidad, sello de despliegue y firmas.
def gobierno(base, card, destino, firmantes_arg, borrador, kit):
    """Devuelve (avisos, errores, firmas). En borrador, lo que falta es aviso; lo que no cuadra, error."""
    avisos, errores = [], []
    blando = avisos if borrador else errores

    # 1. Integridad de fuentes: alteración o salida de carpeta = error siempre.
    faltan, alteradas, fuera = verificar_fuentes(base, card)
    errores += [f"fuente alterada desde el sello: {x}" for x in alteradas]
    errores += [f"ruta fuera de la carpeta: {x}" for x in fuera]
    blando += [f"fuente pendiente: {x}" for x in faltan]

    # 2. Integridad de la tarjeta: la huella sellada debe salir de la tarjeta actual.
    if card["estado"] != "SELLADA" or not card["huella"]:
        blando.append("tarjeta sin sellar (ejecuta sellar.py --escribir)")
    else:
        calculada = huella(card)
        if calculada != card["huella"]:
            errores.append(f"la tarjeta cambió desde el sello (sellada {card['huella'][:12]}…, "
                           f"calculada {calculada[:12]}…): vuelve a sellar con autorización del chief")

    # 2b. Despliegue autorizado (v1.2): segundo sello, atado a esta identidad.
    motivo = comprobar_despliegue(card, destino)
    if motivo == "SIN_SELLO":
        blando.append(f"despliegue sin autorizar (ejecuta autorizar_despliegue.py --destino {destino} --escribir)")
    elif motivo:
        errores.append(motivo)

    # 2c. Firmas del custodio (v1.3, F4): quién autorizó la identidad y el despliegue.
    firmas = {"herramientas": None, "identidad": None, "despliegue": None}
    sellos_ok = (card["estado"] == "SELLADA" and card["huella"] and huella(card) == card["huella"]
                 and comprobar_despliegue(card, destino) is None)
    firmantes, motivo_f = ruta_firmantes(firmantes_arg, kit)
    if motivo_f:
        (errores if firmantes_arg else blando).append(motivo_f)
    else:
        # Alarma, no ancla: el ancla es la comprobación externa del manifiesto (README, «Firmas»).
        quien_h, motivo_h = verificar_herramientas(kit, firmantes)
        firmas["herramientas"] = quien_h
        if motivo_h == "SIN_FIRMA":
            blando.append("las herramientas del kit no están firmadas por el chief (firmas.py herramientas)")
        elif motivo_h:
            errores.append(motivo_h)
    if not motivo_f and sellos_ok:
        for tipo, dest in (("identidad", None), ("despliegue", destino)):
            quien, motivo = verificar_firma(base, card, tipo, dest, firmantes)
            if quien:
                firmas[tipo] = quien
            elif motivo == "SIN_FIRMA":
                blando.append(f"{tipo} sin firmar por su custodio (firmas.py preparar --destino {destino} "
                              "y ssh-keygen -Y sign)")
            else:
                errores.append(motivo)
    if not borrador and not all(firmas.values()) and not errores:
        errores.append("faltan las firmas del custodio")
    return avisos, errores, firmas
