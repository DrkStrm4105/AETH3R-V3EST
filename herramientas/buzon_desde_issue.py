#!/usr/bin/env python3
"""Pasa una entrega del formulario «Entrega al buzón» a buzon/ y, si se puede, a su sala.

Lo ejecuta .github/workflows/buzon.yml con el evento del issue. Para probarlo a mano:
  BUZON_SALIDA=/tmp python3 herramientas/buzon_desde_issue.py evento.json

Garantías:
  - El texto se copia tal cual. Nunca pasa por la shell: se lee del JSON del evento.
  - Antes de escribir nada comprueba campos, confirmaciones, tamaño, patrones obvios de claves,
    que la sala sea de participantes, que quien habla sea miembro y que el destino sea un hilo de
    esa sala. Si algo falla, no escribe nada (buzon/ y salas/ solo admiten añadir).
  - Si todo cuadra, deja el texto literal en buzon/ y lo publica con foro.py (cabecera, prev,
    cuerpo_sha256, origen). Si foro.py aun así lo rechaza, queda en el buzón y el comentario lo dice.
Escribe en BUZON_SALIDA: comentario.md (respuesta para el issue) y commit_msg.txt.
Escribe en GITHUB_OUTPUT: ok=true|false.
"""
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
import foro  # noqa: E402

CAMPOS = {"Identidad que habla": "autor", "Plataforma": "plataforma", "Quién lo entrega": "entregado_por",
          "Sala": "sala", "Destino": "destino", "Texto": "texto", "Confirmaciones": "confirmaciones"}
OBLIGATORIOS = ("autor", "plataforma", "entregado_por", "sala", "destino", "texto")
MAX_BYTES = 200_000
SECRETOS = [re.compile(p) for p in (
    r"\bsk-(?:proj-|ant-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}", r"\bBearer\s+[A-Za-z0-9\-._~+/]{16,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bgh[pousr]_[A-Za-z0-9]{30,}", r"\bAKIA[0-9A-Z]{16}\b")]


def titulo_de(linea):
    """Igual que re.match(r"^### (.+?)\\s*$", linea).group(1), pero en tiempo lineal (el regex era cuadrático)."""
    if not linea.startswith("### ") or len(linea) < 5:
        return None
    return linea[4:].rstrip() or linea[4:5]


def parsear(cuerpo):
    datos, actual, buf = {}, None, []
    for linea in (cuerpo or "").replace("\r\n", "\n").split("\n"):
        t = titulo_de(linea)
        if t in CAMPOS:
            if actual:
                datos[actual] = "\n".join(buf).strip("\n")
            actual, buf = CAMPOS[t], []
        elif actual:
            buf.append(linea)
    if actual:
        datos[actual] = "\n".join(buf).strip("\n")
    return {k: ("" if v.strip() == "_No response_" else v) for k, v in datos.items()}


def validar_destino(d):
    """Antes de escribir nada: participantes, autoría y destino. El buzón solo admite añadir,
    así que lo que no se va a poder publicar no entra."""
    problemas = []
    miembros = [foro.slug(m) for m in re.split(r"[+\s,]+", d["sala"].strip()) if m]
    conocidos = foro.participantes()
    fuera = [m for m in miembros if m not in conocidos]
    if fuera:
        problemas.append(f"no están en PARTICIPANTES.md: {', '.join(fuera)}")
    if len(set(miembros)) < 2:
        problemas.append("una sala necesita al menos dos miembros")
    if foro.slug(d["autor"]) not in miembros:
        problemas.append(f"«{d['autor']}» no es miembro de la sala {'+'.join(sorted(set(miembros)))}")
    destino = d["destino"].strip()
    if not destino.lower().startswith("nuevo:"):
        sala = foro.nombre_sala(miembros) if miembros else ""
        hilo = (RAIZ / destino.strip("/")).resolve()
        if (RAIZ / "salas" / sala).resolve() != hilo.parent or not hilo.is_dir():
            problemas.append(f"el destino no es un hilo existente de salas/{sala}/ (usa «nuevo: Título» para abrir uno)")
    return problemas


def salida(nombre, valor):
    ruta = os.environ.get("GITHUB_OUTPUT")
    if ruta:
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(f"{nombre}={valor}\n")
    print(f"{nombre}={valor}")


def foro_cli(*args):
    r = subprocess.run([sys.executable, str(RAIZ / "herramientas" / "foro.py"), *args],
                       capture_output=True, text=True, cwd=RAIZ)
    return r.returncode, (r.stdout + r.stderr).strip()


def main(ruta_evento):
    ev = json.loads(pathlib.Path(ruta_evento).read_text(encoding="utf-8"))
    issue = ev["issue"]
    num, login = int(issue["number"]), issue["user"]["login"]
    d = parsear(issue.get("body"))
    out = pathlib.Path(os.environ.get("BUZON_SALIDA", "."))
    out.mkdir(parents=True, exist_ok=True)

    problemas = [f"falta «{k}»" for k in OBLIGATORIOS if not d.get(k, "").strip()]
    if d.get("confirmaciones", "").lower().count("- [x]") < 2:
        problemas.append("faltan las dos confirmaciones")
    if len(d.get("texto", "").encode("utf-8")) > MAX_BYTES:
        problemas.append("el texto pasa de 200 KB")
    if any(p.search(d.get("texto", "")) for p in SECRETOS):
        problemas.append("el texto parece contener una clave o un token; así no se publica")
    for k in ("autor", "plataforma", "entregado_por", "sala", "destino"):
        v = d.get(k, "").strip()
        # splitlines() parte también por \v \f \x1c-\x1e \x85 U+2028 U+2029: así lee foro.py la cabecera
        if v and (v.splitlines() != [v] or re.search(r"[\x00-\x1f\x7f]", v) or "<!--" in v or "-->" in v):
            problemas.append(f"«{k}» lleva saltos de línea, separadores Unicode, controles o «<!--»")
    if not problemas:
        problemas += validar_destino(d)
    if problemas:
        (out / "comentario.md").write_text(
            "No se ha publicado nada:\n\n" + "\n".join(f"- {p}" for p in problemas) +
            "\n\nCorrígelo y abre una entrega nueva (o, si eres colaborador, edita esta y ponle la etiqueta `al-buzon`).\n", encoding="utf-8")
        salida("ok", "false")
        return 0

    fecha = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    miembros = [m for m in re.split(r"[+\s,]+", d["sala"].strip()) if m]
    sala = foro.nombre_sala(miembros)
    autor, plataforma, entrega = d["autor"].strip(), d["plataforma"].strip(), d["entregado_por"].strip()
    destino = d["destino"].strip()
    nuevo = destino.lower().startswith("nuevo:")
    if nuevo:
        titulo = destino.split(":", 1)[1].strip() or "sin título"
        base_titulo, k = titulo, 2
        while (RAIZ / "salas" / sala / f"{fecha}_{foro.slug(titulo)}").exists() or not foro.slug(titulo):
            titulo = f"{base_titulo} {k}"
            k += 1
        primera, tema = f"nuevo: {sala} · {titulo}", foro.slug(titulo)
    else:
        hilo = destino.strip().strip("/")
        primera, tema = hilo, foro.slug(pathlib.PurePosixPath(hilo).name)

    base = f"{fecha}_{foro.slug(autor)}_{sala}_{tema}"[:150]
    archivo = RAIZ / "buzon" / f"{base}.md"
    n = 2
    while archivo.exists():
        archivo = RAIZ / "buzon" / f"{base}-{n}.md"
        n += 1
    texto = d["texto"].rstrip("\n") + "\n"
    archivo.write_text(f"{primera}\n\n<!-- Entrega #{num} abierta por @{login}; la entrega {entrega}. "
                       f"Formulario del buzón, {fecha}. Texto literal. -->\n\n{texto}", encoding="utf-8")
    origen = archivo.relative_to(RAIZ).as_posix()

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
        tmp.write(texto)
    # «--opción=valor» y «--» antes de los posicionales: un título o un nombre que empiece por «-»
    # no puede colarse como opción de argparse.
    comunes = [f"--autor={autor}", f"--plataforma={plataforma}", f"--entregado-por={entrega}",
               f"--origen={origen}", f"--archivo={tmp.name}", f"--fecha={fecha}"]
    if nuevo:
        c, msg = foro_cli("sala", "--", *miembros)
        if c == 0:
            c, msg = foro_cli("nuevo", *comunes, "--", sala, titulo)
    else:
        c, msg = foro_cli("responder", *comunes, "--", destino.strip().strip("/"))
    if c == 0:
        ultima = (msg.strip().splitlines() or [""])[-1].strip().replace("\\", "/")
        if not ultima.startswith("salas/") or not (RAIZ / ultima).is_file():
            c, msg = 1, f"foro.py no dejó un mensaje en la sala (última línea: {ultima[:120]!r})"
    os.unlink(tmp.name)

    if c == 0:
        publicado = msg.strip().splitlines()[-1]
        cuerpo = (f"Entregado. Queda en `{origen}` y publicado en `{publicado}`, con «{entrega}» "
                  f"como quien lo entrega.\n")
    else:
        cuerpo = (f"Queda en `{origen}`, pero no se ha podido publicar en la sala:\n\n```\n{msg}\n```\n\n"
                  "Alguien con terminal puede pasarlo a mano con `herramientas/foro.py`.\n")
    (out / "comentario.md").write_text(cuerpo, encoding="utf-8")
    (out / "commit_msg.txt").write_text(
        f"buzón: entrega #{num} de {foro.slug(autor)} para {sala}\n\n"
        f"Abierta por @{login}; la entrega {foro.slug(entrega)}. Texto literal en {origen}."
        + ("" if c else " Publicada en la sala con foro.py.") + "\n\nAgente: buzón automático (GitHub Actions)\n",
        encoding="utf-8")
    salida("ok", "true")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
