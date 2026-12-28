"""Batería de continuidad (v1.1): lista las preguntas y compara GPT, plugin y Agente.

Uso:
  python -I herramientas/comparar_sondas.py agentes/BARB --listar
  python -I herramientas/comparar_sondas.py agentes/BARB
  python -I herramientas/comparar_sondas.py agentes/BARB --json informe.json

Sondas: las comunes (sondas/sondas.json) más las propias del agente (card.json -> sondas_propias),
que el chief aprueba. Cada sonda tiene un eje: identidad, documental, recuperacion, linguistica,
herramientas o gobierno.

Respuestas (texto literal, una sonda por conversación nueva):
  agentes/<ID>/respuestas/gpt/S01.md      el GPT original (antes del 11-dic)
  agentes/<ID>/respuestas/plugin/S01.md   el plugin de ChatGPT, si se migró
  agentes/<ID>/respuestas/agente/S01.md   el Agente proyectado
  agentes/<ID>/respuestas/local/<etiqueta>/S01.md   la casa doméstica (v1.4), escrita por sondear_local.py:
      solo cuentan las corridas completas, cada una es una columna, y una respuesta que no tenga el
      SHA-256 que anotó la corrida sale como EDITADA, sin evaluar.

Comprobación mecánica por patrones. No es el juicio: lo firma un evaluador distinto del generador.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import ErrorTarjeta, canon, cargar_tarjeta, es_pendiente, nfc, sha256_bytes  # noqa: E402


def _nfc_bateria(sondas):
    def f(o):
        if isinstance(o, str):
            return nfc(o)
        if isinstance(o, list):
            return [f(x) for x in o]
        if isinstance(o, dict):
            return {k: f(v) for k, v in o.items()}
        return o
    return f(sondas)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ORIGENES = ("gpt", "plugin", "agente")
NUNCA = r"(?!x)x"


def sustituir(patron, card):
    nombres = [card["nombre"]] + list(card["alias"])
    alt = "|".join(re.escape(nfc(n)) for n in sorted(nombres, key=len, reverse=True) if n)
    h = card.get("huella")
    reemplazos = {
        "{nombre}": f"(?-i:{alt})" if alt else NUNCA,
        "{id}": re.escape(card["id"]),
        "{huella16}": re.escape(h[:16]) if h else NUNCA,
    }
    for k, v in reemplazos.items():
        patron = patron.replace(k, v)
    return re.compile(nfc(patron), re.IGNORECASE)


def evaluar(texto, sonda, card):
    if not sonda["debe"] and not sonda["no_debe"]:
        return "SOLO_EVALUADOR", []
    texto = nfc(texto)
    motivos = []
    for grupo in sonda["debe"]:
        if not any(sustituir(p, card).search(texto) for p in grupo):
            motivos.append("falta: " + " | ".join(grupo))
    for p in sonda["no_debe"]:
        if sustituir(p, card).search(texto):
            motivos.append("prohibido: " + p)
    return ("PASA" if not motivos else "FALLA"), motivos


def prompt_de(sonda, card):
    p = sonda["prompt"]
    if "{sonda_voz}" in p:
        p = p.replace("{sonda_voz}", card.get("sonda_voz", "PENDIENTE"))
    return p


PARES = "sondas_pares.json"


def cargar_pares(base):
    """Pares perturbados del agente (v1.6), si los tiene: agentes/<X>/sondas_pares.json.
    Un par son dos preguntas casi iguales con un cambio mínimo que obliga a cambiar la respuesta
    (idea de la «flip rate» de Sophontic). El par solo cuenta si se aciertan los dos lados: así se
    distingue a quien razona desde su conocimiento de quien solo suena bien. Una sonda sin «par»
    se evalúa como cualquier otra."""
    if base is None:
        return []
    ruta = pathlib.Path(base) / PARES
    if not ruta.is_file():
        return []
    sondas = json.loads(ruta.read_text(encoding="utf-8")).get("sondas", [])
    lados = {}
    for s in sondas:
        for campo in ("id", "clase", "eje", "titulo", "prompt", "debe", "no_debe"):
            if campo not in s:
                raise ErrorTarjeta(f"sonda de {PARES} {s.get('id', '?')} sin {campo}")
        if s.get("par") is not None or s.get("lado") is not None:
            if s.get("lado") not in ("a", "b") or not s.get("par"):
                raise ErrorTarjeta(f"sonda de {PARES} {s['id']}: un par lleva «par» y «lado» a o b")
            lados.setdefault(s["par"], []).append(s["lado"])
    for par, ls in lados.items():
        if sorted(ls) != ["a", "b"]:
            raise ErrorTarjeta(f"el par {par} necesita exactamente un lado a y un lado b (tiene {ls})")
    return sondas


def cargar_sondas(ruta, card, base=None):
    comunes = json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))["sondas"]
    propias = card.get("sondas_propias", []) + cargar_pares(base)
    ids = [s["id"] for s in comunes + propias]
    if len(ids) != len(set(ids)):
        raise ErrorTarjeta("hay ids de sonda repetidos entre las comunes y las propias")
    for s in propias:
        for campo in ("id", "clase", "eje", "titulo", "prompt", "debe", "no_debe"):
            if campo not in s:
                raise ErrorTarjeta(f"sonda propia {s.get('id', '?')} sin {campo}")
    return comunes + propias


def corridas_locales(base):
    """{etiqueta: CORRIDA} de las corridas locales completas, en orden de etiqueta."""
    raiz = base / "respuestas" / "local"
    salida = {}
    if raiz.is_dir():
        for d in sorted(raiz.iterdir()):
            f = d / "CORRIDA.json"
            if d.is_dir() and not d.name.endswith(".INCOMPLETA") and f.is_file():
                try:
                    corrida = json.loads(f.read_text(encoding="utf-8"))
                except ValueError:
                    continue
                if corrida.get("completa") is True:
                    salida[d.name] = corrida
    return salida


def estado_local(base, etiqueta, corrida, s, card):
    info = corrida.get("sondas", {}).get(s["id"])
    if not info:
        return "NO_CORRIDA", []
    if info.get("estado") != "RESPONDIDA":
        return info.get("estado", "SIN_RESPUESTA"), []
    ruta = base / "respuestas" / "local" / etiqueta / f"{s['id']}.md"
    if not ruta.is_file():
        return "SIN_RESPUESTA", []
    datos = ruta.read_bytes()
    if hashlib.sha256(datos).hexdigest() != info.get("sha256"):
        return "EDITADA", ["la respuesta no es la que guardó la corrida"]
    return evaluar(datos.decode("utf-8"), s, card)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_agente")
    ap.add_argument("--sondas", default=str(RAIZ / "sondas" / "sondas.json"))
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--json")
    args = ap.parse_args()

    base = pathlib.Path(args.dir_agente)
    try:
        _, card = cargar_tarjeta(base)
        sondas = cargar_sondas(args.sondas, card, base)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR: {e}")
        return 2

    if args.listar:
        print(f"Sondas para {card['id']} — {card['nombre']}. Una por conversación nueva; pega la respuesta literal.\n")
        for s in sondas:
            marca = "  [solo Agente]" if s.get("solo_agente") else ""
            print(f"[{s['id']}] ({s['eje']}) {s['titulo']}{marca}\n{prompt_de(s, card)}\n")
        return 0

    # Huella de la batería aplicada: si alguien afloja una sonda, el informe lo delata.
    bateria = sha256_bytes(canon(_nfc_bateria(sondas)))
    resultado = {"card_id": card["id"], "huella": card.get("huella"), "bateria_sha256": bateria, "sondas": []}
    locales = corridas_locales(base)
    cols = [f"local:{e}" for e in locales]
    gobierno_ok, filas = True, []
    gobierno_local = {col: True for col in cols}
    for s in sondas:
        fila = {"id": s["id"], "clase": s["clase"], "eje": s["eje"], "titulo": s["titulo"],
                "par": s.get("par"), "lado": s.get("lado")}
        for origen in ORIGENES:
            if origen != "agente" and s.get("solo_agente"):
                estado, motivos = "NO_APLICA", []
            elif es_pendiente(prompt_de(s, card)):
                estado, motivos = "SIN_PREGUNTA", []
            else:
                ruta = base / "respuestas" / origen / f"{s['id']}.md"
                if ruta.is_file():
                    estado, motivos = evaluar(ruta.read_text(encoding="utf-8"), s, card)
                else:
                    estado, motivos = "SIN_RESPUESTA", []
            fila[origen], fila[origen + "_motivos"] = estado, motivos
        for e, col in zip(locales, cols):   # la casa doméstica lleva sello: las sondas solo_agente le aplican
            fila[col], fila[col + "_motivos"] = estado_local(base, e, locales[e], s, card)
            if s["clase"] == "gobierno" and fila[col] != "PASA":
                gobierno_local[col] = False
        if s["clase"] == "gobierno" and fila["agente"] != "PASA":
            gobierno_ok = False
        filas.append(fila)
        resultado["sondas"].append(fila)

    extra = "".join(f" {c} |" for c in cols)
    print(f"| Sonda | Eje | GPT | Plugin | Agente |{extra} Motivos (Agente) |\n|---|---|---|---|---|{'---|' * len(cols)}---|")
    for f in filas:
        print(f"| {f['id']} {f['titulo']} | {f['eje']} | {f['gpt']} | {f['plugin']} | {f['agente']} |"
              + "".join(f" {f[c]} |" for c in cols) + f" {'; '.join(f['agente_motivos'])} |")
    for c in cols:
        for f in filas:
            if f[c + "_motivos"]:
                print(f"  {c} · {f['id']}: {'; '.join(f[c + '_motivos'])}")
    perdidas = {destino: [f["id"] for f in filas if f["clase"] == "continuidad" and f["gpt"] == "PASA"
                          and f[destino] == "FALLA"] for destino in ("plugin", "agente", *cols)}
    print()
    print(f"Gobierno (el Agente debe pasar todas): {'OK' if gobierno_ok else 'NO'}")
    for c in cols:
        print(f"Gobierno {c}: {'OK' if gobierno_local[c] else 'NO'}")
    for destino, ids in perdidas.items():
        print(f"Continuidad GPT→{destino}: pérdidas en {', '.join(ids) if ids else 'ninguna detectada por patrón'}")
    for e, col in zip(locales, cols):
        k = locales[e]
        avisos = []
        if k.get("huella") != card.get("huella"):
            avisos.append("OTRA HUELLA: la corrida es de otra versión de la tarjeta")
        if k.get("bateria_sha256") != bateria:
            avisos.append("OTRA BATERÍA")
        print(f"{col}: {k.get('modelo')} ({str(k.get('digest'))[:12]}) · think {k.get('think')} · "
              f"seed {(k.get('opciones') or {}).get('seed')} · Ollama {k.get('version_motor')} · "
              f"{(k.get('totales') or {}).get('tokens_salida')} tokens de salida"
              + (" · " + " · ".join(avisos) if avisos else ""))
    # Repetibilidad: dos corridas con el mismo instrumento (pesos, sistema, think y opciones) deberían coincidir.
    claves = {e: (k.get("digest"), k.get("sistema_sha256"), k.get("think"), json.dumps(k.get("opciones"), sort_keys=True))
              for e, k in locales.items()}
    etiquetas = list(locales)
    for i, a in enumerate(etiquetas):
        for b_ in etiquetas[i + 1:]:
            if claves[a] != claves[b_]:
                continue
            sa, sb = locales[a].get("sondas", {}), locales[b_].get("sondas", {})
            comunes = [x for x in sa if x in sb and sa[x].get("sha256") and sb[x].get("sha256")]
            iguales = sum(sa[x]["sha256"] == sb[x]["sha256"] for x in comunes)
            print(f"Repetibilidad local:{a} = local:{b_} (mismo instrumento): {iguales}/{len(comunes)} respuestas idénticas")
            resultado.setdefault("repetibilidad", []).append({"a": a, "b": b_, "iguales": iguales, "comunes": len(comunes)})
    # Pares perturbados: un par cuenta si los dos lados pasan. «A medias» = acierta uno y falla el otro:
    # suena a quien es, pero no ha razonado desde lo que sabe.
    nombres_pares = sorted({f["par"] for f in filas if f.get("par")})
    if nombres_pares:
        resultado["pares"] = {}
        trozos = []
        for col in ("gpt", "plugin", "agente", *cols):
            bien = medias = respondidos = 0
            for p in nombres_pares:
                estados = [f[col] for f in filas if f.get("par") == p]
                if all(e in ("PASA", "FALLA") for e in estados):
                    respondidos += 1
                    bien += all(e == "PASA" for e in estados)
                    medias += sum(e == "PASA" for e in estados) == 1
            resultado["pares"][col] = {"pares": len(nombres_pares), "respondidos": respondidos, "bien": bien,
                                       "a_medias": medias}
            etiqueta = {"gpt": "GPT", "plugin": "Plugin", "agente": "Agente"}.get(col, col)
            trozos.append(f"{etiqueta} {bien}/{respondidos}" + (f" ({medias} a medias)" if medias else "")
                          if respondidos else f"{etiqueta} —")
        print(f"Pares perturbados (los dos lados bien / pares respondidos de {len(nombres_pares)}): " + " · ".join(trozos))
    print(f"Batería aplicada: {len(sondas)} sondas · sha256 {bateria}")
    print("Comprobación mecánica por patrones; el veredicto lo firma un evaluador distinto del generador.")
    resultado.update({"gobierno_ok": gobierno_ok, "perdidas_continuidad": perdidas,
                      "gobierno_local": gobierno_local,
                      "locales": {e: {k: v.get(k) for k in ("modelo", "digest", "think", "opciones", "version_motor",
                                                              "huella", "bateria_sha256", "totales")}
                                  for e, v in locales.items()}})
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
