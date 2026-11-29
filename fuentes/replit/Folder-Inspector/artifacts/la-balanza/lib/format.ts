/** Format a byte count into a human-readable string (es-ES). */
export function formatSize(bytes: number): string {
  if (!bytes || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB", "PB"];
  let value = bytes;
  let i = 0;
  while (value >= 1024 && i < units.length - 1) {
    value /= 1024;
    i++;
  }
  const decimals = i === 0 ? 0 : value < 10 ? 1 : value < 100 ? 1 : 0;
  return `${value.toFixed(decimals).replace(".", ",")} ${units[i]}`;
}

/** Format an integer with es-ES thousands separators. */
export function formatCount(n: number): string {
  return n.toLocaleString("es-ES");
}

/** Extract a lowercase file extension, or a sentinel for files without one. */
export function extOf(name: string): string {
  const dot = name.lastIndexOf(".");
  if (dot <= 0 || dot === name.length - 1) return "sin extensión";
  return name.slice(dot + 1).toLowerCase().slice(0, 16);
}

/**
 * Derive a readable name from a Storage Access Framework content URI or a
 * file:// URI. SAF document ids look like `primary:Folder/child`, so we take
 * the last segment after the final ':' and then the final '/'.
 */
export function decodeSafName(uri: string): string {
  try {
    let s = decodeURIComponent(uri);
    if (s.endsWith("/")) s = s.slice(0, -1);
    const colon = s.lastIndexOf(":");
    if (colon !== -1) s = s.slice(colon + 1);
    const slash = s.lastIndexOf("/");
    if (slash !== -1) s = s.slice(slash + 1);
    return s || uri;
  } catch {
    return uri;
  }
}

export function percent(part: number, total: number): number {
  if (!total || total <= 0) return 0;
  return Math.max(0, Math.min(100, (part / total) * 100));
}

/** Broad file category from extension, used for iconography. */
export function categoryOf(ext: string): string {
  const e = ext.toLowerCase();
  if (["jpg", "jpeg", "png", "gif", "webp", "bmp", "heic", "heif", "svg", "tiff"].includes(e))
    return "image";
  if (["mp4", "mkv", "mov", "avi", "webm", "3gp", "m4v", "flv", "wmv"].includes(e))
    return "video";
  if (["mp3", "wav", "flac", "aac", "ogg", "m4a", "opus", "wma"].includes(e))
    return "audio";
  if (["pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "rtf", "odt", "csv"].includes(e))
    return "document";
  if (["zip", "rar", "7z", "tar", "gz", "bz2", "xz", "apk"].includes(e))
    return "archive";
  if (["js", "ts", "tsx", "jsx", "json", "html", "css", "py", "java", "kt", "c", "cpp", "go", "rs", "xml"].includes(e))
    return "code";
  return "file";
}
