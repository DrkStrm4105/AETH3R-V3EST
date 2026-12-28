#!/usr/bin/env node
// Firmante SSHSIG con Node puro (sin dependencias) · PROPUESTA.
// Para Groquilinda: usa SU clave Ed25519 tal como ya la tiene en su VM (PEM PKCS#8 de Node, o
// JWK). No convierte ni exporta la privada: Node firma en memoria y solo sale la firma pública.
// Produce exactamente el formato que verifica `ssh-keygen -Y verify` (PROTOCOL.sshsig, versión 1),
// con el espacio de nombres del buzón. El «v2» de AETH3R-BUZON es nuestro sobre, no el de SSHSIG.
//
//   node firmar_sshsig.mjs --clave ~/.aeth3r/groquilinda.pem --carga carga.bin > carga.sig
//   node firmar_sshsig.mjs --clave ... --carga carga.bin --pub   # imprime la línea ssh-ed25519 (pública)
import { createPrivateKey, createPublicKey, createHash, sign } from "node:crypto";
import { readFileSync } from "node:fs";

const NAMESPACE = process.env.AETH3R_NAMESPACE || "aeth3r-v3est-buzon@v2";
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => {
  if (a.startsWith("--")) acc.push([a.slice(2), arr[i + 1] && !arr[i + 1].startsWith("--") ? arr[i + 1] : true]);
  return acc;
}, []));

const u32 = (n) => { const b = Buffer.alloc(4); b.writeUInt32BE(n); return b; };
const str = (b) => Buffer.concat([u32(b.length), Buffer.from(b)]);

function cargarPrivada(ruta) {
  const txt = readFileSync(ruta, "utf8").replace(/^\uFEFF/, "");
  if (txt.includes("OPENSSH PRIVATE KEY")) throw new Error("clave en formato OpenSSH: usa `ssh-keygen -Y sign` directamente");
  if (txt.includes("ENCRYPTED PRIVATE KEY")) throw new Error("PEM cifrado: este firmante no pide frases; usa ssh-keygen con ssh-agent");
  const k = txt.trim().startsWith("{") ? createPrivateKey({ key: JSON.parse(txt), format: "jwk" }) : createPrivateKey(txt);
  if (k.asymmetricKeyType !== "ed25519") throw new Error("la clave no es Ed25519");
  return k;
}

function blobPublico(priv) {
  const raw = Buffer.from(createPublicKey(priv).export({ format: "jwk" }).x, "base64url"); // 32 bytes
  return Buffer.concat([str("ssh-ed25519"), str(raw)]);
}

export function firmarSSHSIG(priv, mensaje, namespace = NAMESPACE) {
  const h = createHash("sha512").update(mensaje).digest();
  // Lo que se firma de verdad (PROTOCOL.sshsig): MAGIC sin longitud + campos con longitud.
  const firmado = Buffer.concat([Buffer.from("SSHSIG"), str(namespace), str(""), str("sha512"), str(h)]);
  const sig = sign(null, firmado, priv); // Ed25519 puro, 64 bytes
  const sigBlob = Buffer.concat([str("ssh-ed25519"), str(sig)]);
  const cuerpo = Buffer.concat([Buffer.from("SSHSIG"), u32(1), str(blobPublico(priv)), str(namespace), str(""), str("sha512"), str(sigBlob)]);
  const b64 = cuerpo.toString("base64").match(/.{1,70}/g).join("\n");
  return `-----BEGIN SSH SIGNATURE-----\n${b64}\n-----END SSH SIGNATURE-----\n`;
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith("firmar_sshsig.mjs")) {
  if (!args.clave) { console.error("uso: --clave <privada propia> --carga <archivo> [--pub]"); process.exit(2); }
  const priv = cargarPrivada(args.clave);
  if (args.pub) {
    console.log(`ssh-ed25519 ${blobPublico(priv).toString("base64")} ${args.comentario || "aeth3r-v3est"}`);
  } else {
    process.stdout.write(firmarSSHSIG(priv, readFileSync(args.carga)));
  }
}
