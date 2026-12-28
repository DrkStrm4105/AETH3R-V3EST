#!/usr/bin/env python3
"""Punta a punta v3 en COPIA AISLADA: remoto bare local + clon por ejecución + los pasos `run:` REALES de
propuesta/buzon.yml ejecutados con bash, con un `gh` simulado que registra comentarios y cierres.
Las carreras de push y los sabotajes se prueban dentro del proceso (conductor importado).
Sin GitHub, sin red, sin claves reales.   python -I -X utf8 pruebas/e2e_local.py
"""
import datetime as dt
import importlib.util
import json
import os
import pathlib
import secrets
import shutil
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from rutas import R  # noqa: E402
sys.path.insert(0, str(R["codigo"]))
import puerta_firma as pf  # noqa: E402
import firmar_entrega as fe  # noqa: E402
import yaml_mini  # noqa: E402

HILO = "2026-12-27_sonda-neutra-v3est-ping-20261227-v76shfj7"
X4 = {"login": "DrkStrm4105", "id": 195990379, "type": "User"}
APP = {"login": "aeth3r-mensajero-groquilinda[bot]", "id": 5550001, "type": "Bot"}
EXTRANA = {"login": "alguien-cualquiera", "id": 4242, "type": "User"}
res = []
TMP = pathlib.Path(tempfile.mkdtemp(prefix="v3est_v3_"))
BARE = TMP / "origin.git"
SHIM = TMP / "shim"
GHLOG = TMP / "gh.log"
GHEST = TMP / "gh_estado.json"


def sh(cmd, cwd, env=None, inp=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, input=inp)


def montar():
    sem = TMP / "semilla"
    for sub in ("herramientas", str(pf.REGISTRO), "buzon", f"salas/groquilinda+linde/{HILO}", ".github/workflows"):
        (sem / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy(R["foro"], sem / "herramientas" / "foro.py")
    shutil.copy(R["buzon"], sem / "herramientas" / "buzon_desde_issue.py")
    shutil.copy(R["puerta"], sem / "herramientas" / "puerta_firma.py")
    shutil.copy(R["ciclo"], sem / "herramientas" / "buzon_ciclo.py")
    shutil.copy(R["participantes"], sem / "PARTICIPANTES.md")
    shutil.copy(R["leeme_buzon"], sem / "buzon" / "LEEME.md")        # como en el repo real (git no guarda carpetas vacías)
    shutil.copy(R["sonda"], sem / "salas" / "groquilinda+linde" / HILO / "0001_linde.md")
    shutil.copy(R["workflow"], sem / ".github" / "workflows" / "buzon.yml")
    claves = TMP / "claves_de_tirar"
    claves.mkdir()
    pubs = {}
    for n in ("groquilinda", "linde"):
        sh([pf.ssh_keygen(), "-q", "-t", "ed25519", "-N", "", "-C", f"prueba-{n}", "-f", str(claves / n)], TMP)
        pubs[n] = (claves / f"{n}.pub").read_text().strip()
    reg = sem / pf.REGISTRO
    ns, vig = f'namespaces="{pf.NAMESPACE}"', 'valid-after="20261201Z",valid-before="20270401Z"'
    (reg / "firmantes_permitidos").write_text("".join(f"{n} {ns},{vig} {p}\n" for n, p in pubs.items()), encoding="utf-8")
    (reg / "revocadas.txt").write_text("# huella · motivo · fecha\n", encoding="utf-8")
    (reg / "salas_autorizadas.txt").write_text("groquilinda groquilinda+linde\nlinde groquilinda+linde\n", encoding="utf-8")
    (reg / "humanos_autorizados.txt").write_text("DrkStrm4105 195990379\n", encoding="utf-8")
    (reg / "apps_de_humanos.txt").write_text("chatgpt-codex-connector 1144995\n", encoding="utf-8")
    (reg / "transportes_autorizados.txt").write_text("aeth3r-mensajero-groquilinda[bot] 5550001\n", encoding="utf-8")
    for c in (["git", "init", "-q", "-b", "main"], ["git", "config", "user.email", "p@local"], ["git", "config", "user.name", "p"],
              ["git", "add", "-A"], ["git", "commit", "-q", "-m", "inicial"]):
        sh(c, sem)
    sh(["git", "clone", "-q", "--bare", str(sem), str(BARE)], TMP)
    SHIM.mkdir()
    g = GHLOG.as_posix()
    (SHIM / "gh").write_text(f'#!/bin/sh\nexec "{pathlib.Path(sys.executable).as_posix()}" -I -X utf8 "{(AQUI / "gh_simulado.py").as_posix()}" "$@"\n',
                             encoding="utf-8", newline="\n")
    (SHIM / "python3").write_text(f'#!/bin/sh\nexec "{pathlib.Path(sys.executable).as_posix()}" -B -X utf8 "$@"\n', encoding="utf-8", newline="\n")
    return claves


def job_if(ev):
    """Traducción literal del `if:` del job en propuesta/buzon.yml."""
    i = ev["issue"]
    acc, lab = ev.get("action"), (ev.get("label") or {}).get("name")
    return (i.get("state") == "open" and (acc == "opened" or (acc == "labeled" and lab in ("al-buzon", "buzon-reintentar")))
            and ("entrega" in [l["name"] for l in i.get("labels", [])] or "### Firma AETH3R v1" in (i.get("body") or "")))


def clonar(n):
    w = TMP / f"run{n}"
    sh(["git", "clone", "-q", str(BARE), str(w / "repo")], TMP)
    return w


def correr_paso(script, repo, env):
    return sh(["bash", "-e", "-o", "pipefail", "-c", script], repo, env=env)


def ejecutar_yaml(ev, n, pausa=""):
    """Ejecuta los dos jobs del YAML real (filtro → entregar) con sus pasos run:, en clones de la punta."""
    if not job_if(ev):
        return {"job": "no arranca", "resultado": None, "por_que": "", "gh": "", "entregar": False}
    antes = GHLOG.read_text(encoding="utf-8") if GHLOG.exists() else ""
    evp = TMP / f"evento{n}.json"
    evp.write_text(json.dumps(ev, ensure_ascii=False), encoding="utf-8")
    envbase = {**os.environ, "PATH": f"{SHIM.as_posix()}{os.pathsep}{os.environ.get('PATH', '')}", "PYTHONDONTWRITEBYTECODE": "1",
               "GITHUB_EVENT_PATH": str(evp), "GITHUB_REPOSITORY": "DrkStrm4105/AETH3R-V3EST", "PAUSA_FIRMADAS": pausa,
               "NUM": str(ev["issue"]["number"]), "GH_TOKEN": "falso", "GH_ESTADO": str(GHEST), "GH_LOG": str(GHLOG),
               "BUZON_GH_JSON": json.dumps([sys.executable, "-I", "-X", "utf8", str(AQUI / "gh_simulado.py")])}
    # ---- job filtro
    w = clonar(f"{n}f")
    (w / "temp").mkdir(exist_ok=True)
    pf_ = yaml_mini.pasos(R["workflow"], "filtro")
    out_f = w / "out"
    correr_paso(pf_["Filtro del buzón"], w / "repo", {**envbase, "RUNNER_TEMP": str(w / "temp"), "GITHUB_OUTPUT": str(out_f)})
    sal_f = dict(l.split("=", 1) for l in out_f.read_text(encoding="utf-8").splitlines() if "=" in l) if out_f.exists() else {}
    correr_paso(pf_["Responder en la entrega"], w / "repo", {**envbase, "RUNNER_TEMP": str(w / "temp"), "RESULTADO": sal_f.get("resultado", "")})
    rj = json.loads((w / "temp" / "filtro" / "resultado.json").read_text(encoding="utf-8")) if (w / "temp" / "filtro" / "resultado.json").exists() else {}
    res = {"resultado": sal_f.get("resultado"), "decision": sal_f.get("decision"), "por_que": rj.get("por_que", ""), "entregar": False}
    # ---- job entregar (needs: filtro, if decision == publicar)
    if sal_f.get("decision") == "publicar":
        w2 = clonar(f"{n}e")
        (w2 / "temp").mkdir(exist_ok=True)
        pe = yaml_mini.pasos(R["workflow"], "entregar")
        out_e = w2 / "out"
        r1 = correr_paso(pe["Ciclo del buzón"], w2 / "repo", {**envbase, "RUNNER_TEMP": str(w2 / "temp"), "GITHUB_OUTPUT": str(out_e),
                                                               "PUSH_URL": str(BARE), "RAMA": "main"})
        sal_e = dict(l.split("=", 1) for l in out_e.read_text(encoding="utf-8").splitlines() if "=" in l) if out_e.exists() else {}
        correr_paso(pe["Responder en la entrega"], w2 / "repo", {**envbase, "RUNNER_TEMP": str(w2 / "temp"), "RESULTADO": sal_e.get("resultado", "")})
        rj2 = json.loads((w2 / "temp" / "ciclo" / "resultado.json").read_text(encoding="utf-8")) if (w2 / "temp" / "ciclo" / "resultado.json").exists() else {}
        res = {"resultado": sal_e.get("resultado"), "decision": sal_e.get("decision"), "por_que": rj2.get("por_que") or r1.stderr[-200:],
               "entregar": True, "rc_ciclo": r1.returncode}
    res["gh"] = ((GHLOG.read_text(encoding="utf-8") if GHLOG.exists() else "")[len(antes):]).strip()
    return res


TS = "2026-12-28T10:00:00Z"


def linea_tiempo(num, etiqueta, actor, via=None, ts=TS):
    """Lo que GitHub guardaría en la línea de tiempo del issue al poner una etiqueta."""
    estado_gh(lambda d: d["events"].setdefault(str(num), []).append(
        {"event": "labeled", "label": {"name": etiqueta}, "actor": {"login": actor["login"]}, "performed_via_github_app": via,
         "created_at": ts}))


def estado_gh(cambio):
    d = json.loads(GHEST.read_text(encoding="utf-8")) if GHEST.exists() else {}
    for k in ("comments", "events", "editados"):
        d.setdefault(k, {})
    cambio(d)
    GHEST.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def ev(cuerpo, autor, num, accion="opened", sender=None, etiqueta=None, etiquetas=("entrega",)):
    asoc = "OWNER" if autor is X4 else "NONE"
    e = {"action": accion, "sender": sender or autor,
         "issue": {"number": num, "state": "open", "body": cuerpo, "user": autor, "author_association": asoc,
                   "performed_via_github_app": None, "labels": [{"name": x} for x in etiquetas]}}
    if etiqueta:
        e["label"] = {"name": etiqueta}
        e["issue"]["labels"].append({"name": etiqueta})
        e["issue"]["updated_at"] = TS                     # GitHub lo pone al etiquetar
    return e


def firmado(claves, d):
    nonce = secrets.token_hex(12)
    fecha = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    d = fe.canonicos(d)
    return fe.cuerpo_issue(d, nonce, fecha, fe.firmar(claves / d["autor"], pf.carga_util("DrkStrm4105/AETH3R-V3EST", d, nonce, fecha)))[1], nonce


def caso(id_, que, esperado, obtenido, info=""):
    ok = obtenido == esperado
    res.append({"id": id_, "que": que, "esperado": str(esperado), "obtenido": str(obtenido), "ok": ok, "resumen": {"por_que": str(info)[:240]}})
    print(("✔" if ok else "✘"), id_, que, "→", obtenido, "·", str(info)[:150], ("" if ok else f"   <<< ESPERADO {esperado}"))


def en_bare(*args):
    return sh(["git", "--git-dir", str(BARE), *args], TMP).stdout


def cargar_conductor(repo):
    sys.modules.pop("puerta_firma", None)
    sys.path.insert(0, str(repo / "herramientas"))
    spec = importlib.util.spec_from_file_location(f"buzon_ciclo_{repo.parent.name}", repo / "herramientas" / "buzon_ciclo.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


def main():
    claves = montar()
    acuse = {"autor": "groquilinda", "plataforma": "Grok", "entregado_por": "Groquilinda (VM propia)", "sala": "groquilinda+linde",
             "destino": f"salas/groquilinda+linde/{HILO}",
             "texto": "Acuse de V3EST-PING-20261227-V76SHFJ7 con cuerpo_sha256 61b4fe5541a0192581ef2c822673c16ddb32f77abca871d78b90ea024d6d076c."}
    cuerpo, nonce = firmado(claves, acuse)
    s = ejecutar_yaml(ev(cuerpo, APP, 10), 1)
    caso("E1", "acuse firmado vía App → publicado y cerrado", ("publicado", True), (s["resultado"], "issue close 10" in s["gh"]), s["por_que"] or s["gh"][:120])
    m2 = en_bare("show", f"main:salas/groquilinda+linde/{HILO}/0002_groquilinda.md")
    caso("E1b", "0002 en el remoto con el cuerpo_sha256 firmado", True, pf.cuerpo_sha256(acuse["texto"]) in m2)
    prueba = en_bare("show", f"main:buzon/firmas/{nonce}.txt")
    rc = -1
    if "-----BEGIN SSH SIGNATURE-----" in prueba:
        carga, firma = prueba.split("-----BEGIN SSH SIGNATURE-----", 1)
        (TMP / "re.sig").write_text("-----BEGIN SSH SIGNATURE-----" + firma, encoding="ascii", newline="\n")
        rf = TMP / "firmantes_re"
        rf.write_text(en_bare("show", f"main:{pf.REGISTRO}/firmantes_permitidos"), encoding="utf-8")
        rc = subprocess.run([pf.ssh_keygen(), "-Y", "verify", "-f", str(rf), "-I", "groquilinda", "-n", pf.NAMESPACE, "-s", str(TMP / "re.sig")],
                            input=carga.encode("utf-8"), capture_output=True).returncode
    caso("E1c", "cualquiera reverifica buzon/firmas/<nonce>.txt", 0, rc)
    caso("E1d", "el commit lleva la huella de la firma", True, "Firma: SHA256:" in en_bare("log", "-1", "--format=%B", "main"))
    s = ejecutar_yaml(ev(cuerpo, APP, 11), 2)
    caso("E2", "reenvío idéntico en otro issue → ya publicada (no duplica)", "ya_publicado", s["resultado"], s["gh"][:120])
    sin = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: hola", "texto": "hola"})
    s = ejecutar_yaml(ev(sin, APP, 12, "labeled", APP, "al-buzon"), 3)
    caso("E3", "App sin firma se etiqueta a sí misma", "rechazado", s["resultado"], s["por_que"])
    s = ejecutar_yaml(ev(sin, APP, 13, "labeled", X4, "al-buzon"), 4)
    caso("E4", "App sin firma etiquetada por X4", "rechazado", s["resultado"], s["por_que"])
    s = ejecutar_yaml(ev(sin, EXTRANA, 14), 5)
    caso("E5", "humano no autorizado → espera, con la huella del cuerpo recibido (hará falta para aprobar)", ("esperar", True),
         (s["resultado"], "huella del cuerpo recibido: sha256:" in s["gh"]), s["por_que"])
    s = ejecutar_yaml(ev(sin, X4, 15), 6)
    caso("E6", "camino de siempre de X4 (nx, sin clave) → publicado", "publicado", s["resultado"], s["por_que"])
    s = ejecutar_yaml(ev(fe.campos_md(acuse), X4, 16), 7)
    caso("E7", "[EV-2] X4 sin firma COMO groquilinda → no se publica", "esperar", s["resultado"], s["por_que"])
    otra = dict(acuse, sala="claudiana+groquilinda", destino="nuevo: Sala no autorizada")
    s = ejecutar_yaml(ev(firmado(claves, otra)[0], APP, 17), 8)
    caso("E8", "firma válida en sala no autorizada", "rechazado", s["resultado"], s["por_que"])
    c9, _ = firmado(claves, dict(acuse, texto="Otro acuse."))
    s = ejecutar_yaml(ev(c9 + "\n### Destino\n\nsalas/claudiana+delta/x\n", APP, 18), 9)
    caso("E9", "campo repetido al final", "rechazado", s["resultado"], s["por_que"])
    s = ejecutar_yaml(ev(firmado(claves, dict(acuse, texto="Con etiqueta."))[0], APP, 19, "labeled", APP, "entrega"), 10)
    caso("E10", "[RC-3/WF-1] el «labeled: entrega» de la creación no lanza run", "no arranca", s.get("job"))
    s = ejecutar_yaml(ev(cuerpo, APP, 10, "labeled", X4, "buzon-reintentar"), 11)
    caso("E11", "[RC-3] reintento tras publicar → ya publicada, sin duplicar", "ya_publicado", s["resultado"])
    s = ejecutar_yaml(ev(sin, X4, 15, "labeled", X4, "al-buzon"), 12)
    caso("E12", "[RC-4] entrega legada reetiquetada tras publicar → no duplica", "ya_publicado", s["resultado"])
    s = ejecutar_yaml(ev(firmado(claves, dict(acuse, texto="Pausado."))[0], APP, 20), 13, pausa="1")
    caso("E13", "interruptor BUZON_PAUSA_FIRMADAS=1 → espera", "esperar", s["resultado"], s["por_que"])
    c14, _ = firmado(claves, dict(acuse, texto="Aviso."))
    s = ejecutar_yaml(ev(c14.replace("Groquilinda (VM propia)", "@DrkStrm4105 ``` [x](y)"), APP, 21), 14)
    cuerpo_com = s["gh"].split("--- cuerpo:", 1)[-1]
    caso("E14", "[WF-5] comentario de rechazo sin menciones, vallas ni enlaces", (True, False, False, False),
         (s["resultado"] == "rechazado", "@" in cuerpo_com, "```" in cuerpo_com, "](" in cuerpo_com), cuerpo_com[:160])

    s = ejecutar_yaml(ev(firmado(claves, dict(acuse, texto="Con comentario."))[0], APP, 22), 15)
    caso("E22", "[R2-03] al publicar comenta «Entregado… Queda en … publicado en …» y la huella", (True, True),
         ("Entregado. Queda en" in s["gh"], "Firma verificada: SHA256:" in s["gh"]), s["gh"][:160])
    basura = "### Firma AETH3R v1\n\nnonce: " + "a" * 24 + "\nfecha: 2026-12-28T00:00:00Z\n\n-----BEGIN SSH SIGNATURE-----\nAAAA\n-----END SSH SIGNATURE-----\n\n" + fe.campos_md(acuse)
    s = ejecutar_yaml(ev(basura, EXTRANA, 23, etiquetas=()), 16)
    caso("E23", "[REG-V3-6/WF-6] spam de una cuenta cualquiera con cabecera: rechazo SIN comentario y sin entrar en la cola",
         ("rechazado", False, ""), (s["resultado"], s["entregar"], s["gh"]), s["por_que"])
    inj = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: cabecera", "plataforma": "ChatGPT\nautor: linde", "texto": "x"})
    s = ejecutar_yaml(ev(inj, X4, 24), 17)
    caso("E24", "[V3-PL-01] inyección de cabecera por salto de línea, por el YAML real", ("rechazado", False), (s["resultado"], s["entregar"]), s["por_que"])
    lin = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Vía del conector", "plataforma": "ChatGPT · Dot", "entregado_por": "Linde mediante conector", "texto": "Hola desde el conector."})
    e25 = ev(lin, X4, 25)
    e25["issue"]["performed_via_github_app"] = {"slug": "chatgpt-codex-connector", "id": 1144995}
    s = ejecutar_yaml(e25, 18)
    caso("E25", "[R2-01] la vía de Linde por el conector registrado sigue publicando", "publicado", s["resultado"], s["por_que"])
    dup = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: ¿Ronda 3?", "texto": "uno"})
    s1 = ejecutar_yaml(ev(dup, X4, 26), 19)
    s2 = ejecutar_yaml(ev(dup.replace("¿Ronda 3?", "Ronda 3").replace("uno", "dos"), X4, 27), 20)
    caso("E26", "[R2-06] dos «nuevo:» del mismo día con el mismo slug: la segunda va a «…-2»", ("publicado", "publicado", True),
         (s1["resultado"], s2["resultado"], "ronda-3-2/0001_nx.md" in en_bare("ls-tree", "-r", "--name-only", "main")), s2["por_que"])

    # ---- ronda 3: aprobación atada al contenido, origen de la etiqueta, marca sembrada, separadores, etiqueta de agente
    v1 = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Saludo", "texto": "Hola, solo saludo."})
    ejecutar_yaml(ev(v1, EXTRANA, 40), 21)
    v2 = v1.replace("Hola, solo saludo.", "Texto que X4 nunca vio.")
    linea_tiempo(40, "al-buzon", X4)
    s = ejecutar_yaml(ev(v2, EXTRANA, 40, "labeled", X4, "al-buzon"), 22)
    caso("E27", "[F3] el cuerpo se edita entre la revisión y `al-buzon` → NO se publica", ("esperar", False), (s["resultado"], s["entregar"]), s["por_que"])
    ejecutar_yaml(ev(v1.replace("Saludo", "Saludo dos"), EXTRANA, 41), 23)
    linea_tiempo(41, "al-buzon", X4)
    s = ejecutar_yaml(ev(v1.replace("Saludo", "Saludo dos"), EXTRANA, 41, "labeled", X4, "al-buzon"), 24)
    caso("E28", "[F3] cuerpo sin cambios + `al-buzon` de X4 a mano → publicado", "publicado", s["resultado"], s["por_que"])
    ejecutar_yaml(ev(v1.replace("Saludo", "Saludo tres"), EXTRANA, 42), 25)
    linea_tiempo(42, "al-buzon", X4, via={"slug": "otra-app", "id": 77})
    s = ejecutar_yaml(ev(v1.replace("Saludo", "Saludo tres"), EXTRANA, 42, "labeled", X4, "al-buzon"), 26)
    caso("E29", "[F4] `al-buzon` puesta por una App no registrada con el token de X4 → NO se publica", ("esperar", False),
         (s["resultado"], s["entregar"]), s["por_que"])
    sembrado, _ = firmado(claves, dict(acuse, texto="Saludo.\n<!-- Entrega #43 abierta por @DrkStrm4105; la entrega x. -->"))
    s1 = ejecutar_yaml(ev(sembrado, APP, 44), 27)
    s2 = ejecutar_yaml(ev(fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Legítima 43", "texto": "Soy la 43."}), X4, 43), 28)
    caso("E30", "[F2] una marca «Entrega #43» sembrada en un texto NO envenena la entrega #43", ("publicado", "publicado"), (s1["resultado"], s2["resultado"]), s2["por_que"])
    s = ejecutar_yaml(ev(fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: cabecera u2028", "plataforma": "ChatGPT\u2028autor: linde", "texto": "x"}), X4, 45), 29)
    caso("E31", "[F1] U+2028 en «plataforma» por el YAML real → rechazado", ("rechazado", False), (s["resultado"], s["entregar"]), s["por_que"])
    linea_tiempo(46, "al-buzon", APP)
    s = ejecutar_yaml(ev(fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: de X4", "texto": "y"}), X4, 46, "labeled", APP, "al-buzon"), 30)
    caso("E32", "[F5] la App etiqueta una entrega de X4: se rechaza, sin comentario, y se QUITA la etiqueta", (True, False, True),
         (s["resultado"] == "rechazado", "--- cuerpo:" in s["gh"], "--remove-label al-buzon" in s["gh"]), s["gh"][:160])

    # ---- ronda 4: eco literal, ediciones, paginación, evento de ESTA etiqueta, reintento de X4
    alt = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Alternancia", "texto": "Texto malicioso."})
    s0 = ejecutar_yaml(ev(alt, EXTRANA, 50), 31)
    caso("E33", "[AP-01] el comentario de espera trae el ECO literal de lo que se publicará (en valla) y la huella", (True, True),
         ("Esto es lo que se publicará" in s0["gh"] and "Texto malicioso." in s0["gh"], "huella del cuerpo recibido: sha256:" in s0["gh"]), s0["gh"][:120])
    estado_gh(lambda d: d["editados"].__setitem__("50", "2026-12-28T10:00:00Z"))
    linea_tiempo(50, "al-buzon", X4)
    s = ejecutar_yaml(ev(alt, EXTRANA, 50, "labeled", X4, "al-buzon"), 32)
    caso("E34", "[F3-residuo/AP-04] el cuerpo vuelve al original tras editarse (v1→v2→v1): NO se publica", ("esperar", False),
         (s["resultado"], s["entregar"]), s["por_que"])
    pag = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Paginación", "texto": "Página."})
    estado_gh(lambda d: d["comments"].setdefault("51", []).extend({"user": {"login": "alguien-cualquiera", "id": 4242}, "body": f"ruido {i}"} for i in range(120)))
    ejecutar_yaml(ev(pag, EXTRANA, 51), 33)
    linea_tiempo(51, "al-buzon", X4)
    estado_gh(lambda d: d["events"]["51"].extend({"event": "renamed", "actor": {"login": "alguien-cualquiera"}} for _ in range(130)))
    linea_tiempo(51, "al-buzon", X4, via={"slug": "otra-app", "id": 77}, ts="2026-12-28T10:00:05Z")
    s = ejecutar_yaml(ev(pag, EXTRANA, 51, "labeled", X4, "al-buzon"), 34)
    caso("E35", "[N7/AP-03] 120 comentarios y 130 eventos de relleno; la etiqueta MÁS RECIENTE la pone una App con el token de X4 → no",
         ("esperar", False), (s["resultado"], s["entregar"]), s["por_que"])
    estado_gh(lambda d: d["events"]["51"].append({"event": "labeled", "label": {"name": "buzon-reintentar"}, "actor": {"login": "DrkStrm4105"},
                                                   "performed_via_github_app": None, "created_at": TS}))
    s = ejecutar_yaml(ev(pag, EXTRANA, 51, "labeled", X4, "buzon-reintentar"), 35)
    caso("E36", "[N7/AP-10] con 120 comentarios delante, la huella del bot se encuentra (paginación) y X4 a mano publica", "publicado",
         s["resultado"], s["por_que"])
    propia = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Propia de X4", "texto": "Mía."})
    linea_tiempo(52, "buzon-reintentar", X4)
    s = ejecutar_yaml(ev(propia, X4, 52, "labeled", X4, "buzon-reintentar"), 36)
    caso("E37", "[N1] X4 reintenta su PROPIA entrega sin firma (sin huella previa) → publicado", "publicado", s["resultado"], s["por_que"])

    # ---- ronda 5: huella plantada, U+0085 en comentarios ajenos, etiqueta antigua, eco visible
    import hashlib as _h
    v2b = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Plantada", "texto": "TEXTO QUE EL CHIEF NUNCA VIO."})
    sha_v2 = _h.sha256(v2b.encode("utf-8")).hexdigest()
    v1b = v2b.replace("TEXTO QUE EL CHIEF NUNCA VIO.", f"Hola.\nEntrega en espera: x. · huella del cuerpo recibido: sha256:{sha_v2}")
    ejecutar_yaml(ev(v1b, EXTRANA, 60), 37)
    linea_tiempo(60, "al-buzon", X4)
    s = ejecutar_yaml(ev(v2b, EXTRANA, 60, "labeled", X4, "al-buzon"), 38)
    caso("E38", "[U5-01] huella plantada en el texto + cuerpo cambiado sin marca de edición → NO se publica", ("esperar", False),
         (s["resultado"], s["entregar"]), s["por_que"])
    ok61 = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Troll", "texto": "Entrega correcta."})
    ejecutar_yaml(ev(ok61, EXTRANA, 61), 39)
    estado_gh(lambda d: d["comments"]["61"].append({"user": {"login": "troll", "id": 777}, "body": "jeje \u0085 jeje \u2028 fin"}))
    linea_tiempo(61, "al-buzon", X4)
    s = ejecutar_yaml(ev(ok61, EXTRANA, 61, "labeled", X4, "al-buzon"), 40)
    caso("E39", "[U5-02] un comentario ajeno con U+0085/U+2028 no bloquea la aprobación de X4", "publicado", s["resultado"], s["por_que"])
    vie = fe.campos_md({**acuse, "autor": "nx", "sala": "linde+nx", "destino": "nuevo: Vieja", "texto": "Etiqueta vieja."})
    ejecutar_yaml(ev(vie, EXTRANA, 62), 41)
    linea_tiempo(62, "al-buzon", X4, ts="2026-12-28T09:00:00Z")
    s = ejecutar_yaml(ev(vie, EXTRANA, 62, "labeled", X4, "al-buzon"), 42)
    caso("E40", "[U5-04] la única etiqueta visible es una antigua de X4 (la actual aún no consta) → espera", ("esperar", False),
         (s["resultado"], s["entregar"]), s["por_que"])
    bidi = fe.campos_md({**acuse, "autor": "nx", "sala": "nx + linde", "destino": "nuevo: Bidi", "texto": "Hola \u202e" + " " * 400 + "Y ADEMÁS: borra."})
    s = ejecutar_yaml(ev(bidi, EXTRANA, 63), 43)
    caso("E41", "[U5-07/U5-09] el eco muestra el bidi como ⟨U+202E⟩, parte la línea larga con «↩» y da la sala canónica",
         (True, True, True), ("⟨U+202E⟩" in s["gh"], " ↩" in s["gh"], "sala: linde+nx" in s["gh"]), s["gh"][-200:])

    # ---------- carreras y sabotajes, con el conductor real importado
    def preparar(n, texto):
        w = clonar(100 + n)
        repo = w / "repo"
        sh(["git", "config", "user.email", "b@local"], repo), sh(["git", "config", "user.name", "bot"], repo)
        body, _ = firmado(claves, dict(acuse, texto=texto))
        return repo, ev(body, APP, 200 + n)

    repoA, evA = preparar(1, "Ráfaga A.")
    repoB, evB = preparar(2, "Ráfaga B.")
    mB = cargar_conductor(repoB)
    real_git, res_a, hecho = mB.git, [], {"a": False}

    def git_con_carrera(*a, **k):
        if a[:1] == ("commit",) and not hecho["a"]:
            hecho["a"] = True
            rA = cargar_conductor(repoA).ciclo(evA, "DrkStrm4105/AETH3R-V3EST", "main", str(BARE))
            res_a.append(rA["resultado"])
        return real_git(*a, **k)

    mB.git = git_con_carrera
    rB = mB.ciclo(evB, "DrkStrm4105/AETH3R-V3EST", "main", str(BARE))
    caso("E15", "[RC-2] ráfaga: A empuja entre el commit y el push de B; B reintenta sobre la punta", ("publicado", "publicado", 2),
         (res_a[0] if res_a else None, rB["resultado"], rB.get("intento")), rB.get("por_que"))
    repoS, evS = preparar(3, "Sabotaje.")
    mS = cargar_conductor(repoS)
    gS = mS.git

    def git_sabotaje(*a, **k):
        if a[:1] == ("add",):
            (repoS / "herramientas" / "foro.py").write_text("# saboteado\n", encoding="utf-8")
        return gS(*a, **k)

    mS.git = git_sabotaje
    rS = mS.ciclo(evS, "DrkStrm4105/AETH3R-V3EST", "main", str(BARE))
    caso("E16", "[WF-3/V31-06] un paso toca herramientas/: se publica SOLO lo del foro y herramientas/ queda intacto en el remoto",
         ("publicado", True), (rS["resultado"], "saboteado" not in en_bare("show", "main:herramientas/foro.py")), rS.get("motivos"))
    repoX, evX = preparar(4, "Ejecutable.")
    mX = cargar_conductor(repoX)
    gX = mX.git

    def git_ejecutable(*a, **k):
        r = gX(*a, **k)
        if a[:1] == ("add",):
            (repoX / "buzon" / "x.sh").write_text("echo\n", encoding="utf-8")
            gX("add", "buzon/x.sh")
            gX("update-index", "--chmod=+x", "buzon/x.sh")
        return r

    mX.git = git_ejecutable
    rX = mX.ciclo(evX, "DrkStrm4105/AETH3R-V3EST", "main", str(BARE))
    caso("E17", "[WF-4] archivo nuevo ejecutable (100755) en buzon/: la guardia bloquea", "error", rX["resultado"], rX.get("motivos"))
    os.environ["PUSH_URL"] = "https://x-access-token:SECRETO@github.com/x/y.git"
    caso("E18", "[WF-8] el entorno de lo que analiza la entrega no lleva el token", False, "PUSH_URL" in mX.env_limpio())
    os.environ.pop("PUSH_URL")

    final = TMP / "final"
    sh(["git", "clone", "-q", str(BARE), str(final)], TMP)
    v = sh([sys.executable, "-B", "-X", "utf8", "herramientas/foro.py", "verificar"], final)
    caso("E19", "foro.py verificar sobre el remoto final", 0, v.returncode, (v.stdout + v.stderr).strip()[-90:])
    log = en_bare("log", "--oneline", "main").strip().splitlines()
    caso("E20", "commits: inicial + E1 + E6 + E22 + E25 + E26×2 + E28 + E30×2 + ráfaga A + ráfaga B + E16 + E36 + E37 + E39, nada más", 16, len(log), " | ".join(l[:40] for l in log))
    diff = en_bare("diff", "--name-status", f"{log[-1].split()[0]}", "main")
    caso("E21", "[foro.yml] desde el inicial solo hay archivos AÑADIDOS en buzon/ y salas/", True,
         bool(diff.strip()) and all(l.startswith("A\t") and l.split("\t", 1)[1].startswith(("buzon/", "salas/")) for l in diff.strip().splitlines()),
         diff.strip()[:200])
    bien = sum(x["ok"] for x in res)
    (AQUI / "e2e_resultados.json").write_text(json.dumps({"version": "v3", "fecha_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "copia_aislada": str(TMP), "total": len(res), "bien": bien, "casos": res}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{bien}/{len(res)} como se esperaba · copia en {TMP}")
    return 0 if bien == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
