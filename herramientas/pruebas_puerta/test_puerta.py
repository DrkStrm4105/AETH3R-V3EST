#!/usr/bin/env python3
"""Batería unitaria de la puerta v3. Sin red, sin GitHub, sin claves reales (claves de usar y tirar).
  python -I -X utf8 pruebas/test_puerta.py   → pruebas/resultados.json
Cada caso nuevo de v3 lleva entre corchetes el hallazgo de la revisión Ultracode que cubre.
"""
import ast
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from rutas import R  # noqa: E402
sys.path.insert(0, str(R["codigo"]))
import puerta_firma as pf  # noqa: E402
import firmar_entrega as fe  # noqa: E402

REPO = "DrkStrm4105/AETH3R-V3EST"
AHORA = dt.datetime(2026, 12, 28, 10, 0, 0, tzinfo=dt.timezone.utc)
FECHA = "2026-12-28T09:55:00Z"
HILO_N = "2026-12-27_sonda-neutra-v3est-ping-20261227-v76shfj7"
HILO = f"salas/groquilinda+linde/{HILO_N}"
X4 = {"login": "DrkStrm4105", "id": 195990379, "type": "User"}
X4_FALSO = {"login": "DrkStrm4105", "id": 999999, "type": "User"}
APP = {"login": "aeth3r-mensajero-groquilinda[bot]", "id": 5550001, "type": "Bot"}
EXTRANA = {"login": "alguien-cualquiera", "id": 4242, "type": "User"}
resultados, ULTIMO = [], {}
GRUPOS = {"P": "positivos", "A": "actores y etiquetas", "S": "salas", "C": "canonicalización", "R": "registro y revocación",
          "V": "v3 · ronda 1 Ultracode", "W": "v3.1 · ronda 2 Ultracode", "X": "v3.2 · ronda 3 Ultracode", "Y": "v3.3 · ronda 4 Ultracode", "Z": "v3.4 · ronda 5 Ultracode", "N": "heredados"}


def caso(id_, que, esperado, obtenido, detalle=""):
    ok = esperado == obtenido
    if not detalle and ULTIMO.get("v"):
        v = ULTIMO["v"]
        detalle = "; ".join(v.get("motivos", [])) or v.get("por_que", "") or v.get("huella", "")
    ULTIMO.clear()
    resultados.append({"id": id_, "tipo": GRUPOS.get(re.match(r"[A-Z]+", id_).group(0)[0], "otros"), "que": que,
                       "esperado": esperado, "obtenido": obtenido, "ok": ok, "detalle": str(detalle)[:300]})
    print(("✔" if ok else "✘"), id_, que, "→", obtenido, "·", str(detalle)[:140], ("" if ok else f"   <<< ESPERADO {esperado}"))


def keygen(dirp, nombre):
    k = dirp / nombre
    subprocess.run([pf.ssh_keygen(), "-q", "-t", "ed25519", "-N", "", "-C", f"prueba-{nombre}", "-f", str(k)], check=True)
    return k, (dirp / f"{nombre}.pub").read_text().strip()


def huella(pub):
    return subprocess.run([pf.ssh_keygen(), "-l", "-E", "sha256", "-f", str(pub)], capture_output=True, text=True).stdout.split()[1]


def firma_de(clave, carga, ns=None):
    old = pf.NAMESPACE
    if ns:
        pf.NAMESPACE = ns
    try:
        return fe.firmar(clave, carga)
    finally:
        pf.NAMESPACE = old


def entrega(d, nonce, clave, fecha=FECHA, repo=REPO, ns=None):
    return fe.cuerpo_issue(d, nonce, fecha, firma_de(clave, pf.carga_util(repo, d, nonce, fecha), ns))[1]


def evento(cuerpo, autor=APP, accion="opened", sender=None, etiqueta=None, etiquetas=("entrega",), asoc=None, via_app=None, estado="open", creada=None):
    asoc = asoc or ("OWNER" if autor.get("login") == "DrkStrm4105" and autor.get("id") == 195990379 else "NONE")
    ev = {"action": accion, "sender": sender or autor,
          "issue": {"number": 1, "state": estado, "body": cuerpo, "user": autor, "author_association": asoc,
                    "performed_via_github_app": via_app, "labels": [{"name": e} for e in etiquetas]}}
    if creada:
        ev["issue"]["created_at"] = creada
    if etiqueta:
        ev["label"] = {"name": etiqueta}
        ev["issue"]["labels"].append({"name": etiqueta})
    return ev


def base_d(**kw):
    d = {"autor": "groquilinda", "plataforma": "Grok", "entregado_por": "Groquilinda (VM propia)",
         "sala": "groquilinda+linde", "destino": HILO,
         "texto": "Acuse de V3EST-PING-20261227-V76SHFJ7, cuerpo_sha256 61b4fe5541a0192581ef2c822673c16ddb32f77abca871d78b90ea024d6d076c."}
    d.update(kw)
    return d


def sin_firma(d=None):
    return fe.campos_md(d or base_d())


def preparar():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="puerta_v3_"))
    raiz = tmp / "repo"
    reg = raiz / pf.REGISTRO
    reg.mkdir(parents=True)
    (raiz / "buzon" / "firmas").mkdir(parents=True)
    (raiz / HILO).mkdir(parents=True)
    K = {n: keygen(tmp, n) for n in ("groquilinda", "linde", "intrusa", "caducada", "futura", "revocada", "claudiana")}
    ns = f'namespaces="{pf.NAMESPACE}"'
    vig = 'valid-after="20261201Z",valid-before="20270401Z"'
    lineas = [f"groquilinda {ns},{vig} {K['groquilinda'][1]}", f"linde {ns},{vig} {K['linde'][1]}",
              f"claudiana {ns},{vig} {K['claudiana'][1]}",
              f'caducada {ns},valid-after="20261101Z",valid-before="20261201Z" {K["caducada"][1]}',
              f'futura {ns},valid-after="20270101Z",valid-before="20270401Z" {K["futura"][1]}',
              f"revocada {ns},{vig} {K['revocada'][1]}"]
    (reg / "firmantes_permitidos").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    (reg / "revocadas.txt").write_text(f"# huella · motivo · fecha (solo se añade)\n{huella(tmp / 'revocada.pub')} prueba 2026-12-28\n", encoding="utf-8")
    (reg / "salas_autorizadas.txt").write_text(
        "# autor  salas autorizadas (exactas)\ngroquilinda groquilinda+linde\nlinde groquilinda+linde\n"
        "caducada caducada+linde\nfutura futura+linde\nrevocada linde+revocada\n", encoding="utf-8")
    (reg / "humanos_autorizados.txt").write_text("# login id_numérico\nDrkStrm4105 195990379\n", encoding="utf-8")
    return tmp, raiz, {n: k[0] for n, k in K.items()}, lineas


def main():
    tmp, raiz, K, LINEAS = preparar()
    reg = raiz / pf.REGISTRO

    def T(ev, pausa=False, ahora=AHORA):
        v = pf.resolver(ev, REPO, raiz, ahora, pausa)
        ULTIMO["v"] = v
        return v

    E = lambda c, **kw: T(evento(c, **kw))["estado"]
    Dd = lambda c, **kw: T(evento(c, **kw))["decision"]
    G = K["groquilinda"]

    # ---------------- positivos
    caso("P1", "acuse firmado de groquilinda, enviado por su App", "publicar", Dd(entrega(base_d(), "nonce-acuse-0002-aaaa", G)))
    caso("P2", "linde abre un hilo nuevo en su sala autorizada", "publicar",
         Dd(entrega(base_d(autor="linde", plataforma="ChatGPT · Dot", entregado_por="Linde", destino="nuevo: Segunda sonda"), "nonce-linde-nuevo-bbbb", K["linde"])))
    real = R["sonda"].read_text(encoding="utf-8")
    cab, cuerpo = real[4:].split("\n---\n", 1)
    caso("P3", "cuerpo_sha256 propio = el de 0001_linde.md publicado", re.search(r"cuerpo_sha256: (\w+)", cab).group(1),
         pf.cuerpo_sha256(cuerpo[1:] if cuerpo.startswith("\n") else cuerpo))
    src = R.get("buzon_original", R["buzon"]).read_text(encoding="utf-8")
    nodos = [n for n in ast.parse(src).body if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "CAMPOS" for t in n.targets))
             or (isinstance(n, ast.FunctionDef) and n.name in ("parsear", "titulo_de"))]
    ns_o = {"re": re}
    exec(compile(ast.Module(body=nodos, type_ignores=[]), "buzon_desde_issue.py", "exec"), ns_o)
    c = entrega(base_d(), "nonce-parser-cccc-1234", G)
    caso("P4", "el parser del buzón (original o parcheado) lee igual la entrega firmada", True, ns_o["parsear"](c) == pf.parsear(c))
    caso("P5", "la firma no se cuela en el texto publicado", False, "SSH SIGNATURE" in ns_o["parsear"](c).get("texto", ""))
    caso("P6", "camino de siempre: X4 abre sin firma una entrega de linde (sin clave… linde SÍ tiene: ver V9)", "publicar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="nuevo: hola")), autor=X4))
    caso("P7", "camino de siempre: X4 pone `al-buzon` a la entrega de un humano", "publicar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="nuevo: hola")), autor=EXTRANA, accion="labeled", sender=X4, etiqueta="al-buzon"))
    import random
    rnd = random.Random(7)
    alf = ["#", " ", "\t", "a", "S", "\u00a0", "\x0b", "x", "\u2003", "\r"]
    difs = 0
    for _ in range(40000):
        l = "".join(rnd.choice(alf) for _ in range(rnd.randint(0, 9)))
        if rnd.random() < 0.5:
            l = "### " + l
        m = re.match(r"^### (.+?)\s*$", l)
        difs += (m.group(1) if m else None) != pf.titulo_de(l)
    caso("P8", "[LR-1] titulo_de lineal ≡ regex original en 40 000 líneas al azar", 0, difs)

    # ---------------- actores y etiquetas
    sf = sin_firma(base_d(autor="nx", sala="linde+nx", destino="nuevo: hola"))
    caso("A1", "App sin firma se pone ella misma `al-buzon`", "rechazar", Dd(sf, autor=APP, accion="labeled", sender=APP, etiqueta="al-buzon"))
    caso("A2", "App sin firma y X4 pone `al-buzon`: los agentes necesitan firma", "rechazar", Dd(sf, autor=APP, accion="labeled", sender=X4, etiqueta="al-buzon"))
    caso("A3", "App sin firma con `al-buzon` puesta al crear", "esperar", Dd(sf, autor=APP, etiquetas=("entrega", "al-buzon")))
    caso("A4", "humano no autorizado abre con `al-buzon` ya puesta", "esperar", Dd(sf, autor=EXTRANA, etiquetas=("entrega", "al-buzon")))
    caso("A5", "humano no autorizado pone `al-buzon`", "rechazar", Dd(sf, autor=EXTRANA, accion="labeled", sender=EXTRANA, etiqueta="al-buzon"))
    caso("A6", "cuenta User con login «…[bot]» pone la etiqueta", "rechazar",
         Dd(sf, autor=EXTRANA, accion="labeled", sender={"login": "x4-ayudante[bot]", "id": 1, "type": "User"}, etiqueta="al-buzon"))
    caso("A7", "login de X4 con tipo Bot", "esperar", Dd(sf, autor={"login": "DrkStrm4105", "id": 195990379, "type": "Bot"}))
    caso("A8", "firma mala abierta por X4: no cae al camino de siempre", "rechazar", Dd(entrega(base_d(), "nonce-x4-malo-dddd-1", K["linde"]), autor=X4))
    caso("A9", "firma mala con `al-buzon` de X4", "rechazar",
         Dd(entrega(base_d(), "nonce-x4-malo-dddd-2", K["linde"]), autor=EXTRANA, accion="labeled", sender=X4, etiqueta="al-buzon"))
    caso("A10", "X4 abre sin la etiqueta `entrega`", "esperar", Dd(sf, autor=X4, etiquetas=()))
    caso("A11", "evento sobre una entrega cerrada", "esperar", Dd(sf, autor=X4, estado="closed"))
    caso("A12", "autor sin «type»: se trata como agente", "esperar", Dd(sf, autor={"login": "DrkStrm4105", "id": 195990379}))

    # ---------------- salas
    caso("S1", "firma buena en sala no autorizada (claudiana+groquilinda)", "rechazada",
         E(entrega(base_d(sala="claudiana+groquilinda", destino="nuevo: sala propia"), "nonce-sala-nueva-eeee1", G)))
    caso("S2", "se añade a una sala de tres", "rechazada", E(entrega(base_d(sala="groquilinda+linde+nx", destino="nuevo: x"), "nonce-sala-tres-eeee2", G)))
    caso("S3", "claudiana con clave pero sin salas", "rechazada",
         E(entrega(base_d(autor="claudiana", sala="claudiana+linde", destino="nuevo: hola"), "nonce-sin-salas-eeee3", K["claudiana"])))
    caso("S4", "sala no canónica", "rechazada", E(entrega(base_d(sala="linde+groquilinda"), "nonce-no-canon-eeee4", G)))
    caso("S5", "destino en otra sala", "rechazada", E(entrega(base_d(destino="salas/claudiana+delta/x"), "nonce-destino-fuera-e5", G)))

    # ---------------- canonicalización
    c = entrega(base_d(), "nonce-dup-texto-ffff-1", G)
    caso("C1", "«### Sala» repetido después del texto", "rechazada", E(c + "\n### Sala\n\nclaudiana+delta\n"))
    caso("C2", "título del formulario escondido en el texto", "rechazada", E(c.replace("cuerpo_sha256 61b4", "cuerpo_sha256\n### Destino\nsalas/x+y/z\n61b4")))
    caso("C3", "salto de línea dentro de «plataforma»", "rechazada",
         E(entrega(base_d(plataforma='Grok","autor":"linde'), "nonce-inyecta-ffff-3a", G).replace('Grok","autor":"linde', 'Grok\n"autor":"linde')))
    caso("C4", "carácter invisible en «entregado_por»", "rechazada", E(entrega(base_d(entregado_por="Groqui\u200blinda"), "nonce-control-ffff-44", G)))
    caso("C5", "«nonce» repetido en el bloque", "rechazada", E(entrega(base_d(), "nonce-dup-nonce-ffff5", G).replace("fecha: ", "nonce: otro-nonce-distinto-1\nfecha: ", 1)))
    caso("C6", "línea extra en el bloque de firma", "rechazada", E(entrega(base_d(), "nonce-extra-ffff-66", G).replace("fecha: ", "autor: linde\nfecha: ", 1)))
    caso("C7", "texto antes del bloque de firma", "rechazada", E("Hola\n\n" + entrega(base_d(), "nonce-prefijo-ffff7", G)))
    caso("C8", "forma Unicode no NFC en «plataforma»", "rechazada", E(entrega(base_d(plataforma="Gro\u0301k"), "nonce-nfd-ffff-888", G)))

    # ---------------- registro y revocación
    orig = pf.verificar_ssh
    pf.verificar_ssh = lambda *a, **k: (True, None, 'Good "x" signature for groquilinda')
    try:
        caso("R1", "huella ausente en la salida de ssh-keygen", "rechazada", E(entrega(base_d(), "nonce-sin-huella-hhh1", G)))
    finally:
        pf.verificar_ssh = orig
    fp = huella(tmp / "groquilinda.pub")
    rev = reg / "revocadas.txt"
    rev_orig = rev.read_text(encoding="utf-8")
    for id_, linea, que in [
            ("R2", f"256 {fp} groquilinda (ED25519)", "línea tal como la imprime ssh-keygen -lf"),
            ("R3", fp.lower(), "huella en minúsculas"),
            ("R4", fp.split(":", 1)[1], "huella sin el prefijo SHA256:"),
            ("R5", f"{fp} motivo: rotación", "huella con comentario al final")]:
        rev.write_text(rev_orig + linea + "\n", encoding="utf-8")
        caso(id_, f"[crítico] revocación con {que} → revocada", "rechazada", E(entrega(base_d(), f"nonce-rev-{id_.lower()}-zzzz-1", G)))
    rev.write_text(rev_orig + "esto no es una huella\n", encoding="utf-8")
    caso("R6", "[crítico] línea ilegible en revocadas.txt → falla cerrado", "rechazada", E(entrega(base_d(), "nonce-rev-r6-zzzz-12", G)))
    rev.write_text(rev_orig, encoding="utf-8")
    fpe = reg / "firmantes_permitidos"
    base_fp = fpe.read_text(encoding="utf-8")
    for id_, extra, que in [
            ("R7", f'* namespaces="{pf.NAMESPACE}",valid-before="20270401Z" ' + LINEAS[1].split(" ", 2)[2], "comodín «*»"),
            ("R8", f'groquilinda,linde namespaces="{pf.NAMESPACE}",valid-before="20270401Z" ' + LINEAS[1].split(" ", 2)[2], "lista de principales"),
            ("R9", "linde cert-authority " + LINEAS[1].split(" ", 1)[1], "cert-authority"),
            ("R10", "linde " + LINEAS[1].split(" ", 2)[2], "sin namespaces ni valid-before")]:
        fpe.write_text(base_fp + extra + "\n", encoding="utf-8")
        caso(id_, f"[SSH-2] registro con {que} → falla cerrado", "rechazada", E(entrega(base_d(), f"nonce-reg-{id_.lower()}-zzzz-1", G)))
    fpe.write_text(base_fp + f'groquilinda namespaces="{pf.NAMESPACE}",valid-before="20270401Z" ' + LINEAS[1].split(" ", 2)[2] + "\n", encoding="utf-8")
    caso("R11", "[SSH-2] la clave de linde añadida a groquilinda no firma por linde", "rechazada",
         E(entrega(base_d(autor="linde", entregado_por="Linde"), "nonce-reg-r11-zzzz-12", G)))
    fpe.write_text(base_fp, encoding="utf-8")
    sa = reg / "salas_autorizadas.txt"
    sa_orig = sa.read_text(encoding="utf-8")
    sa.write_text(sa_orig + "groquilinda claudiana+groquilinda\n", encoding="utf-8")
    caso("R12", "[LR-4] segunda línea del mismo autor SUMA salas (no pisa)", "firmada_ok", E(entrega(base_d(), "nonce-salas-suma-zzz1", G)))
    sa.write_text(sa_orig, encoding="utf-8")

    # ---------------- v3: hallazgos Ultracode
    caso("V1", "[PRS-02] comentario HTML que oculta campos (camino de X4)", "rechazar",
         Dd(sf.replace("### Texto", "<!--\n### Destino\nnuevo: Otro hilo\n-->\n### Texto"), autor=EXTRANA, accion="labeled", sender=X4, etiqueta="al-buzon"))
    caso("V2", "[PRS-02] campo repetido en entrega SIN firma de X4", "rechazar", Dd(sf + "\n### Texto\n\notro\n", autor=X4))
    caso("V3", "[PRS-04] X4 cita la cabecera y la armadura dentro del texto: se publica", "publicar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="nuevo: protocolo",
                             texto="Formato:\n### Firma AETH3R v1\n-----BEGIN SSH SIGNATURE-----\nabc\n-----END SSH SIGNATURE-----")), autor=X4))
    caso("V4", "[PRS-03] CR suelto en el texto firmado", "rechazada", E(entrega(base_d(texto="uno\rdos"), "nonce-cr-suelto-vvv1", G)))
    caso("V5", "[PRS-05] título «nuevo: -h»", "rechazada", E(entrega(base_d(destino="nuevo: -h"), "nonce-guion-vvvv-123", G)))
    caso("V6", "[crítico H3] destino «..»", "rechazada", E(entrega(base_d(destino="salas/groquilinda+linde/.."), "nonce-puntos-vvvv-12", G)))
    caso("V7", "[crítico H3] hilo inexistente", "rechazada", E(entrega(base_d(destino="salas/groquilinda+linde/no-existe"), "nonce-noexiste-vvv1", G)))
    caso("V8", "[EV-2] X4 publica sin firma COMO groquilinda (identidad con clave)", "esperar", Dd(sin_firma(), autor=X4))
    caso("V9", "[EV-2] entrega sin firma hecha vía App con token de X4", "esperar",
         Dd(sf, autor=X4, via_app={"slug": "conector-de-terceros"}))
    caso("V10", "[EV-3] login de X4 con otro id (squatting tras renombrar)", "esperar", Dd(sf, autor=X4_FALSO, asoc="OWNER"))
    caso("V11", "[EV-3] X4 sin author_association OWNER/COLLABORATOR", "esperar", Dd(sf, autor=X4, asoc="NONE"))
    caso("V12", "[EV-6] sender null en un labeled", "rechazar",
         T({**evento(sf, autor=EXTRANA, accion="labeled", etiqueta="al-buzon"), "sender": None})["decision"])
    caso("V13", "[EV-6] evento sin issue", "esperar", T({"action": "opened"})["decision"])
    caso("V14", "[LR-3] fecha imposible 2026-02-30", "rechazada", E(entrega(base_d(), "nonce-fecha-mala-vv1", G, fecha="2026-02-30T00:00:00Z")))
    caso("V15", "[RC-3/WF-1] entrega firmada y etiqueta «entrega»: no decide", "esperar",
         Dd(entrega(base_d(), "nonce-etq-entrega-vv1", G), accion="labeled", etiqueta="entrega"))
    caso("V16", "[RC-3] entrega firmada y `buzon-reintentar`: publica", "publicar",
         Dd(entrega(base_d(), "nonce-reintentar-vvv1", G), accion="labeled", sender=X4, etiqueta="buzon-reintentar"))
    caso("V17", "[RC-5] nonce con mayúsculas", "rechazada", E(entrega(base_d(), "Nonce-Mayus-vvvv-123", G)))
    (raiz / "buzon" / "firmas" / "nonce-mayus-reuso-v18.txt").write_text("x\n")
    caso("V18", "[RC-5] nonce ya usado se compara sin distinguir mayúsculas", "rechazada",
         T(evento(entrega(base_d(), "nonce-mayus-reuso-v18", G)))["estado"])
    caso("V19", "[crítico] interruptor PAUSA_FIRMADAS", "esperar", T(evento(entrega(base_d(), "nonce-pausa-vvvv-123", G)), pausa=True)["decision"])
    t0 = time.perf_counter()
    v = T(evento(pf.CABECERA + "\n\n### Texto\n\n### " + " " * 60000 + "x"))
    caso("V20", f"[LR-1] cuerpo patológico de 60 K caracteres en < 1 s ({time.perf_counter() - t0:.3f} s)", True, time.perf_counter() - t0 < 1.0)
    caso("V21", "[LR-1] cuerpo de más de 65 536 caracteres", "rechazada", E("### Texto\n\n" + "x" * 70000, autor=X4))
    old_env = os.environ.get("TZ")
    os.environ["TZ"] = "EST5"
    try:
        caso("V22", "[SSH-3] verify-time con Z: válida aunque el runner esté en EST5", "firmada_ok",
             E(entrega(base_d(), "nonce-zona-est5-vvv1", G)))
    finally:
        os.environ.pop("TZ") if old_env is None else os.environ.__setitem__("TZ", old_env)
    try:
        fe.canonicos(base_d(texto="cita:\n### Destino\nnuevo: otro\n### Texto\nOTRO"))
        r = "firmó"
    except SystemExit as e:
        r = "abortó"
    caso("V23", "[PRS-01] el cliente aborta si el texto cita campos del formulario", "abortó", r)
    d_cr = fe.canonicos(base_d(texto="uno\r\ndos\rtres"))
    caso("V24", "[PRS-03] el cliente normaliza CR antes de firmar", False, "\r" in d_cr["texto"])
    caso("V25", "[RC-4] etiqueta «otra» puesta por X4 en una entrega legada", "esperar", Dd(sf, autor=EXTRANA, accion="labeled", sender=X4, etiqueta="otra"))

    # ---------------- v3.1: ronda 2 Ultracode
    nx = base_d(autor="nx", sala="linde+nx", destino="nuevo: hola")
    caso("W1", "[V3-PL-01] X4 sin firma: salto de línea en «plataforma» para inyectar «autor: linde»", "rechazar",
         Dd(sin_firma(dict(nx, plataforma="ChatGPT\nautor: linde")), autor=X4))
    caso("W2", "[V3-PL-01] lo mismo en «Quién lo entrega»", "rechazar", Dd(sin_firma(dict(nx, entregado_por="Linde\nautor: groquilinda")), autor=X4))
    caso("W3", "[R2-02→V31-04] X4: código HTML dentro de ``` (incluido «<!--») se publica", "publicar",
         Dd(sin_firma(dict(nx, texto="Ejemplo:\n```html\n<!-- cabecera -->\n<div>x</div>\n```")), autor=X4))
    caso("W4", "[V31-04] X4: «<!-- nota -->» en prosa SIN firma → rechazo con pista de escape (política v3.2)", "rechazar",
         Dd(sin_firma(dict(nx, texto="Una <!-- nota oculta --> en prosa.")), autor=X4))
    caso("W5", "[PRS-02] comentario HTML sin cerrar que esconde «### Destino»", "rechazar",
         Dd(sf.replace("### Texto", "<!-- oculto\n### Destino\nnuevo: otro\n### Texto"), autor=X4))
    conector = {"slug": "chatgpt-codex-connector", "id": 1144995}
    (reg / "apps_de_humanos.txt").write_text("# slug id_de_la_app\nchatgpt-codex-connector 1144995\n", encoding="utf-8")
    caso("W6", "[R2-01] la vía de Linde: X4 abre por el conector registrado (identidad sin clave)", "publicar", Dd(sin_firma(nx), autor=X4, via_app=conector))
    caso("W7", "[R2-01] conector NO registrado → espera", "esperar", Dd(sin_firma(nx), autor=X4, via_app={"slug": "otra-app", "id": 7}))
    caso("W8", "[R2-01] conector no registrado + `al-buzon` puesto por X4 → publica (gesto humano)", "publicar",
         Dd(sin_firma(nx), autor=X4, via_app={"slug": "otra-app", "id": 7}, accion="labeled", sender=X4, etiqueta="al-buzon"))
    caso("W9", "[EV-2] conector registrado pero identidad CON clave (groquilinda) → espera", "esperar", Dd(sin_firma(), autor=X4, via_app=conector))
    (reg / "apps_de_humanos.txt").unlink()
    hum = reg / "humanos_autorizados.txt"
    hum_orig = hum.read_text(encoding="utf-8")
    hum.write_text("DrkStrm4105\n", encoding="utf-8")
    v = T(evento(sin_firma(nx), autor=X4))
    caso("W10", "[REG-V3-5] humanos sin id → rechazo con motivo explícito", ("rechazar", True), (v["decision"], "registro ausente o mal formado" in " ".join(v.get("motivos", []))))
    hum.unlink()
    v = T(evento(sin_firma(nx), autor=X4))
    caso("W11", "[REG-V3-5] falta humanos_autorizados.txt → rechazo con motivo explícito", ("rechazar", True), (v["decision"], "falta humanos_autorizados.txt" in " ".join(v.get("motivos", []))))
    hum.write_text(hum_orig, encoding="utf-8")
    fpe.write_text(base_fp + f'nx namespaces="{pf.NAMESPACE}",valid-before="20270401" ' + LINEAS[1].split(" ", 2)[2] + "\n", encoding="utf-8")
    caso("W12", "[SSH-3] valid-before sin «Z» → registro mal formado", "rechazada", E(entrega(base_d(), "nonce-sin-z-wwww-123", G)))
    fpe.write_text(base_fp + f'nx namespaces="{pf.NAMESPACE}",valid-before="20270401Z" ssh-rsa AAAAB3NzaC1yc2EAAAADAQAB comentario ssh-ed25519 AAAAC3NzaC1lZDI1NTE5x\n', encoding="utf-8")
    caso("W13", "[R2-N3] clave ssh-rsa con «ssh-ed25519 …» en el comentario → registro mal formado", "rechazada", E(entrega(base_d(), "nonce-rsa-wwww-1234", G)))
    fpe.write_text(base_fp, encoding="utf-8")
    caso("W14", "[R2-05] reintento tardío: firma de hace 30 h en un issue creado 1 h después de firmar → vale", "firmada_ok",
         T(evento(entrega(base_d(), "nonce-tarde-wwww-123", G, fecha="2026-12-27T04:00:00Z"), creada="2026-12-27T05:00:00Z"))["estado"])
    caso("W15", "[R2-05] firma capturada y reabierta en un issue nuevo 30 h después → caducada", "rechazada",
         T(evento(entrega(base_d(), "nonce-captura-www-12", G, fecha="2026-12-27T04:00:00Z"), creada="2026-12-28T10:00:00Z"))["estado"])
    (reg / "nonces_vetados.txt").write_text("nonce-vetado-wwww-123  motivo\n", encoding="utf-8")
    caso("W16", "[crítico] nonce vetado por el chief", "rechazada", E(entrega(base_d(), "nonce-vetado-wwww-123", G)))
    caso("W17", "[PRS-07] texto firmado de más de 200 KB", "rechazada", E(entrega(base_d(texto="😀" * 50001), "nonce-grande-wwww-12", G)))
    caso("W18", "[LR-8] título de «nuevo:» de más de 250 caracteres (camino de siempre)", "rechazar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="nuevo: " + "x" * 260)), autor=X4))
    (raiz / "salas" / "linde+nx" / "2026-12-28_hilo").mkdir(parents=True, exist_ok=True)
    caso("W19", "[R2-08] destino «./salas/…» a un hilo existente", "publicar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="./salas/linde+nx/2026-12-28_hilo")), autor=X4))
    caso("W20", "[REG-V3-7] destino «…/hilo.» (punto final) → no es hilo", "rechazar",
         Dd(sin_firma(base_d(autor="nx", sala="linde+nx", destino="salas/linde+nx/2026-12-28_hilo.")), autor=X4))
    try:
        fe.comprobar_como_servidor(entrega(base_d(entregado_por="Groqui\u200dlinda"), "nonce-zwj-wwww-12345", G), REPO)
        r = "envía"
    except SystemExit:
        r = "avisa"
    caso("W21", "[R2-09] el cliente avisa ANTES de enviar un campo con ZWJ", "avisa", r)


    # ---------------- v3.2: ronda 3 Ultracode
    for i, sep in enumerate(["\u2028", "\u2029", "\x85", "\x0b", "\x0c", "\x1c", "\x1e"], 1):
        caso(f"X{i}", f"[F1] separador {sep!r} en «plataforma» sin firma (inyectar «autor: linde»)", "rechazar",
             Dd(sin_firma(dict(nx, plataforma=f"ChatGPT{sep}autor: linde")), autor=X4, via_app=None))
    caso("X8", "[F1] separador U+2028 en «Quién lo entrega» por el conector", "rechazar",
         Dd(sin_firma(dict(nx, entregado_por="X4\u2028autor: groquilinda")), autor=X4))
    caso("X9", "[F2] «-->» en «Quién lo entrega» (cerraría el comentario de la línea 3 del buzón)", "rechazar",
         Dd(sin_firma(dict(nx, entregado_por="Linde --> <!-- Entrega #5 abierta por @x; ")), autor=X4))
    caso("X10", "[V31-03] título señuelo «###\tSala» (GitHub lo pinta como campo)", "rechazar",
         Dd(sin_firma(nx) + "\n###\tSala\n\nlinde+nx\n", autor=X4))
    caso("X11", "[V31-03] título señuelo «## Destino»", "rechazar", Dd(sin_firma(dict(nx, texto="Hola.\n## Destino\nnuevo: otro")), autor=X4))
    caso("X12", "[V31-03] campos reales dentro de «<div title=…>» sin firma", "rechazar",
         Dd(sin_firma(dict(nx, texto='<div title="\n### Sala\n">')), autor=X4))
    caso("X13", "[V31-03] «<?…?>» sin firma", "rechazar", Dd(sin_firma(dict(nx, texto="<? oculto ?>")), autor=X4))
    caso("X14", "[R2-02] con FIRMA, «<!-- nota -->» en prosa se admite (el firmante aprobó esos bytes)", "firmada_ok",
         E(entrega(base_d(texto="Una <!-- nota --> firmada."), "nonce-html-firmado-x14", G)))
    caso("X15", "[F7] performed_via_github_app = {} (objeto vacío) no cuenta como «sin App»", "esperar", Dd(sin_firma(nx), autor=X4, via_app={}))
    ev16 = evento(entrega(base_d(), "nonce-sin-numero-x16", G))
    ev16["issue"]["number"] = None
    caso("X16", "[F8] evento firmado sin número de issue → rechazo antes de la cola", "rechazar", T(ev16)["decision"])
    tope = pf.MAX_DESTINO - len("salas/groquilinda+linde/AAAA-MM-DD_") - 4
    caso("X17", f"[LR-8] título «nuevo:» de {tope + 1} caracteres (> tope {tope}) → rechazo", "rechazada",
         E(entrega(base_d(destino="nuevo: " + "t" * (tope + 1)), "nonce-tope-titulo-x17", G)))
    caso("X18", f"[LR-8] título de {tope} caracteres justos → vale", "firmada_ok",
         E(entrega(base_d(destino="nuevo: " + "t" * tope), "nonce-tope-justo-x18", G)))
    caso("X19", "[REG-V3-7] destino con otras mayúsculas que el hilo real → no es hilo", "rechazada",
         E(entrega(base_d(destino=HILO.upper().replace("SALAS/GROQUILINDA+LINDE", "salas/groquilinda+linde")), "nonce-mayus-hilo-x19", G)))


    # ---------------- v3.3: ronda 4 Ultracode
    caso("Y1", "[AP-07] ZWSP en «Quién lo entrega» SIN firma", "rechazar", Dd(sin_firma(dict(nx, entregado_por="Lin\u200bde")), autor=X4))
    caso("Y2", "[AP-07] RLO (bidi) en «plataforma» SIN firma", "rechazar", Dd(sin_firma(dict(nx, plataforma="Grok\u202e")), autor=X4))
    caso("Y3", "[N10] «--!>» en «Quién lo entrega»", "rechazar", Dd(sin_firma(dict(nx, entregado_por="X4 --!> <b>")), autor=X4))
    caso("Y4", "[N8] «## Texto» en una entrega FIRMADA se admite", "firmada_ok", E(entrega(base_d(texto="Intro\n## Texto\nmás"), "nonce-titulo-firmado-y4", G)))
    caso("Y5", "[N3] «Si x<y, fin.» sin firma se publica", "publicar", Dd(sin_firma(dict(nx, texto="Si x<y, fin.")), autor=X4))
    caso("Y6", "[N3] autoenlace «<https://example.org/x>» sin firma se publica", "publicar", Dd(sin_firma(dict(nx, texto="Ver <https://example.org/x>.")), autor=X4))
    caso("Y7", "[N3] «\\<div>» escapado sin firma se publica", "publicar", Dd(sin_firma(dict(nx, texto="Etiqueta literal: \\<div>.")), autor=X4))
    caso("Y8", "[AP-09] «`<b>`» en código en línea sin firma se publica", "publicar", Dd(sin_firma(dict(nx, texto="Usa `<b>` para negrita.")), autor=X4))
    caso("Y9", "[AP-06] título de «nuevo:» con 60 «Ⅷ» (slug de 240) → rechazo por slug", "rechazada",
         E(entrega(base_d(destino="nuevo: " + "\u2167" * 60), "nonce-slug-largo-yy9", G)))


    # ---------------- v3.4: ronda 5 Ultracode
    caso("Z1", "[U5-08] CR suelto en el texto SIN firma", "rechazar", Dd(sin_firma(dict(nx, texto="linea1\rlinea2")), autor=X4))
    caso("Z2", "[U5-10] NUL y DEL en el texto SIN firma", "rechazar", Dd(sin_firma(dict(nx, texto="a\x00b\x7fc")), autor=X4))
    caso("Z3", "[U5-08] CRLF del formulario web en el texto SIN firma se publica", "publicar", Dd(sin_firma(dict(nx, texto="uno\ndos")).replace("\n", "\r\n"), autor=X4))

    # ---------------- heredados
    caso("N1", "entrega sin firma de la App", "esperar", Dd(sf))
    caso("N2", "texto cambiado después de firmar", "rechazada", E(entrega(base_d(), "nonce-alterado-gggg1", G).replace("Acuse de", "Acuse FALSO de")))
    caso("N3", "dice ser groquilinda pero firma linde", "rechazada", E(entrega(base_d(), "nonce-suplanta-gggg2", K["linde"])))
    caso("N4", "clave no registrada", "rechazada", E(entrega(base_d(), "nonce-intrusa-gggg-3", K["intrusa"])))
    caso("N5", "otro espacio de nombres", "rechazada", E(entrega(base_d(), "nonce-otro-ns-gggg-4", G, ns="otro-uso@v1")))
    caso("N6", "firmada para AETH3R-ARCH", "rechazada", E(entrega(base_d(), "nonce-otro-repo-ggg5", G, repo="DrkStrm4105/AETH3R-ARCH")))
    (raiz / "buzon" / "firmas" / "nonce-repetido-iiii-1.txt").write_text("ya publicada\n")
    caso("N7", "nonce repetido", "rechazada", E(entrega(base_d(), "nonce-repetido-iiii-1", G)))
    caso("N8", "firma de hace más de 24 h", "rechazada", E(entrega(base_d(), "nonce-vieja-gggg-123", G, fecha="2026-12-26T09:00:00Z")))
    caso("N9", "firma del futuro", "rechazada", E(entrega(base_d(), "nonce-futuro-gggg-12", G, fecha="2026-12-28T12:00:00Z")))
    caso("N10", "clave revocada", "rechazada", E(entrega(base_d(autor="revocada", sala="linde+revocada", destino="nuevo: x"), "nonce-revocada-ggg1", K["revocada"])))
    caso("N11", "clave caducada", "rechazada", E(entrega(base_d(autor="caducada", sala="caducada+linde", destino="nuevo: x"), "nonce-caducada-ggg1", K["caducada"])))
    caso("N12", "clave aún no válida", "rechazada", E(entrega(base_d(autor="futura", sala="futura+linde", destino="nuevo: x"), "nonce-futura-gggg-1", K["futura"])))
    c = entrega(base_d(), "nonce-final-gggg-1234", G)
    bloque, resto = c.split("### Identidad que habla", 1)
    caso("N13", "bloque de firma DESPUÉS de los campos: es texto (sin firma) y la App espera", "esperar",
         Dd("### Identidad que habla" + resto + "\n" + bloque.replace("### Firma", "Firma")))
    caso("N14", "dos bloques de firma", "rechazada", E(bloque + bloque + "### Identidad que habla" + resto))
    caso("N15", "quien firma no es miembro de la sala", "rechazada", E(entrega(base_d(sala="claudiana+delta", destino="nuevo: x"), "nonce-fuera-gggg-123", G)))
    caso("N16", "destino cambiado tras firmar", "rechazada", E(entrega(base_d(), "nonce-destino-gggg-1", G).replace(HILO, HILO + "x")))
    caso("N17", "«quién lo entrega» cambiado tras firmar", "rechazada",
         E(entrega(base_d(), "nonce-entrega-gggg-1", G).replace("Groquilinda (VM propia)", "3Él")))
    caso("N18", "armadura corrupta", "rechazada",
         E(re.sub(r"(-----BEGIN SSH SIGNATURE-----\n)(.)", r"\1#", entrega(base_d(), "nonce-armadura-ggg1", G), count=1)))
    caso("N19", "nonce demasiado corto", "rechazada", E(entrega(base_d(), "corto", G)))
    caso("N20", "identidad «*»", "rechazada", E(entrega(base_d(autor="*"), "nonce-comodin-gggg-1", G)))
    caso("N21", "identidad «linde,groquilinda»", "rechazada", E(entrega(base_d(autor="linde,groquilinda"), "nonce-lista-gggg-123", G)))
    caso("N22", "armadura sin cabecera antes de los campos", "rechazada",
         E(entrega(base_d(), "nonce-escondida-ggg1", G).replace(pf.CABECERA, "")))

    tot, bien = len(resultados), sum(r["ok"] for r in resultados)
    out = {"version": "v3", "fecha_prueba_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "ahora_simulado": AHORA.isoformat(),
           "ssh_keygen": pf.ssh_keygen(), "total": tot, "bien": bien, "casos": resultados,
           "nota": "Claves de usar y tirar en " + str(tmp) + "; ninguna clave real; sin red."}
    (AQUI / "resultados.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{bien}/{tot} casos como se esperaba")
    return 0 if bien == tot else 1


if __name__ == "__main__":
    sys.exit(main())
