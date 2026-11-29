import * as FS from "expo-file-system/legacy";
import { Platform } from "react-native";
import { IS_EXPO_GO } from "./env";
import { createManager, safePath } from "./managerCore";

export { STORAGE_ROOT, childUri } from "./managerCore";
export type { ManagedEntry } from "./managerCore";

function requireNative() {
  if (Platform.OS !== "android" || IS_EXPO_GO) {
    throw new Error("El gestor con acceso ampliado requiere instalar el APK de La Balanza. No está disponible en Expo Go ni en el navegador.");
  }
}

export const fileManager = createManager({
  info: async (uri) => { requireNative(); return FS.getInfoAsync(uri); },
  list: async (uri) => { requireNative(); return FS.readDirectoryAsync(uri); },
  mkdir: async (uri) => { requireNative(); await FS.makeDirectoryAsync(uri, { intermediates: false }); },
  copy: async (from, to) => { requireNative(); await FS.copyAsync({ from, to }); },
  move: async (from, to) => { requireNative(); await FS.moveAsync({ from, to }); },
  remove: async (uri) => { requireNative(); await FS.deleteAsync(uri, { idempotent: false }); },
});

const TEXT_LIMIT = 256 * 1024;
const TEXT_EXTENSIONS = /\.(txt|md|csv|json|xml|html|css|js|ts|yaml|yml|log|ini)$/i;

export async function readEditableText(uri: string): Promise<string> {
  requireNative();
  safePath(uri, true);
  if (!TEXT_EXTENSIONS.test(uri)) throw new Error("El editor admite archivos de texto UTF-8, no documentos PDF, dibujos ni imágenes.");
  const info = await FS.getInfoAsync(uri);
  if (!info.exists || info.isDirectory || info.size > TEXT_LIMIT) {
    throw new Error("Solo se pueden editar archivos de texto de hasta 256 KB.");
  }
  const text = await FS.readAsStringAsync(uri, { encoding: FS.EncodingType.UTF8 });
  if (text.includes("\u0000") || text.includes("\ufffd")) {
    throw new Error("El archivo no parece texto UTF-8 válido. No se modificará.");
  }
  return text;
}

/** Preserve the original next to the file before writing; reject external changes. */
export async function saveEditableText(uri: string, original: string, text: string): Promise<string> {
  if (new TextEncoder().encode(text).length > TEXT_LIMIT) throw new Error("El texto supera el límite de 256 KB.");
  if ((await readEditableText(uri)) !== original) {
    throw new Error("El archivo cambió desde que lo abriste. Cierra el editor y vuelve a abrirlo antes de guardar.");
  }
  const backup = `${uri}.balanza-${Date.now()}.bak`;
  if ((await FS.getInfoAsync(backup)).exists) throw new Error("La copia de seguridad ya existe. Inténtalo de nuevo.");
  await FS.copyAsync({ from: uri, to: backup });
  if (await FS.readAsStringAsync(backup) !== original) {
    throw new Error("No se pudo verificar la copia de seguridad; no se ha escrito el archivo.");
  }
  try {
    await FS.writeAsStringAsync(uri, text, { encoding: FS.EncodingType.UTF8 });
    if (await FS.readAsStringAsync(uri) !== text) throw new Error("La verificación del guardado falló.");
  } catch (error) {
    throw new Error(`No se pudo completar el guardado. El original está en ${decodeURIComponent(backup)}. ${error instanceof Error ? error.message : ""}`);
  }
  return backup;
}
