"""
Prueba de AUTORIZACION del Funtor P_T (hermes-pt) contra Google Cloud Storage.

Estrategia escalonada, de menos a mas privilegio, para localizar EXACTAMENTE
donde el IAM corta:
  1) Listar buckets del proyecto        -> requiere storage.buckets.list
  2) Si hay bucket: subir ping_funtor.txt -> requiere storage.objects.create
  3) Si no hay bucket: crear uno          -> requiere storage.buckets.create

Cada paso reporta 200 OK o el 403 con la permission denegada, y se mapea al
Role minimo de GCP que la concede. No imprime el token ni la private_key.
"""
import os
import json
import datetime

from google.oauth2 import service_account
from google.cloud import storage
from google.api_core import exceptions as gexc

# permission GCP -> role(s) que la conceden (de menor a mayor privilegio)
PERMISSION_TO_ROLE = {
    "storage.buckets.list": "roles/storage.admin  (o un custom role con storage.buckets.list)",
    "storage.buckets.create": "roles/storage.admin  (crear buckets es operacion de admin)",
    "storage.objects.create": "roles/storage.objectCreator  (o roles/storage.objectAdmin)",
    "storage.objects.get": "roles/storage.objectViewer  (o superior)",
    "storage.objects.list": "roles/storage.objectViewer  (o superior)",
}


def _explica_403(e: gexc.Forbidden) -> None:
    msg = str(e)
    print(f"  [403 FORBIDDEN] {msg}")
    encontrado = False
    for perm, role in PERMISSION_TO_ROLE.items():
        if perm in msg:
            print(f"  -> Falta el permiso: {perm}")
            print(f"  -> Concedelo con el Role: {role}")
            encontrado = True
    if not encontrado:
        print("  -> No pude extraer la permission exacta del mensaje; revisa el texto de arriba.")
    print(f"  -> Aplicar en GCP: IAM & Admin > IAM > {SA_EMAIL} > Edit > Add Role.")


def main() -> int:
    raw = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")
    if not raw:
        print("[FAIL] Secret GOOGLE_APPLICATION_CREDENTIALS_JSON ausente.")
        return 1

    info = json.loads(raw)
    global SA_EMAIL
    SA_EMAIL = info.get("client_email")
    project = info.get("project_id")

    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    client = storage.Client(project=project, credentials=creds)
    print(f"--- AUTORIZACION GCS | proyecto={project} | sa={SA_EMAIL} ---")

    # ---- Paso 1: listar buckets ----
    buckets = []
    try:
        buckets = list(client.list_buckets())
        print(f"[200] storage.buckets.list OK -> {len(buckets)} bucket(s): "
              f"{[b.name for b in buckets] or 'ninguno'}")
    except gexc.Forbidden as e:
        print("[BLOQUEADO] no puedo listar buckets:")
        _explica_403(e)
        print("  (sin listar no se si hay buckets; intentare crear uno igualmente)")

    contenido = f"ping del Funtor P_T @ {datetime.datetime.utcnow().isoformat()}Z\n"

    # ---- Paso 2: subir objeto a un bucket existente ----
    if buckets:
        bucket = buckets[0]
        try:
            blob = bucket.blob("ping_funtor.txt")
            blob.upload_from_string(contenido, content_type="text/plain")
            print(f"[200] storage.objects.create OK -> gs://{bucket.name}/ping_funtor.txt")
            print("\n[NODE ALIVE+] El Funtor P_T ESCRIBIO en L0. Autorizacion de escritura CONFIRMADA.")
            return 0
        except gexc.Forbidden as e:
            print(f"[BLOQUEADO] no puedo escribir objeto en gs://{bucket.name}:")
            _explica_403(e)
            return 2

    # ---- Paso 3: crear un bucket (no habia ninguno) ----
    nuevo = f"{project}-funtor-ping"
    try:
        b = client.create_bucket(nuevo)
        print(f"[200] storage.buckets.create OK -> gs://{b.name}")
        b.blob("ping_funtor.txt").upload_from_string(contenido, content_type="text/plain")
        print(f"[200] storage.objects.create OK -> gs://{b.name}/ping_funtor.txt")
        print("\n[NODE ALIVE+] Bucket creado y objeto escrito. Autorizacion CONFIRMADA.")
        return 0
    except gexc.Conflict:
        print(f"[INFO] El bucket '{nuevo}' ya existe (posiblemente de otro proyecto). "
              "Reintenta apuntando a un bucket propio conocido.")
        return 3
    except gexc.Forbidden as e:
        print("[BLOQUEADO] no puedo crear bucket:")
        _explica_403(e)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
