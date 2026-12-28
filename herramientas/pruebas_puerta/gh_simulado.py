"""`gh` simulado para la prueba de punta a punta: guarda comentarios (como github-actions[bot], id 41898282),
cierres y ediciones de etiquetas; responde a `gh api --paginate …/comments|events --jq .[]` (un objeto por
línea, como la API real paginada) y a `gh api graphql … lastEditedAt`. Sin red."""
import json
import os
import pathlib
import sys

est = pathlib.Path(os.environ["GH_ESTADO"])
d = json.loads(est.read_text(encoding="utf-8")) if est.exists() else {}
for k in ("comments", "events", "editados"):
    d.setdefault(k, {})
a = sys.argv[1:]
with pathlib.Path(os.environ["GH_LOG"]).open("a", encoding="utf-8") as f:
    f.write(" ".join(x if len(x) < 200 else x[:60] + "…" for x in a) + "\n")
    if a[:2] == ["issue", "comment"]:
        cuerpo = pathlib.Path(a[a.index("--body-file") + 1]).read_text(encoding="utf-8")
        f.write("--- cuerpo:\n" + cuerpo)
        d["comments"].setdefault(a[2], []).append({"user": {"login": "github-actions[bot]", "id": 41898282}, "body": cuerpo})
if a[:1] == ["api"]:
    if a[1] == "graphql":
        n = next(x.split("=", 1)[1] for x in a if x.startswith("n="))
        print(d["editados"].get(n) or "null")
    else:
        ruta = next(x for x in a[1:] if x.startswith("repos/"))
        partes = ruta.split("?")[0].split("/")
        for item in d[partes[5]].get(partes[4], []):
            print(json.dumps(item, ensure_ascii=False))
est.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
