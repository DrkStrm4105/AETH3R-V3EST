"""
A) Demostracion de MINIMO PRIVILEGIO en la capa de credencial (scope), segura y
   reversible: la MISMA service account, pedida con scope de solo-lectura, puede
   leer/listar pero NO escribir. Esto acota la capacidad SIN tocar el IAM del
   proyecto (sin riesgo de autobloqueo).

   OJO honesto: esto es restriccion de SCOPE OAuth2, conceptualmente paralela pero
   NO identica a recortar el Role IAM. El recorte de Role real (objectCreator sobre
   un bucket + quitar el rol amplio) hay que hacerlo en la consola de GCP, porque
   hacerlo por API con la propia SA puede autobloquearla.

B) Limpieza: borra el bucket de prueba y su contenido.
"""
import os
import json

from google.oauth2 import service_account
from google.cloud import storage
from google.api_core import exceptions as gexc
from google.auth.exceptions import RefreshError

READ_ONLY = ["https://www.googleapis.com/auth/devstorage.read_only"]
FULL = ["https://www.googleapis.com/auth/cloud-platform"]

info = json.loads(os.environ["GOOGLE_APPLICATION_CREDENTIALS_JSON"])
project = info["project_id"]
sa = info["client_email"]
BUCKET = f"{project}-funtor-ping"


def client_con_scope(scopes):
    creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
    return storage.Client(project=project, credentials=creds)


def parte_A():
    print("=== A) MINIMO PRIVILEGIO via scope solo-lectura ===")
    ro = client_con_scope(READ_ONLY)

    # leer/listar: debe funcionar
    try:
        nombres = [b.name for b in ro.list_buckets()]
        print(f"[200] list_buckets con scope read_only OK -> {nombres or 'ninguno'}")
    except Exception as e:
        print(f"[inesperado] list_buckets fallo con read_only: {type(e).__name__}: {e}")

    # escribir: debe BLOQUEARSE (esa es la prueba)
    try:
        b = ro.bucket(BUCKET)
        b.blob("intruso.txt").upload_from_string("no deberia poder", content_type="text/plain")
        print("[FALLO DE LA PRUEBA] la escritura paso con scope read_only (no esperado)")
    except (gexc.Forbidden, RefreshError) as e:
        print(f"[BLOQUEADO ESPERADO] escritura denegada con scope read_only:")
        print(f"  {type(e).__name__}: {str(e).splitlines()[0]}")
        print("  -> Capacidad acotada confirmada: misma identidad, menos poder.")
    except gexc.NotFound:
        print("[INFO] el bucket ya no existe (limpiado antes); la prueba de scope no aplica.")


def parte_B():
    print("\n=== B) LIMPIEZA del bucket de prueba ===")
    full = client_con_scope(FULL)
    try:
        b = full.get_bucket(BUCKET)
    except gexc.NotFound:
        print(f"[INFO] gs://{BUCKET} no existe, nada que limpiar.")
        return
    b.delete(force=True)  # borra objetos + bucket
    print(f"[200] eliminado gs://{BUCKET} (con su contenido). Sin residuo en L0.")


if __name__ == "__main__":
    print(f"proyecto={project} | sa={sa}\n")
    parte_A()
    parte_B()
