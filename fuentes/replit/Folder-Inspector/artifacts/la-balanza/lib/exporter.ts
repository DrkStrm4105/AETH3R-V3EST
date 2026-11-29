import * as FileSystem from "expo-file-system/legacy";
import * as Sharing from "expo-sharing";

import { formatSize } from "./format";
import type { ScanResult, TreeNode } from "./types";

function csvCell(value: string | number): string {
  const s = String(value);
  if (/[",\n]/.test(s)) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
}

function walkFolders(
  node: TreeNode,
  path: string,
  rows: { path: string; node: TreeNode }[],
): void {
  if (!node.isDirectory) return;
  rows.push({ path, node });
  for (const child of node.children ?? []) {
    if (child.isDirectory) walkFolders(child, `${path}/${child.name}`, rows);
  }
}

export function buildCSV(result: ScanResult): string {
  const lines: string[] = [];
  lines.push("La Balanza — análisis de almacenamiento");
  lines.push(`Origen,${csvCell(result.rootLabel)}`);
  lines.push(`Fecha,${csvCell(new Date(result.scannedAt).toLocaleString("es-ES"))}`);
  lines.push(`Tamaño total,${csvCell(formatSize(result.root.size))}`);
  lines.push(`Archivos totales,${result.root.fileCount}`);
  lines.push("");

  lines.push("Carpetas");
  lines.push("Ruta,TamañoBytes,TamañoLegible,Archivos");
  const folders: { path: string; node: TreeNode }[] = [];
  walkFolders(result.root, result.rootLabel, folders);
  folders.sort((a, b) => b.node.size - a.node.size);
  for (const f of folders) {
    lines.push(
      [
        csvCell(f.path),
        f.node.size,
        csvCell(formatSize(f.node.size)),
        f.node.fileCount,
      ].join(","),
    );
  }
  lines.push("");

  lines.push("Tipos de archivo (global)");
  lines.push("Extensión,Cantidad,TamañoBytes,TamañoLegible");
  const types = Object.values(result.root.fileTypes).sort((a, b) => b.size - a.size);
  for (const t of types) {
    lines.push(
      [csvCell(t.ext), t.count, t.size, csvCell(formatSize(t.size))].join(","),
    );
  }

  return lines.join("\n");
}

function serializeNode(node: TreeNode): unknown {
  return {
    name: node.name,
    isDirectory: node.isDirectory,
    size: node.size,
    fileCount: node.fileCount,
    fileTypes: Object.values(node.fileTypes),
    children: node.children?.map(serializeNode),
  };
}

export function buildJSON(result: ScanResult): string {
  return JSON.stringify(
    {
      source: result.rootLabel,
      scannedAt: new Date(result.scannedAt).toISOString(),
      totalSize: result.root.size,
      totalFiles: result.root.fileCount,
      method: result.method,
      tree: serializeNode(result.root),
    },
    null,
    2,
  );
}

/**
 * Build an export file and open the system share sheet so the user can save it
 * to Downloads, Drive, or send it elsewhere.
 */
export async function exportAndShare(
  result: ScanResult,
  format: "csv" | "json",
): Promise<void> {
  const content = format === "csv" ? buildCSV(result) : buildJSON(result);
  const stamp = new Date(result.scannedAt)
    .toISOString()
    .replace(/[:.]/g, "-")
    .slice(0, 19);
  const fileName = `la-balanza-${stamp}.${format}`;
  const uri = `${FileSystem.cacheDirectory}${fileName}`;

  await FileSystem.writeAsStringAsync(uri, content, {
    encoding: FileSystem.EncodingType.UTF8,
  });

  if (!(await Sharing.isAvailableAsync())) {
    throw new Error("Compartir no está disponible en este dispositivo.");
  }

  await Sharing.shareAsync(uri, {
    mimeType: format === "csv" ? "text/csv" : "application/json",
    dialogTitle: "Exportar análisis",
    UTI: format === "csv" ? "public.comma-separated-values-text" : "public.json",
  });
}
