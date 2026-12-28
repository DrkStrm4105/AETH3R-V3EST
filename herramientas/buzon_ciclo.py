#!/usr/bin/env python3
"""Conductor del buzón · PROPUESTA v3.4. Iría a herramientas/buzon_ciclo.py y lo llama el workflow.

Dos modos:
  --filtro   (job «filtro», sin cola): evalúa la entrega sobre el checkout y decide. Si no hay nada que
             publicar, responde (o calla, si quien abre no es conocido: así el spam no gasta comentarios
             del bot ni plazas de la cola). Solo «publicar» pasa al job serializado.
  (normal)   (job «entregar», en cola): hasta 3 intentos, siempre sobre la PUNTA de la rama:
             fetch + reset → puerta → ¿ya publicada? → buzon_desde_issue.py real (sin secretos en su
             entorno) → prueba de firma → foro.py verificar → guardia (solo archivos NUEVOS 100644 en
             buzon/ y salas/) → commit → push; si el push se rechaza, vuelve a empezar.
Escribe en --salida: comentario.md (saneado) y resultado.json; en GITHUB_OUTPUT: resultado, decision.
resultado ∈ publicado | ya_publicado | esperar | rechazado | error   (sale con 1 si error)
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
import puerta_firma as pf  # noqa: E402

SILENCIOSOS = ("evento que no entrega", "etiqueta que no entrega", "sin la etiqueta «entrega»")


def env_limpio(**extra):
    e = pf.env_sin_secretos()
    e.update({"PYTHONDONTWRITEBYTECODE": "1"}, **extra)
    return e


def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, env=env_limpio())
    if check and r.returncode:
        raise RuntimeError(f"git {args[0]} falló: {r.stderr.decode('utf-8', 'replace')[-200:]}")
    return r


def sanear(texto):
    """Para comentarios públicos: sin menciones, sin vallas de código, sin HTML, sin enlaces, una línea."""
    t = str(texto).replace("\r", " ").replace("\n", " ")
    for a, b in (("@", "＠"), ("`", "ˋ"), ("~", "∼"), ("<", "‹"), (">", "›"), ("[", "⟦"), ("]", "⟧")):
        t = t.replace(a, b)
    return t[:300]


def guardia():
    """(bien, malos): solo archivos NUEVOS 100644 bajo buzon/ o salas/, y al menos uno."""
    partes = git("diff", "--cached", "--no-renames", "--raw", "-z").stdout.split(b"\0")
    entradas = [(partes[i].decode("utf-8", "replace"), partes[i + 1].decode("utf-8", "replace")) for i in range(0, len(partes) - 1, 2)]
    malos = [f"{m} {p}" for m, p in entradas
             if not (re.fullmatch(r":000000 100644 0+ [0-9a-f]+ A", m) and p.startswith(("buzon/", "salas/")) and ".." not in p.split("/"))]
    return bool(entradas) and not malos, malos


RE_MARCA = re.compile(r"<!-- Entrega #(\d+) abierta por @[A-Za-z0-9-]+(?:\[bot\])?; ")


def marca_en_buzon(num):
    """¿Este issue ya se publicó? Índice buzon/entregas/<num>.txt (lo escribe este conductor) y, para las
    entregas anteriores al índice, SOLO la línea 3 de cada buzon/*.md (donde buzon_desde_issue escribe la
    marca). Nunca el texto: una marca sembrada en un mensaje no envenena números de issue."""
    if (RAIZ / "buzon" / "entregas" / f"{num}.txt").exists():
        return True
    for p in (RAIZ / "buzon").glob("*.md"):
        lineas = p.read_text(encoding="utf-8", errors="replace").split("\n", 3)
        m = RE_MARCA.match(lineas[2]) if len(lineas) > 2 else None
        if m and int(m.group(1)) == num:
            return True
    return False


def huella_cuerpo(ev):
    return hashlib.sha256(((ev.get("issue") or {}).get("body") or "").replace("\r\n", "\n").encode("utf-8")).hexdigest()


def gh(*args):
    # BUZON_GH_JSON solo para pruebas locales (p. ej. un gh simulado en Windows); en Actions es «gh».
    base = json.loads(os.environ["BUZON_GH_JSON"]) if os.environ.get("BUZON_GH_JSON") else ["gh"]
    r = subprocess.run([*base, *args], capture_output=True, timeout=60)
    if r.returncode:
        raise RuntimeError(f"gh {args[1] if len(args) > 1 else ''} falló")
    return r.stdout.decode("utf-8")


def gh_lista(ruta):
    """TODAS las páginas de un listado REST, un objeto por línea (gh api --paginate --jq '.[]')."""
    # split("\n") y no splitlines(): U+0085/U+2028 dentro de una cadena JSON no son fin de objeto
    items = [json.loads(l) for l in gh("api", "--paginate", ruta, "--jq", ".[]").split("\n") if l.strip()]
    if not all(isinstance(x, dict) for x in items):
        raise RuntimeError("respuesta inesperada de la API")
    return items


def editado_alguna_vez(repo, num):
    dueno, nombre = repo.split("/", 1)
    q = "query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){issue(number:$n){lastEditedAt}}}"
    out = gh("api", "graphql", "-f", f"query={q}", "-F", f"o={dueno}", "-F", f"r={nombre}", "-F", f"n={num}",
             "--jq", ".data.repository.issue.lastEditedAt").strip()
    if out == "null":
        return False
    try:
        dt.datetime.strptime(out, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise RuntimeError("respuesta de lastEditedAt no reconocida")
    return True


BOT_ID = 41898282                                    # github-actions[bot]
RE_HUELLA_BOT = re.compile(r"Entrega en espera: [^\n]*?· huella del cuerpo recibido: sha256:([0-9a-f]{64})")


def valla_para(texto):
    racha = max([len(m.group(0)) for m in re.finditer(r"`+", texto)] or [0])
    return "`" * max(3, racha + 1)


def visible(t):
    """Para el eco: invisibles, bidi y controles se muestran como ⟨U+XXXX⟩; las líneas largas se parten
    con «↩» (así no se esconde nada a la derecha del bloque)."""
    t = "".join(c if c in "\n\t" or not pf.CONTROLES.match(c) else f"⟨U+{ord(c):04X}⟩" for c in t)
    salida = []
    for l in t.split("\n"):
        while len(l) > 160:
            salida.append(l[:160] + " ↩")
            l = l[160:]
        salida.append(l)
    return "\n".join(salida)


def eco(v, ev):
    """Lo que se publicará, dentro de una valla que el contenido no puede cerrar."""
    d = pf.parsear(((ev.get("issue") or {}).get("body") or ""))
    d["sala"], _ = pf.sala_canonica(d.get("sala", ""))
    cuerpo = "".join(f"{k}: {d.get(k, '').strip()}\n" for k in ("autor", "plataforma", "entregado_por", "sala", "destino"))
    texto = d.get("texto", "").rstrip("\n")
    cuerpo += f"\n{texto}\n"
    cuerpo = visible(cuerpo)
    f = valla_para(cuerpo)
    nota = f"({len(texto.encode('utf-8'))} bytes de texto, {texto.count(chr(10)) + 1} líneas; ⟨U+…⟩ y «↩» son marcas del eco, no del texto"
    if d.get("destino", "").lower().startswith("nuevo:"):
        nota += "; si hoy ya existe un hilo con ese título, se le añade « 2»"
    return f"{f}text\n{cuerpo}{f}\n{nota})"


def aprobacion_valida(ev, repo):
    """Camino sin firma por etiqueta. (ok, motivo). Falla cerrado si la API no responde.
      1. El cuerpo no se ha editado NUNCA (lastEditedAt): lo aprobado es lo que se recibió.
      2. Si el issue no es de un humano autorizado: su cuerpo coincide con la PRIMERA huella anotada por
         github-actions[bot] junto al eco literal (lo que el chief revisa).
      3. El evento «labeled» MÁS RECIENTE de esa etiqueta es de quien manda el evento, no anterior a este
         evento, y no lo puso una App salvo las de apps_para_aprobar.txt (vacía por defecto)."""
    issue = ev.get("issue") or {}
    num = issue.get("number")
    try:
        humanos = pf.registro_pares("humanos_autorizados.txt", RAIZ)
        aprobadoras = pf.registro_pares("apps_para_aprobar.txt", RAIZ, obligatorio=False)
    except pf.RegistroMalo as e:
        return False, f"registro mal formado: {e}"
    try:
        if editado_alguna_vez(repo, num):
            return False, "el cuerpo se editó después de abrirse: abre una entrega nueva"
        u = issue.get("user") or {}
        if (u.get("login"), u.get("id")) not in humanos:
            com = gh_lista(f"repos/{repo}/issues/{num}/comments?per_page=100")
            huellas = [m.group(1) for c in com
                       if (c.get("user") or {}).get("id") == BOT_ID
                       for m in [RE_HUELLA_BOT.fullmatch((c.get("body") or "").split("\n", 1)[0])] if m]
            if not huellas:
                return False, "no consta la huella del cuerpo recibido; abre la entrega de nuevo"
            if huellas[0] != huella_cuerpo(ev):
                return False, "el cuerpo no es el que se recibió: el chief aprobó otro contenido. Abre una entrega nueva"
        eventos = gh_lista(f"repos/{repo}/issues/{num}/events?per_page=100")
    except Exception:
        return False, "no se pudo comprobar la aprobación en GitHub; vuelve a intentarlo con `buzon-reintentar`"
    etiqueta, actor = (ev.get("label") or {}).get("name"), (ev.get("sender") or {}).get("login")
    de_esta = [e for e in eventos if e.get("event") == "labeled" and (e.get("label") or {}).get("name") == etiqueta]
    if not de_esta:
        return False, "todavía no consta en la línea de tiempo quién puso la etiqueta; reinténtalo en un momento"
    ult = max(de_esta, key=lambda e: (e.get("created_at") or "", e.get("id") or 0))
    empatados = [e for e in de_esta if (e.get("created_at") or "") == (ult.get("created_at") or "")]
    if any(e.get("performed_via_github_app") is not None and not (isinstance(e.get("performed_via_github_app"), dict)
           and (e["performed_via_github_app"].get("slug"), e["performed_via_github_app"].get("id")) in aprobadoras) for e in empatados):
        return False, "la etiqueta la puso una App en nombre del chief: aprobar es un gesto a mano"
    if (ult.get("actor") or {}).get("login") != actor:
        return False, "la etiqueta más reciente no la puso quien manda este evento"
    try:
        t_ev = dt.datetime.strptime(ult.get("created_at") or "", "%Y-%m-%dT%H:%M:%SZ")
        t_is = dt.datetime.strptime(issue.get("updated_at") or "", "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False, "no se pudo fechar la etiqueta; reinténtalo en un momento"
    if t_ev < t_is - dt.timedelta(seconds=2):
        return False, "el último evento de la etiqueta es anterior a este; reinténtalo en un momento"
    via = ult.get("performed_via_github_app")
    if via is not None and not (isinstance(via, dict) and (via.get("slug"), via.get("id")) in aprobadoras):
        return False, "la etiqueta la puso una App en nombre del chief: aprobar es un gesto a mano"
    return True, ""


def prueba_con_mismo_cuerpo(v):
    """¿Es un reenvío IDÉNTICO (todos los campos firmados) de una entrega ya publicada?"""
    nonce, sha, firmas = v.get("nonce"), v.get("cuerpo_sha256"), RAIZ / "buzon" / "firmas"
    if not (nonce and sha and firmas.is_dir()):
        return False
    d = v.get("datos") or {}
    for p in firmas.glob("*.txt"):
        if p.name.lower() != f"{nonce}.txt":
            continue
        try:
            obj = json.loads(p.read_text(encoding="utf-8", errors="replace").split("\n", 2)[1])
        except (IndexError, ValueError):
            return False
        return obj.get("cuerpo_sha256") == sha and all(obj.get(k) == d.get(k, "").strip() for k in
                                                           ("autor", "plataforma", "entregado_por", "sala", "destino"))
    return False


def conocido(ev, v=None):
    """Quien abre es un humano autorizado o un transporte registrado, la etiqueta la pone un humano
    autorizado, o la entrega trae firma VÁLIDA (el spam no puede firmar)."""
    if v and v.get("estado") == "firmada_ok":
        return True
    try:
        humanos = pf.registro_pares("humanos_autorizados.txt", RAIZ)
        transportes = pf.registro_pares("transportes_autorizados.txt", RAIZ, obligatorio=False)
    except pf.RegistroMalo:
        return True                                          # que el chief vea el motivo del registro roto
    issue = ev.get("issue") or {}
    u, s = issue.get("user") or {}, ev.get("sender") or {}
    return (u.get("login"), u.get("id")) in humanos | transportes or (s.get("login"), s.get("id")) in humanos


def comentario_de(v, res, ev=None):
    if res == "rechazado":
        return "No se ha publicado nada.\n\n" + "\n".join(f"- {sanear(m)}" for m in (v.get("motivos") or [v["por_que"]]))
    if res == "esperar" and v["por_que"] not in SILENCIOSOS:
        com = f"Entrega en espera: {sanear(v['por_que'])}."
        if ev is not None and v.get("estado") == "sin_firma" and "al-buzon" in v["por_que"]:
            e = eco(v, ev)
            if len(e) > 60000:
                com += "\n\nDemasiado larga para aprobarla con etiqueta: que el chief la publique abriéndola él."
            else:
                # la huella va en la PRIMERA línea, que escribe el bot y no contiene nada del autor
                com = (com.rstrip(".") + f". · huella del cuerpo recibido: sha256:{huella_cuerpo(ev)}\n\n"
                       "Esto es lo que se publicará si el chief pone `al-buzon` (revisad esto, no la vista del issue; "
                       "si el cuerpo se edita, la etiqueta ya no vale):\n\n" + e)
        return com
    return None


def filtro(ev, repo):
    v = pf.resolver(ev, repo, RAIZ, pausa_firmadas=os.environ.get("PAUSA_FIRMADAS") == "1")
    base = {"estado": v["estado"], "decision": v["decision"], "por_que": v["por_que"], "motivos": v.get("motivos", [])}
    sender = ev.get("sender") or {}
    if ev.get("action") == "labeled" and pf.es_agente(sender) and v["estado"] != "firmada_ok":
        # un agente puso una etiqueta que no le corresponde: se quita y no se gasta un comentario público
        return {**base, "decision": "rechazar", "resultado": "rechazado", "quitar_etiqueta": (ev.get("label") or {}).get("name")}
    num = (ev.get("issue") or {}).get("number")
    if v["decision"] == "publicar" and isinstance(num, int) and marca_en_buzon(num):
        return {**base, "decision": "esperar", "resultado": "ya_publicado",
                "comentario": "Esta entrega ya estaba publicada; no se repite." if conocido(ev, v) else None}
    if v["decision"] == "publicar" and v["estado"] == "sin_firma" and ev.get("action") == "labeled":
        ok, motivo = aprobacion_valida(ev, repo)
        if not ok:
            return {**base, "decision": "esperar", "por_que": motivo, "resultado": "esperar",
                    "comentario": f"Entrega en espera: {sanear(motivo)}."}
    if v["decision"] == "publicar":
        return {**base, "resultado": "pasa"}
    if v["estado"] == "rechazada" and prueba_con_mismo_cuerpo(v):
        if not conocido(ev, v):
            return {**base, "resultado": "rechazado"}
        return {**base, "decision": "esperar", "resultado": "ya_publicado", "comentario": "Esta entrega ya estaba publicada; no se repite."}
    res = "rechazado" if v["decision"] == "rechazar" else "esperar"
    huella_pendiente = res == "esperar" and v["estado"] == "sin_firma" and "al-buzon" in v["por_que"]
    hablar = conocido(ev, v) or huella_pendiente               # la huella hace falta para poder aprobar luego
    return {**base, "resultado": res, "comentario": comentario_de(v, res, ev) if hablar else None}


def ciclo(ev, repo, rama, remoto, intentos=3, sincronizar=True):
    num = int(((ev.get("issue") or {}).get("number")) or 0)
    pausa = os.environ.get("PAUSA_FIRMADAS") == "1"
    ultimo = {}
    for intento in range(1, intentos + 1):
        if sincronizar:
            git("fetch", "-q", remoto if not remoto.startswith("http") else "origin", rama)
            git("reset", "-q", "--hard", "FETCH_HEAD")
            git("clean", "-qfd")
        v = pf.resolver(ev, repo, RAIZ, pausa_firmadas=pausa)
        ultimo = {"intento": intento, "estado": v["estado"], "decision": v["decision"], "por_que": v["por_que"],
                  "motivos": v.get("motivos", []), "huella": v.get("huella")}
        if v["estado"] == "rechazada" and prueba_con_mismo_cuerpo(v):
            return {**ultimo, "resultado": "ya_publicado", "comentario": "Esta entrega ya estaba publicada; no se repite."}
        if v["decision"] != "publicar":
            res = "rechazado" if v["decision"] == "rechazar" else "esperar"
            return {**ultimo, "resultado": res, "comentario": comentario_de(v, res)}
        if marca_en_buzon(num):
            return {**ultimo, "resultado": "ya_publicado", "comentario": "Esta entrega ya estaba publicada; no se repite."}

        with tempfile.TemporaryDirectory() as tmp:
            evp = pathlib.Path(tmp) / "evento.json"
            evp.write_text(json.dumps(ev, ensure_ascii=False), encoding="utf-8")
            out = pathlib.Path(tmp) / "out"
            subprocess.run([sys.executable, "-B", str(RAIZ / "herramientas" / "buzon_desde_issue.py"), str(evp)],
                           cwd=RAIZ, capture_output=True, env=env_limpio(BUZON_SALIDA=tmp, GITHUB_OUTPUT=str(out)))
            ok = "ok=true" in (out.read_text(encoding="utf-8") if out.exists() else "")
            leer = lambda n: (pathlib.Path(tmp) / n).read_text(encoding="utf-8") if (pathlib.Path(tmp) / n).exists() else ""
            com_buzon, msg = leer("comentario.md"), leer("commit_msg.txt")
        if not ok or not com_buzon.startswith("Entregado."):
            git("reset", "-q", "--hard", "HEAD"), git("clean", "-qfd")
            detalle = sanear(com_buzon.strip().splitlines()[0] if com_buzon.strip() else "sin detalle")
            return {**ultimo, "resultado": "rechazado" if not ok else "error",
                    "comentario": f"No se ha publicado nada: el buzón no pudo procesar la entrega ({detalle})."}
        rutas = re.findall(r"`([^`]+)`", com_buzon)
        (RAIZ / "buzon" / "entregas").mkdir(parents=True, exist_ok=True)
        with open(RAIZ / "buzon" / "entregas" / f"{num}.txt", "x", encoding="utf-8", newline="\n") as f:
            f.write(f"issue #{num} · {rutas[1] if len(rutas) >= 2 else ''}\n")
        if v["estado"] == "firmada_ok":
            (RAIZ / "buzon" / "firmas").mkdir(parents=True, exist_ok=True)
            with open(RAIZ / "buzon" / "firmas" / f"{v['nonce']}.txt", "x", encoding="utf-8", newline="\n") as f:
                f.write(v["prueba"])
            msg = msg.rstrip("\n") + f"\nFirma: {v['huella']} · nonce {v['nonce']}\n"
        ver = subprocess.run([sys.executable, "-B", str(RAIZ / "herramientas" / "foro.py"), "verificar"], cwd=RAIZ,
                             capture_output=True, env=env_limpio())
        git("add", "--", "buzon", "salas")            # solo se prepara lo del foro; la guardia lo confirma
        bien, malos = guardia()
        if ver.returncode or not bien:
            git("reset", "-q", "--hard", "HEAD"), git("clean", "-qfd")
            return {**ultimo, "resultado": "error", "motivos": malos[:5],
                    "comentario": "No se guardó: la verificación del foro o la guardia de solo-añadir lo impidieron."}
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8", suffix=".txt") as f:
            f.write(msg or f"buzón: entrega #{num}\n")
        git("commit", "-q", "-F", f.name)
        os.unlink(f.name)
        push = subprocess.run(["git", "push", "-q", remoto, f"HEAD:{rama}"], cwd=RAIZ, capture_output=True)
        if push.returncode == 0:
            com = "Entregado." + (f" Queda en `{sanear(rutas[0])}` y publicado en `{sanear(rutas[1])}`." if len(rutas) >= 2 else "")
            if v["estado"] == "firmada_ok":
                com += f"\n\nFirma verificada: {v['huella']} · nonce {v['nonce']}."
            return {**ultimo, "resultado": "publicado", "comentario": com}
        err = push.stderr.decode("utf-8", "replace")
        carrera = any(x in err for x in ("non-fast-forward", "fetch first", "stale info", "cannot lock ref"))
        ultimo["push"] = "carrera" if carrera else "rechazado"
        if not carrera:
            return {**ultimo, "resultado": "error",
                    "comentario": f"No se guardó: el repositorio rechazó el envío ({sanear(err.strip().splitlines()[-1] if err.strip() else 'sin detalle')}). "
                                  "Un colaborador puede reintentarlo con la etiqueta `buzon-reintentar`."}
    return {**ultimo, "resultado": "error",
            "comentario": "No se guardó tras 3 intentos: otras entregas llegaban a la vez. Un colaborador puede reintentarlo con la "
                          "etiqueta `buzon-reintentar` (la firma sigue valiendo: su plazo se mide desde la creación del issue)."}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("evento")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "DrkStrm4105/AETH3R-V3EST"))
    ap.add_argument("--rama", default=os.environ.get("RAMA", "main"))
    ap.add_argument("--remoto", default=os.environ.get("PUSH_URL", "origin"))
    ap.add_argument("--salida", default=".")
    ap.add_argument("--filtro", action="store_true")
    ap.add_argument("--sin-sincronizar", action="store_true")
    a = ap.parse_args()
    ev = json.loads(pathlib.Path(a.evento).read_text(encoding="utf-8"))
    out = pathlib.Path(a.salida)
    out.mkdir(parents=True, exist_ok=True)
    try:
        r = filtro(ev, a.repo) if a.filtro else ciclo(ev, a.repo, a.rama, a.remoto, sincronizar=not a.sin_sincronizar)
    except Exception as e:
        r = {"resultado": "error", "decision": "rechazar", "comentario": f"Error interno del buzón ({type(e).__name__}); no se guardó nada."}
    com = r.pop("comentario", None)
    if com:
        (out / "comentario.md").write_text(com.rstrip("\n") + "\n", encoding="utf-8")
    quitar = r.pop("quitar_etiqueta", None)
    if quitar in pf.ETIQUETAS_QUE_DECIDEN:
        (out / "quitar_etiqueta.txt").write_text(quitar + "\n", encoding="utf-8")
    (out / "resultado.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"resultado={r['resultado']}\ndecision={r.get('decision', '')}\n")
    print(json.dumps(r, ensure_ascii=False))
    return 1 if r["resultado"] == "error" else 0


if __name__ == "__main__":
    sys.exit(main())
