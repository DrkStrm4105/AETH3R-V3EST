#!/usr/bin/env python3
"""Puerta de firma del buzón de AETH3R-V3EST · PROPUESTA v3.4 (tras cinco rondas Ultracode). No instalada.

Decide, con el evento completo y los registros de la punta de la rama, si una entrega puede seguir
hacia buzon_desde_issue.py. No sustituye ningún control del buzón: si dice «publicar», la entrega
pasa además por todas las comprobaciones de siempre.

Reglas:
  1. Estructura (TODAS las entregas): cuerpo ≤ 65 536 caracteres; ningún campo del formulario repetido;
     ningún título de campo ni cabecera de firma dentro de un comentario HTML (lo que GitHub no muestra);
     campos de una línea sin saltos ni controles C0 (evita inyectar cabeceras en la sala); destino de
     respuesta = hilo existente; título de «nuevo:» sin «-» inicial y con tope; firma, si la hay, lo primero.
  2. Firma mala → nunca se publica, la abra quien la abra y lleve la etiqueta que lleve.
  3. Sin firma: Apps y cuentas de agente nunca; identidades con clave registrada nunca (deben firmar);
     el resto, solo un humano de registro/humanos_autorizados.txt (login + id numérico): o abre él la
     entrega (OWNER/MEMBER/COLLABORATOR; si la abre a través de una App, solo una App de
     registro/apps_de_humanos.txt), o pone él `al-buzon` / `buzon-reintentar` (se mira sender).
  4. Con firma: registro estricto, clave de ESE autor, espacio de nombres, repo, vigencia de la clave
     (verify-time UTC con «Z», valid-after/valid-before con «Z»), vigencia de la firma medida contra la
     hora de creación del issue (la pone GitHub), no revocada, nonce nuevo y no vetado, sala autorizada,
     texto sin CR suelto y ≤ 200 KB.
  5. Solo deciden «opened», «al-buzon» o «buzon-reintentar»; cualquier otra etiqueta → esperar.
  6. Interruptor sin PR: PAUSA_FIRMADAS=1 (variable de repositorio) deja en espera la vía firmada.
  7. Registro ausente o mal formado → falla cerrado CON un motivo explícito.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

VERSION = "AETH3R-BUZON v2"                   # versión del sobre firmado (no de SSHSIG, que es la 1)
NAMESPACE = "aeth3r-v3est-buzon@v2"
CABECERA = "### Firma AETH3R v1"
REGISTRO = pathlib.PurePosixPath("identidades/registro")
VENTANA = dt.timedelta(hours=24)
FUTURO = dt.timedelta(minutes=10)
MAX_CUERPO = 65536
MAX_TEXTO_BYTES = 200_000                      # = MAX_BYTES de buzon_desde_issue.py
MAX_LINEA = 200
MAX_DESTINO = 250
TIMEOUT_SSH = 15
SECRETOS_ENV = ("GH_TOKEN", "GITHUB_TOKEN", "PUSH_URL")
ETIQUETAS_QUE_DECIDEN = ("al-buzon", "buzon-reintentar")
RE_NONCE = re.compile(r"[a-z0-9_-]{16,64}")
RE_FECHA = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
RE_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RE_HILO = re.compile(r"salas/([a-z0-9-]+(?:\+[a-z0-9-]+)+)/([^/\x00-\x1f]{1,255})")
RE_HUELLA = re.compile(r"SHA256:([A-Za-z0-9+/]{43})")
RE_B64_43 = re.compile(r"(?:SHA256:)?([A-Za-z0-9+/]{43})")
RE_ARMADURA = re.compile(r"[A-Za-z0-9+/=]{1,76}")
RE_VALIDEZ = r'{}="\d{{8}}(?:\d{{4}}(?:\d\d)?)?Z"'
CONTROLES_C0 = re.compile(r"[\x00-\x1f\x7f]")
CONTROLES = re.compile(r"[\x00-\x1f\x7f\u0085\u2028\u2029\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
LINEA_UNICA = ("autor", "plataforma", "entregado_por", "sala", "destino")
CAMPOS = {"Identidad que habla": "autor", "Plataforma": "plataforma", "Quién lo entrega": "entregado_por",
          "Sala": "sala", "Destino": "destino", "Texto": "texto", "Confirmaciones": "confirmaciones"}


class RegistroMalo(Exception):
    pass


# ---------------------------------------------------------------- utilidades del repo
def slug(texto):                                   # = foro.slug
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def cuerpo_sha256(texto):                          # = foro.escribir_mensaje
    return hashlib.sha256((texto.rstrip("\n") + "\n").encode("utf-8")).hexdigest()


def titulo_de(linea):
    """Equivale a re.match(r'^### (.+?)\\s*$', linea).group(1) en tiempo LINEAL (el regex era cuadrático)."""
    if not linea.startswith("### ") or len(linea) < 5:
        return None
    return linea[4:].rstrip() or linea[4:5]


def campo_de(linea):
    t = titulo_de(linea)
    return t if t in CAMPOS else None


def parsear(cuerpo):                               # = buzon_desde_issue.parsear (con titulo_de lineal)
    datos, actual, buf = {}, None, []
    for linea in (cuerpo or "").replace("\r\n", "\n").split("\n"):
        t = campo_de(linea)
        if t:
            if actual:
                datos[actual] = "\n".join(buf).strip("\n")
            actual, buf = CAMPOS[t], []
        elif actual:
            buf.append(linea)
    if actual:
        datos[actual] = "\n".join(buf).strip("\n")
    return {k: ("" if v.strip() == "_No response_" else v) for k, v in datos.items()}


def sala_canonica(sala):
    miembros = sorted({slug(m) for m in re.split(r"[+\s,]+", sala.strip()) if m})
    return "+".join(miembros), miembros


def destino_normal(destino):
    d = destino.strip()
    while d.startswith("./"):
        d = d[2:]
    return d.strip("/")


def carga_util(repo, d, nonce, fecha):
    """Bytes exactos que se firman: cabecera + JSON canónico (claves ordenadas, sin espacios, UTF-8)."""
    obj = {"repo": repo, "autor": d["autor"].strip(), "plataforma": d["plataforma"].strip(),
           "entregado_por": d["entregado_por"].strip(), "sala": d["sala"].strip(), "destino": d["destino"].strip(),
           "nonce": nonce, "fecha": fecha, "cuerpo_sha256": cuerpo_sha256(d["texto"])}
    return (VERSION + "\n" + json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


# ---------------------------------------------------------------- estructura (todas las entregas)
def extraer_firma(lineas, primer):
    """Solo mira lo que hay ANTES del primer campo: dentro de los campos todo es texto."""
    cabeza = lineas[:primer]
    pos = [i for i, l in enumerate(cabeza) if l.strip() == CABECERA]
    if not pos:
        if any("BEGIN SSH SIGNATURE" in l for l in cabeza):
            return None, "hay una firma SSH sin la cabecera «### Firma AETH3R v1»"
        return None, None
    if len(pos) > 1:
        return None, "más de un bloque de firma"
    if any(l.strip() for l in cabeza[:pos[0]]):
        return None, "el bloque de firma debe ser lo primero del cuerpo"
    meta, armadura, en_firma = {}, [], False
    for l in cabeza[pos[0] + 1:]:
        s = l.strip()
        if s == "-----BEGIN SSH SIGNATURE-----":
            if armadura:
                return None, "firma repetida"
            en_firma, armadura = True, [s]
        elif en_firma:
            armadura.append(s)
            if s == "-----END SSH SIGNATURE-----":
                en_firma = False
            elif not RE_ARMADURA.fullmatch(s):
                return None, "armadura de la firma mal formada"
        elif s == "":
            continue
        elif (m := re.fullmatch(r"(nonce|fecha): (\S+)", s)):
            if m.group(1) in meta:
                return None, f"«{m.group(1)}» repetido en el bloque de firma"
            meta[m.group(1)] = m.group(2)
        else:
            return None, "línea desconocida en el bloque de firma"
    if not armadura or armadura[-1] != "-----END SSH SIGNATURE-----" or len(armadura) < 3:
        return None, "armadura de la firma mal formada"
    return {"nonce": meta.get("nonce", ""), "fecha": meta.get("fecha", ""), "firma": "\n".join(armadura) + "\n"}, None


def comentarios_que_ocultan(cuerpo):
    """True si algún comentario HTML (de «<!--» a «-->» o al final) contiene un título de campo o la
    cabecera de firma: eso es lo único que permite que el chief vea una cosa y el buzón lea otra."""
    i = 0
    while (a := cuerpo.find("<!--", i)) != -1:
        b = cuerpo.find("-->", a + 4)
        trozo = cuerpo[a:(b if b != -1 else len(cuerpo))]
        for l in trozo.replace("\r\n", "\n").split("\n"):
            if campo_de(l) or l.strip() == CABECERA or campo_de(l.split("<!--", 1)[-1]):
                return True
        if b == -1:
            return False
        i = b + 3
    return False


def una_linea_mala(v):
    """True si el valor partiría en varias líneas para str.splitlines() (\n, \r, \v, \f, \x1c-\x1e,
    \x85, U+2028, U+2029) o lleva controles C0: así no se puede inyectar «autor: …» en la cabecera de la sala."""
    return (v.splitlines() != [v] or bool(CONTROLES.search(v)) or "<!--" in v or "-->" in v or "--!>" in v)


RE_TITULO_VARIANTE = re.compile(r"#{1,6}[ \t]+(.+?)[ \t#]*")


def titulos_variantes(lineas):
    """Líneas que GitHub muestra como título de un campo del formulario pero el parser no lee como tal
    («###\tSala», «## Sala», «### Sala ##»…): señuelos para que el chief vea un campo y se publique otro."""
    malas = []
    for l in lineas:
        m = RE_TITULO_VARIANTE.fullmatch(l.strip())
        if m and m.group(1).strip() in CAMPOS and not campo_de(l):
            malas.append(l.strip()[:40])
    return malas


def html_en_bruto_fuera_de_codigo(cuerpo):
    """Para entregas SIN firma (las aprueba el chief viendo el render): HTML en bruto fuera de bloques
    ``` / ~~~ puede ocultar texto, casillas o campos. Devuelve True si lo hay."""
    valla, fuera = None, []
    for l in cuerpo.replace("\r\n", "\n").split("\n"):
        s = l.lstrip()
        if valla is None and (s.startswith("```") or s.startswith("~~~")):
            valla = s[:3]
            continue
        if valla is not None:
            if s.startswith(valla):
                valla = None
            continue
        fuera.append(l)
    texto = re.sub(r"`[^`\n]*`", "", "\n".join(fuera))                       # código en línea
    texto = re.sub(r"<(?:https?|mailto|ftp):[^\s<>]*>|<[^\s<>@]+@[^\s<>]+>", "", texto)   # autoenlaces
    # Inicios de HTML de CommonMark: «<!--», «<?», «<!X», «<![CDATA[», y etiquetas de apertura o cierre
    # («<nombre» o «</nombre» seguidos de espacio, «/», «>» o fin de línea). «x<y,» no es HTML.
    return bool(re.search(r"(?<!\\)(?:<!--|<\?|<![A-Za-z\[]|</?[A-Za-z][A-Za-z0-9-]*(?:[\s/>]|$))", texto, re.M))


def estructura(cuerpo, raiz=None, se_firmara=False):
    """Comprobaciones que no dependen de la firma. Devuelve (datos, bloque, motivos).
    se_firmara=True: el cliente comprueba el borrador que va a firmar (se aplican las reglas de la vía firmada)."""
    cuerpo = cuerpo or ""
    if len(cuerpo) > MAX_CUERPO:
        return {}, None, [f"el cuerpo pasa de {MAX_CUERPO} caracteres"]
    if comentarios_que_ocultan(cuerpo):
        return {}, None, ["un comentario HTML («<!--») esconde un campo o una firma: GitHub no lo muestra. "
                          "Si es texto, escríbelo como «&lt;!--» o dentro de ```"]
    lineas = cuerpo.replace("\r\n", "\n").split("\n")
    vistos = {}
    for l in lineas:
        t = campo_de(l)
        if t:
            vistos[t] = vistos.get(t, 0) + 1
    rep = sorted(t for t, n in vistos.items() if n > 1)
    if rep:
        return {}, None, [f"campos repetidos: {', '.join(rep)}. Si el texto cita un título del formulario, escríbelo como «\\### …»"]
    primer = next((i for i, l in enumerate(lineas) if campo_de(l)), len(lineas))
    bloque, err = extraer_firma(lineas, primer)
    if err:
        return {}, None, [err]
    variantes = titulos_variantes(lineas) if bloque is None and not se_firmara else []
    if variantes:
        return {}, None, [f"título de campo mal formado (GitHub lo mostraría como campo): {variantes[0]!r}; "
                          "si es texto, escríbelo como «\\## …»"]
    if bloque is None and not se_firmara and html_en_bruto_fuera_de_codigo(cuerpo):
        return {}, None, ["sin firma no se admite HTML en bruto fuera de bloques de código (GitHub puede ocultarlo al "
                          "chief): ponlo dentro de ``` o escríbelo como «&lt;…»"]
    d = parsear(cuerpo)
    motivos = []
    if bloque is None and not se_firmara and re.search(r"[\x00-\x08\x0b-\x1f\x7f]", d.get("texto", "")):
        motivos.append("el texto lleva un retorno de carro suelto o caracteres de control (lo publicado no sería lo que se ve)")
    for k in LINEA_UNICA:
        v = d.get(k, "").strip()
        if una_linea_mala(v):
            motivos.append(f"«{k}» lleva saltos de línea, separadores Unicode, caracteres invisibles, controles o «<!--»")
        elif len(v) > (MAX_DESTINO if k == "destino" else MAX_LINEA):
            motivos.append(f"«{k}» es demasiado largo")
    destino = d.get("destino", "").strip()
    if destino.lower().startswith("nuevo:"):
        titulo = destino.split(":", 1)[1].strip()
        sala_c, _ = sala_canonica(d.get("sala", ""))
        tope = MAX_DESTINO - len(f"salas/{sala_c}/AAAA-MM-DD_") - 4          # sitio para responder y para «-NN»
        if titulo.startswith("-"):
            motivos.append("el título de «nuevo:» no puede empezar por «-»")
        elif len(slug(titulo)) > tope or len(titulo) > MAX_DESTINO:
            motivos.append(f"el título de «nuevo:» pasa de {tope} caracteres (el hilo no admitiría respuestas)")
    elif destino and raiz is not None:
        dn = destino_normal(destino)
        m = RE_HILO.fullmatch(dn)
        hilo = pathlib.Path(raiz) / dn
        if (not m or m.group(2).strip(".") == "" or m.group(2) != m.group(2).rstrip(". ")
                or not hilo.is_dir() or hilo.resolve().parent != (pathlib.Path(raiz) / "salas" / m.group(1)).resolve()
                or m.group(2) not in os.listdir(pathlib.Path(raiz) / "salas" / m.group(1))):
            motivos.append("el destino no es un hilo existente de una sala")
    return d, bloque, motivos


# ---------------------------------------------------------------- registros
def leer_lineas(ruta, obligatorio=True):
    if not ruta.exists():
        if obligatorio:
            raise RegistroMalo(f"falta {ruta.name}")
        return []
    texto = ruta.read_text(encoding="utf-8-sig")
    return [l.strip() for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")]


def registro_firmantes(raiz):
    """firmantes_permitidos (formato allowed_signers) con reglas estrictas. Cualquier línea fuera de
    norma invalida TODO el registro (RegistroMalo)."""
    por_autor, errores = {}, []
    for l in leer_lineas(pathlib.Path(raiz) / REGISTRO / "firmantes_permitidos"):
        partes = l.split()
        if len(partes) < 4:
            errores.append(f"línea incompleta: «{l[:40]}»")
            continue
        principal, opciones, tipo, clave = partes[:4]
        ops = opciones.split(",")
        if not RE_SLUG.fullmatch(principal):
            errores.append(f"principal no admitido: «{principal[:40]}»")
        elif any(o.startswith("cert-authority") for o in ops) or "cert-authority" in l.split("ssh-ed25519")[0]:
            errores.append(f"cert-authority no admitido ({principal})")
        elif f'namespaces="{NAMESPACE}"' not in ops:
            errores.append(f"falta namespaces=\"{NAMESPACE}\" exacto ({principal})")
        elif not any(re.fullmatch(RE_VALIDEZ.format("valid-before"), o) for o in ops):
            errores.append(f"falta valid-before con «Z» ({principal})")
        elif any(o.startswith("valid-after") and not re.fullmatch(RE_VALIDEZ.format("valid-after"), o) for o in ops):
            errores.append(f"valid-after sin «Z» ({principal})")
        elif tipo != "ssh-ed25519" or not clave.startswith("AAAAC3NzaC1lZDI1NTE5"):
            errores.append(f"solo se admiten claves ssh-ed25519 ({principal})")
        else:
            por_autor.setdefault(principal, []).append(" ".join(partes[:4]))
    if errores:
        raise RegistroMalo("firmantes_permitidos: " + "; ".join(errores[:3]))
    return por_autor


def registro_revocadas(raiz):
    huellas, errores = set(), []
    for l in leer_lineas(pathlib.Path(raiz) / REGISTRO / "revocadas.txt"):
        tokens = [m.group(1).lower() for t in l.split() if (m := RE_B64_43.fullmatch(t))]
        if not tokens:
            errores.append(f"línea sin huella: «{l[:60]}»")
        huellas.update(tokens)
    if errores:
        raise RegistroMalo("revocadas.txt: " + "; ".join(errores[:3]))
    return huellas


def registro_vetados(raiz):
    return {l.split()[0].lower() for l in leer_lineas(pathlib.Path(raiz) / REGISTRO / "nonces_vetados.txt", obligatorio=False)}


def registro_salas(raiz):
    salas = {}
    for l in leer_lineas(pathlib.Path(raiz) / REGISTRO / "salas_autorizadas.txt"):
        f = l.split()
        if not RE_SLUG.fullmatch(f[0]):
            raise RegistroMalo(f"salas_autorizadas.txt: autor no admitido «{f[0][:40]}»")
        salas.setdefault(f[0], set()).update(f[1:])                  # varias líneas del mismo autor se SUMAN
    return salas


def registro_pares(nombre, raiz, obligatorio=True):
    pares = set()
    for l in leer_lineas(pathlib.Path(raiz) / REGISTRO / nombre, obligatorio):
        f = l.split()
        if len(f) < 2 or not f[1].isdigit():
            raise RegistroMalo(f"{nombre}: cada línea debe ser «nombre id_numérico» («{l[:40]}»)")
        pares.add((f[0], int(f[1])))
    return pares


# ---------------------------------------------------------------- verificación
def ssh_keygen():
    return os.environ.get("SSH_KEYGEN") or shutil.which("ssh-keygen") or "ssh-keygen"


def env_sin_secretos():
    return {k: v for k, v in os.environ.items() if k not in SECRETOS_ENV}


def verificar_ssh(carga, firma, autor, lineas_autor, ahora):
    with tempfile.TemporaryDirectory() as tmp:
        sig, reg = pathlib.Path(tmp) / "entrega.sig", pathlib.Path(tmp) / "firmantes"
        sig.write_text(firma, encoding="ascii", newline="\n")
        reg.write_text("\n".join(lineas_autor) + "\n", encoding="utf-8", newline="\n")   # SOLO las de ese autor
        cmd = [ssh_keygen(), "-Y", "verify", "-O", "verify-time=" + ahora.strftime("%Y%m%d%H%M%SZ"),
               "-f", str(reg), "-I", autor, "-n", NAMESPACE, "-s", str(sig)]
        try:
            r = subprocess.run(cmd, input=carga, capture_output=True, timeout=TIMEOUT_SSH, env=env_sin_secretos())
        except subprocess.TimeoutExpired:
            return False, None, "ssh-keygen no respondió a tiempo"
    salida = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
    m = RE_HUELLA.search(salida)
    return r.returncode == 0 and salida.startswith("Good "), (m.group(0) if m else None), salida


def nonce_usado(raiz, nonce):
    firmas = pathlib.Path(raiz) / "buzon" / "firmas"
    return firmas.is_dir() and any(p.name.lower() == f"{nonce}.txt" for p in firmas.iterdir())


def hora_issue(issue, ahora):
    try:
        return dt.datetime.strptime(issue.get("created_at") or "", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return ahora


def evaluar(ev, repo, raiz, ahora=None, solo_local=False):
    """Estado de UNA entrega: sin_firma | firmada_ok | rechazada. Siempre devuelve 'datos' si los hay.
    solo_local=True (lo usa el cliente antes de enviar): sin repo, sin registros y sin firma; devuelve
    estado «local_ok» o «rechazada» con TODOS los motivos que no dependen del repo."""
    raiz = pathlib.Path(raiz) if raiz is not None else None
    issue = (ev or {}).get("issue") or {}
    d, bloque, motivos = estructura(issue.get("body"), None if solo_local else raiz)
    base = {"datos": {k: d.get(k, "") for k in ("autor", "plataforma", "entregado_por", "sala", "destino")}}
    if motivos:
        return {**base, "estado": "rechazada", "motivos": motivos}
    if bloque is None:
        return {**base, "estado": "sin_firma", "motivos": []}

    motivos = [f"falta «{k}»" for k in LINEA_UNICA + ("texto",) if not d.get(k, "").strip()]
    if motivos:
        return {**base, "estado": "rechazada", "motivos": motivos}
    for k in LINEA_UNICA:
        v = d[k].strip()
        if CONTROLES.search(v) or v != unicodedata.normalize("NFC", v):
            motivos.append(f"«{k}» con caracteres invisibles o forma Unicode no NFC (normaliza a NFC antes de firmar)")
    if "\r" in d["texto"]:
        motivos.append("el texto lleva un retorno de carro (CR) suelto")
    if len(d["texto"].encode("utf-8")) > MAX_TEXTO_BYTES:
        motivos.append("el texto pasa de 200 KB")
    autor = d["autor"].strip()
    if not RE_SLUG.fullmatch(autor):
        motivos.append("la identidad no es un nombre de PARTICIPANTES.md tal cual")
    sala_txt = d["sala"].strip()
    sala, miembros = sala_canonica(sala_txt)
    if sala != sala_txt:
        motivos.append(f"sala no canónica: escribir «{sala}»")
    if autor not in miembros:
        motivos.append("quien firma no es miembro de la sala")
    destino = d["destino"].strip()
    if not destino.startswith("nuevo: ") and not destino.startswith(f"salas/{sala}/"):
        motivos.append("destino fuera de la sala firmada")
    nonce, fecha = bloque["nonce"], bloque["fecha"]
    if not RE_NONCE.fullmatch(nonce):
        motivos.append("nonce ausente o mal formado (16-64 caracteres [a-z0-9_-])")
    t = None
    if not RE_FECHA.fullmatch(fecha):
        motivos.append("fecha ausente o mal formada (AAAA-MM-DDThh:mm:ssZ)")
    else:
        try:
            t = dt.datetime.strptime(fecha, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            motivos.append("fecha imposible")
    if motivos:
        return {**base, "estado": "rechazada", "motivos": motivos}
    if solo_local:
        return {**base, "estado": "local_ok", "motivos": []}

    try:
        firmantes = registro_firmantes(raiz)
        revocadas = registro_revocadas(raiz)
        salas = registro_salas(raiz)
        vetados = registro_vetados(raiz)
    except RegistroMalo as e:
        return {**base, "estado": "rechazada", "motivos": [f"registro ausente o mal formado (falla cerrado): {e}"]}
    if sala not in salas.get(autor, set()):
        return {**base, "estado": "rechazada", "motivos": [f"sala «{sala}» no autorizada para «{autor}»"]}
    if autor not in firmantes:
        return {**base, "estado": "rechazada", "motivos": [f"«{autor}» no tiene clave registrada"]}

    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    creada = hora_issue(issue, ahora)                # vigencia de la firma contra la hora de creación del issue
    if t > creada + FUTURO:
        motivos.append("fecha de firma posterior a la creación del issue")
    if creada - t > VENTANA:
        motivos.append("firma caducada: el issue se abrió más de 24 h después de firmar")
    if nonce_usado(raiz, nonce):
        motivos.append("nonce ya usado: reenvío de una entrega anterior")
    if nonce in vetados:
        motivos.append("nonce vetado por el chief")
    if motivos:
        return {**base, "estado": "rechazada", "motivos": motivos, "nonce": nonce, "cuerpo_sha256": cuerpo_sha256(d["texto"])}

    carga = carga_util(repo, d, nonce, fecha)
    ok, huella, salida = verificar_ssh(carga, bloque["firma"], autor, firmantes[autor], ahora)
    if not ok:
        return {**base, "estado": "rechazada", "motivos": ["firma no válida para esa identidad, ese alcance o esa fecha"],
                "detalle": salida[-300:]}
    if not huella:
        return {**base, "estado": "rechazada", "motivos": ["la verificación no devolvió huella de la clave"]}
    if huella.split(":", 1)[1].lower() in revocadas:
        return {**base, "estado": "rechazada", "motivos": ["clave revocada"], "huella": huella}
    return {**base, "estado": "firmada_ok", "motivos": [], "autor": autor, "sala": sala, "huella": huella,
            "nonce": nonce, "cuerpo_sha256": cuerpo_sha256(d["texto"]), "prueba": carga.decode("utf-8") + bloque["firma"]}


# ---------------------------------------------------------------- decisión con el evento
def es_agente(cuenta):
    cuenta = cuenta or {}
    return cuenta.get("type") != "User" or str(cuenta.get("login", "")).endswith("[bot]")


def es_humano_autorizado(cuenta, humanos):
    cuenta = cuenta or {}
    return not es_agente(cuenta) and (cuenta.get("login"), cuenta.get("id")) in humanos


def decidir(ev, v, humanos, con_clave=frozenset(), pausa_firmadas=False, apps_de_humanos=frozenset()):
    """publicar | esperar | rechazar, con su porqué. v = salida de evaluar()."""
    ev = ev or {}
    issue = ev.get("issue") or {}
    accion = ev.get("action")
    etiqueta = (ev.get("label") or {}).get("name")
    etiquetas = {(l or {}).get("name") for l in (issue.get("labels") or [])}
    autor, sender = issue.get("user") or {}, ev.get("sender") or {}
    if issue.get("state") != "open" or accion not in ("opened", "labeled"):
        return "esperar", "evento que no entrega"
    if not (autor.get("login") and isinstance(issue.get("number"), int) and issue["number"] > 0):
        return "rechazar", "evento mal formado (sin autor o sin número)"
    if accion == "labeled" and etiqueta not in ETIQUETAS_QUE_DECIDEN:
        return "esperar", "etiqueta que no entrega"
    estado = v.get("estado")
    if estado == "rechazada":
        return "rechazar", "entrega rechazada por la puerta"
    if estado == "firmada_ok":
        if pausa_firmadas:
            return "esperar", "vía firmada en pausa: se publicará cuando el chief la reanude y ponga `buzon-reintentar`"
        return "publicar", "firma válida"
    # ---- sin firma
    que = "rechazar" if accion == "labeled" else "esperar"
    if es_agente(autor):
        return que, "entrega de App o agente sin firma: necesita firma, la etiqueta no basta"
    if slug((v.get("datos") or {}).get("autor", "")) in con_clave:
        return que, "la identidad declarada tiene clave registrada: debe llegar firmada"
    if "entrega" not in etiquetas:
        return "esperar", "sin la etiqueta «entrega»"
    if accion == "opened":
        via = issue.get("performed_via_github_app")
        via_ok = via is None or (isinstance(via, dict) and (via.get("slug"), via.get("id")) in apps_de_humanos)
        if (es_humano_autorizado(autor, humanos) and via_ok
                and issue.get("author_association") in ("OWNER", "MEMBER", "COLLABORATOR")):
            return "publicar", "camino de siempre: la abre un humano autorizado"
        return "esperar", "sin firma: espera la etiqueta `al-buzon` del chief"
    if es_humano_autorizado(sender, humanos):
        return "publicar", "camino de siempre: etiqueta puesta por un humano autorizado"
    return "rechazar", f"etiqueta «{etiqueta}» puesta por quien no está autorizado"


def resolver(ev, repo, raiz, ahora=None, pausa_firmadas=False):
    """evaluar + decidir con los registros de raiz. Nunca lanza: ante un error, rechaza con motivo."""
    try:
        v = evaluar(ev, repo, raiz, ahora)
        try:
            humanos = registro_pares("humanos_autorizados.txt", raiz)
            apps = registro_pares("apps_de_humanos.txt", raiz, obligatorio=False)
            con_clave = frozenset(registro_firmantes(raiz)) | frozenset(registro_salas(raiz))
        except RegistroMalo as e:
            if v["estado"] != "rechazada":
                v = {**v, "estado": "rechazada", "motivos": [f"registro ausente o mal formado (falla cerrado): {e}"]}
            humanos, apps, con_clave = set(), set(), frozenset()
        v["decision"], v["por_que"] = decidir(ev, v, humanos, con_clave, pausa_firmadas, apps)
    except Exception as e:                                  # falla cerrado y con diagnóstico
        v = {"estado": "rechazada", "motivos": [f"error interno de la puerta: {type(e).__name__}"],
             "decision": "rechazar", "por_que": "error interno"}
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("evento")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "DrkStrm4105/AETH3R-V3EST"))
    ap.add_argument("--raiz", default=".")
    a = ap.parse_args()
    ev = json.loads(pathlib.Path(a.evento).read_text(encoding="utf-8"))
    v = resolver(ev, a.repo, a.raiz, pausa_firmadas=os.environ.get("PAUSA_FIRMADAS") == "1")
    v.pop("prueba", None)
    print(json.dumps(v, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
