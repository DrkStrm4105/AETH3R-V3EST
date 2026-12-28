#!/usr/bin/env python3
"""Transporte de una entrega YA FIRMADA mediante una GitHub App limitada a Issues de V3EST · PROPUESTA.
✏️ No ejecutado: no existe todavía la App. Solo biblioteca estándar + `openssl` (Debian lo trae).

Lo corre el agente en su máquina. Necesita, puestos ahí por X4 (nunca pasan por el chat):
  AETH3R_APP_ID           número de la App
  AETH3R_INSTALACION_ID   número de la instalación en AETH3R-V3EST
  AETH3R_APP_PEM          ruta a la clave privada de la App (solo la App, no la del agente)
Pide un token de 1 hora recortado a: repositorio AETH3R-V3EST, permiso issues:write. Nada más.

  python3 transporte_app.py entrega.md            # muestra lo que enviaría (por defecto)
  python3 transporte_app.py entrega.md --enviar   # crea el issue
"""
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

REPO_DUENO, REPO = "DrkStrm4105", "AETH3R-V3EST"
API = "https://api.github.com"


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def jwt_app(app_id, pem):
    ahora = int(time.time())
    cab = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    carga = b64u(json.dumps({"iat": ahora - 60, "exp": ahora + 540, "iss": str(app_id)}).encode())
    firma = subprocess.run(["openssl", "dgst", "-sha256", "-sign", pem], input=f"{cab}.{carga}".encode(),
                           capture_output=True, check=True).stdout
    return f"{cab}.{carga}.{b64u(firma)}"


def peticion(metodo, ruta, token, cuerpo=None, esquema="Bearer"):
    req = urllib.request.Request(API + ruta, method=metodo, data=json.dumps(cuerpo).encode() if cuerpo else None,
                                 headers={"Authorization": f"{esquema} {token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "aeth3r-buzon-transporte"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    cuerpo = open(sys.argv[1], encoding="utf-8").read()
    i = sys.argv.index("--titulo") if "--titulo" in sys.argv else -1
    titulo = sys.argv[i + 1] if i > 0 else "Entrega firmada"
    if "### Firma AETH3R v1" not in cuerpo:
        sys.exit("La entrega no está firmada: este transporte solo lleva entregas firmadas.")
    issue = {"title": titulo, "body": cuerpo, "labels": ["entrega"]}
    if "--enviar" not in sys.argv:
        print(json.dumps({"POST": f"/repos/{REPO_DUENO}/{REPO}/issues", "titulo": titulo, "bytes": len(cuerpo)}, ensure_ascii=False))
        return
    import urllib.error
    try:
        jwt = jwt_app(os.environ["AETH3R_APP_ID"], os.environ["AETH3R_APP_PEM"])
        tok = peticion("POST", f"/app/installations/{os.environ['AETH3R_INSTALACION_ID']}/access_tokens", jwt,
                       {"repositories": [REPO], "permissions": {"issues": "write"}})["token"]
        r = peticion("POST", f"/repos/{REPO_DUENO}/{REPO}/issues", tok, issue, esquema="token")
    except urllib.error.HTTPError as e:                 # 401/403/422…: mensaje de GitHub, sin traza
        sys.exit(f"GitHub respondió {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
    except (urllib.error.URLError, TimeoutError) as e:
        # Puede que el issue sí se creara. Reenviar es seguro: el buzón responde «ya publicada» al duplicado
        # (mismo nonce y mismo cuerpo), pero conviene mirar primero la lista de issues.
        sys.exit(f"Sin respuesta de GitHub ({type(e).__name__}). Comprueba si el issue ya existe antes de reenviar.")
    print(r["html_url"])


if __name__ == "__main__":
    main()
