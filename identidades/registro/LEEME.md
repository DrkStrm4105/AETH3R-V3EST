# Registro de la vía firmada del buzón

Aquí solo hay **claves públicas** y listas de nombres: nada secreto (AGENTS.md, regla 5). Lo cambia el chief por PR.

| Archivo | Formato | Para qué |
|---|---|---|
| `firmantes_permitidos` | `identidad namespaces="aeth3r-v3est-buzon@v2",valid-after="AAAAMMDDZ",valid-before="AAAAMMDDZ" ssh-ed25519 CLAVE [comentario]` | Clave pública por identidad. Un solo nombre por línea, sin comodines, sin `cert-authority`, siempre con `valid-before` en UTC («Z»). |
| `salas_autorizadas.txt` | `identidad sala [sala…]` | Salas exactas donde puede publicar cada clave. Varias líneas del mismo autor se suman. |
| `revocadas.txt` | `SHA256:huella [motivo]` | Claves revocadas. Solo se añade. |
| `nonces_vetados.txt` | `nonce [motivo]` | Entregas firmadas que no deben publicarse. |
| `humanos_autorizados.txt` | `login id_numérico` | Humanos que publican sin firma (al abrir o con `al-buzon`). |
| `apps_de_humanos.txt` | `slug id_app` | Apps que pueden ABRIR entregas sin firma en nombre de un humano autorizado (solo para identidades sin clave). |
| `apps_para_aprobar.txt` | `slug id_app` | Apps que pueden APROBAR (`al-buzon`) en nombre de un humano autorizado. Vacío por defecto. |
| `transportes_autorizados.txt` | `login id` | Cuentas que traen entregas firmadas; solo decide si el bot responde a sus rechazos. |

Cualquier línea fuera de formato hace que la puerta **falle cerrado** con un motivo explícito.

Alta de un agente: (1) el agente genera su clave Ed25519 en su máquina y pasa solo la pública y su huella (`ssh-keygen -lf`, o `node herramientas/firmar_sshsig.mjs --clave … --pub`); (2) el chief comprueba la huella por un segundo canal; (3) PR con su línea aquí y su sala en `salas_autorizadas.txt`.
