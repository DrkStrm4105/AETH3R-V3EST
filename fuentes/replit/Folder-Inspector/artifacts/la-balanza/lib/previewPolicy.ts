export type MediaKind = "pdf" | "video";
export const PDF_SIZE_LIMIT = 256 * 1024 * 1024;

export function mediaKind(name: string): MediaKind | null {
  if (/\.pdf$/i.test(name)) return "pdf";
  if (/\.(mp4|m4v|mov|webm|mkv|3gp|avi|mpeg|mpg)$/i.test(name)) return "video";
  return null;
}

export function validateMediaInfo(kind: MediaKind, info: {
  exists: boolean; isDirectory?: boolean; size?: number;
}) {
  if (!info.exists || info.isDirectory) throw new Error("El archivo ya no existe o no se puede leer.");
  if (!Number.isFinite(info.size) || (info.size ?? 0) <= 0) throw new Error("El archivo está vacío o no se pudo determinar su tamaño.");
  if (kind === "pdf" && info.size! > PDF_SIZE_LIMIT) {
    throw new Error("La vista previa admite PDF de hasta 256 MB. Puedes abrir este documento con otra aplicación.");
  }
}
