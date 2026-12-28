"""Lector mínimo de los bloques `run:` de propuesta/buzon.yml para la prueba de punta a punta.
Usa PyYAML si está; si no, un lector de bloques literales suficiente para este archivo concreto."""
import pathlib
import re


def pasos(ruta, job="entregar"):
    texto = pathlib.Path(ruta).read_text(encoding="utf-8")
    try:
        import yaml  # noqa: F401
        d = yaml.safe_load(texto)
        return {s["name"]: s["run"] for s in d["jobs"][job]["steps"] if "run" in s}
    except ImportError:
        pass
    # sin PyYAML: recortar el texto al bloque del job pedido
    m = re.search(rf"^  {job}:\n(.*?)(?=^  [a-z_-]+:\n|\Z)", texto, re.S | re.M)
    texto = m.group(1) if m else texto
    out, nombre, buf, sangria, dentro = {}, None, [], None, False
    for l in texto.splitlines():
        m = re.match(r"^\s+- name: (.+)$", l)
        if m:
            if nombre and buf:
                out[nombre] = "\n".join(buf) + "\n"
            nombre, buf, dentro = m.group(1).strip(), [], False
            continue
        m = re.match(r"^(\s+)run: \|\s*$", l)
        if m:
            dentro, sangria, buf = True, None, []
            continue
        if dentro:
            if l.strip() == "":
                buf.append("")
                continue
            ind = len(l) - len(l.lstrip())
            if sangria is None:
                sangria = ind
            if ind < sangria:
                dentro = False
                continue
            buf.append(l[sangria:])
    if nombre and buf:
        out[nombre] = "\n".join(buf) + "\n"
    return out
