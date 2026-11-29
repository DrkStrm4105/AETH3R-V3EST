import * as FileSystem from "expo-file-system/legacy";
import * as IntentLauncher from "expo-intent-launcher";
import * as Sharing from "expo-sharing";
import { Platform } from "react-native";

import type { FileEntry } from "./types";

const MIME_BY_EXT: Record<string, string> = {
  jpg: "image/jpeg",
  jpeg: "image/jpeg",
  png: "image/png",
  gif: "image/gif",
  webp: "image/webp",
  heic: "image/heic",
  mp4: "video/mp4",
  mkv: "video/x-matroska",
  mov: "video/quicktime",
  webm: "video/webm",
  mp3: "audio/mpeg",
  wav: "audio/wav",
  flac: "audio/flac",
  m4a: "audio/mp4",
  ogg: "audio/ogg",
  pdf: "application/pdf",
  doc: "application/msword",
  docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  xls: "application/vnd.ms-excel",
  xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  ppt: "application/vnd.ms-powerpoint",
  pptx: "application/vnd.openxmlformats-officedocument.presentationml.presentation",
  txt: "text/plain",
  csv: "text/csv",
  json: "application/json",
  zip: "application/zip",
  apk: "application/vnd.android.package-archive",
};

function mimeForExt(ext: string): string {
  return MIME_BY_EXT[ext.toLowerCase()] ?? "*/*";
}

function sanitize(name: string): string {
  return name.replace(/[^a-zA-Z0-9._-]/g, "_").slice(-100) || "archivo";
}

/**
 * Ensure a file is reachable as a local file:// inside the app cache so it can
 * be shared/opened via FileProvider. SAF content:// URIs and external file://
 * URIs are copied into the cache first.
 */
async function ensureLocalCopy(file: FileEntry): Promise<string> {
  const cache = FileSystem.cacheDirectory ?? "";
  if (file.uri.startsWith(cache)) return file.uri;
  const dest = `${cache}open-${Date.now()}-${sanitize(file.name)}`;
  await FileSystem.copyAsync({ from: file.uri, to: dest });
  return dest;
}

/** Open a file with the default app (Android VIEW intent), falling back to the share sheet. */
export async function openFile(file: FileEntry): Promise<void> {
  const local = await ensureLocalCopy(file);
  const mime = mimeForExt(file.ext);
  if (Platform.OS === "android") {
    try {
      const contentUri = await FileSystem.getContentUriAsync(local);
      await IntentLauncher.startActivityAsync("android.intent.action.VIEW", {
        data: contentUri,
        flags: 1,
        type: mime,
      });
      return;
    } catch {
      // Fall through to sharing if no app can handle the VIEW intent.
    }
  }
  await shareLocal(local, file.name, mime);
}

async function shareLocal(uri: string, name: string, mime: string): Promise<void> {
  if (!(await Sharing.isAvailableAsync())) {
    throw new Error("Compartir no está disponible en este dispositivo.");
  }
  await Sharing.shareAsync(uri, { mimeType: mime, dialogTitle: name });
}

/** Share a file via the system share sheet. */
export async function shareFile(file: FileEntry): Promise<void> {
  const local = await ensureLocalCopy(file);
  await shareLocal(local, file.name, mimeForExt(file.ext));
}

/** Permanently delete a file (SAF content URI or external file URI). */
export async function deleteFile(file: FileEntry): Promise<void> {
  if (file.uri.startsWith("content://")) {
    await FileSystem.StorageAccessFramework.deleteAsync(file.uri);
  } else {
    await FileSystem.deleteAsync(file.uri, { idempotent: true });
  }
}
