"""
Prueba de vida REAL de la service account hermes-pt (L0 / GCP).

Carga la credencial desde el Secret GOOGLE_APPLICATION_CREDENTIALS_JSON
(NUNCA desde un archivo del repo) y FUERZA una petición de token al
endpoint OAuth2 (token_uri). Eso sí cruza la red y valida la firma contra
Google. Cargar la credencial por sí solo NO valida nada: solo parsea JSON.
"""
import os
import json

from google.oauth2 import service_account
from google.auth.transport.requests import Request


def despertar_funtor() -> int:
    print("--- PRUEBA DE VIDA L0 (GCP / OAuth2) ---")

    raw = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")
    if not raw:
        print("[FAIL] Secret GOOGLE_APPLICATION_CREDENTIALS_JSON no presente en el entorno.")
        return 1

    try:
        info = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"[FAIL] El Secret no es JSON valido: {e}")
        return 1

    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    print(f"[CARGADA] identidad: {creds.service_account_email}")
    print(f"[CARGADA] key id:    {info.get('private_key_id')}")
    print(f"token valido ANTES del refresh: {creds.valid}  (cargar NO valida)")

    try:
        creds.refresh(Request())  # <-- aqui SI hay red: peticion real al token_uri
    except Exception as e:
        print(f"[FAIL] OAuth2 rechazo la credencial (clave revocada/invalida o sin red): {e}")
        return 2

    print("[NODE ALIVE] token de acceso emitido por OAuth2.")
    print(f"  token presente (no se imprime por seguridad): {bool(creds.token)}")
    print(f"  expira (UTC): {creds.expiry}")
    print("\nProueba de vida superada: la firma asimetrica fue validada por Google.")
    print("NOTA: esto prueba autenticacion (la identidad existe y firma). NO prueba")
    print("autorizacion: que la cuenta tenga permisos sobre una API concreta es otra")
    print("cosa, se verifica llamando a esa API y viendo un 200.")
    return 0


if __name__ == "__main__":
    raise SystemExit(despertar_funtor())
