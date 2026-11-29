import * as FileSystem from "expo-file-system/legacy";
import { Directory, File } from "expo-file-system";

import { decodeSafName, extOf } from "./format";
import type {
  FileEntry,
  FileTypeMap,
  ScanMethod,
  ScanProgress,
  ScanResult,
  TreeNode,
} from "./types";

export class CancelError extends Error {
  constructor() {
    super("cancelled");
    this.name = "CancelError";
  }
}

export class PermissionDeniedError extends Error {
  constructor() {
    super("permission-denied");
    this.name = "PermissionDeniedError";
  }
}

export class NoAccessError extends Error {
  constructor() {
    super("no-access");
    this.name = "NoAccessError";
  }
}

type ProgressFn = (p: ScanProgress) => void;
type CancelFn = () => boolean;
interface EntryInfo {
  exists: boolean;
  isDirectory?: boolean;
  size?: number;
  modificationTime?: number;
}
interface ScanChild {
  uri: string;
  name: string;
  readInfo?: () => EntryInfo;
}
type ListChildrenFn = (node: TreeNode) => Promise<ScanChild[]>;

const BATCH = 48;

const yieldToUI = (): Promise<void> =>
  new Promise((resolve) => setTimeout(resolve, 0));

function addFileType(map: FileTypeMap, ext: string, size: number): void {
  const existing = map[ext];
  if (existing) {
    existing.count += 1;
    existing.size += size;
  } else {
    map[ext] = { ext, count: 1, size };
  }
}

function mergeFileTypes(target: FileTypeMap, source: FileTypeMap): void {
  for (const key of Object.keys(source)) {
    const s = source[key];
    const t = target[key];
    if (t) {
      t.count += s.count;
      t.size += s.size;
    } else {
      target[key] = { ext: s.ext, count: s.count, size: s.size };
    }
  }
}

async function buildTree(
  rootUri: string,
  rootName: string,
  method: ScanMethod,
  listChildren: ListChildrenFn,
  onProgress: ProgressFn,
  shouldCancel: CancelFn,
): Promise<ScanResult> {
  const allFiles: FileEntry[] = [];
  let unreadableEntries = 0;
  const progress: ScanProgress = {
    folders: 0,
    files: 0,
    bytes: 0,
    currentPath: rootName,
  };
  let lastEmit = 0;
  const emit = (force = false): void => {
    const now = Date.now();
    if (force || now - lastEmit > 120) {
      lastEmit = now;
      onProgress({ ...progress });
    }
  };

  const root: TreeNode = {
    name: rootName,
    uri: rootUri,
    isDirectory: true,
    size: 0,
    fileCount: 0,
    fileTypes: {},
    children: [],
  };

  async function recurse(node: TreeNode, path: string): Promise<void> {
    if (shouldCancel()) throw new CancelError();
    progress.folders += 1;
    progress.currentPath = path;
    emit();

    let children: ScanChild[];
    try {
      children = await listChildren(node);
    } catch (error) {
      if (node === root) throw error;
      unreadableEntries += 1;
      return;
    }

    for (let i = 0; i < children.length; i += BATCH) {
      if (shouldCancel()) throw new CancelError();
      const slice = children.slice(i, i + BATCH);
      const infos = await Promise.all(
        slice.map(async (c) => {
          try {
            const info: EntryInfo = c.readInfo
              ? c.readInfo()
              : await FileSystem.getInfoAsync(c.uri);
            return { c, info };
          } catch {
            return { c, info: null };
          }
        }),
      );

      for (const { c, info } of infos) {
        if (!info || !info.exists) {
          unreadableEntries += 1;
          continue;
        }
        if (info.isDirectory) {
          const dir: TreeNode = {
            name: c.name,
            uri: c.uri,
            isDirectory: true,
            size: 0,
            fileCount: 0,
            fileTypes: {},
            children: [],
          };
          node.children!.push(dir);
          await recurse(dir, `${path}/${c.name}`);
          node.size += dir.size;
          node.fileCount += dir.fileCount;
          mergeFileTypes(node.fileTypes, dir.fileTypes);
        } else {
          if (typeof info.size !== "number" || !Number.isFinite(info.size) || info.size < 0) {
            unreadableEntries += 1;
            continue;
          }
          const size = info.size;
          const ext = extOf(c.name);
          const fileNode: TreeNode = {
            name: c.name,
            uri: c.uri,
            isDirectory: false,
            size,
            fileCount: 1,
            fileTypes: { [ext]: { ext, count: 1, size } },
            modificationTime: info.modificationTime,
          };
          node.children!.push(fileNode);
          node.size += size;
          node.fileCount += 1;
          addFileType(node.fileTypes, ext, size);
          allFiles.push({
            name: c.name,
            uri: c.uri,
            size,
            ext,
            path,
            modificationTime: info.modificationTime,
          });
          progress.files += 1;
          progress.bytes += size;
        }
      }
      emit();
      await yieldToUI();
    }

    node.children!.sort((a, b) => b.size - a.size);
  }

  await recurse(root, rootName);
  emit(true);
  allFiles.sort((a, b) => b.size - a.size);

  return {
    root,
    allFiles,
    scannedAt: Date.now(),
    method,
    rootLabel: rootName,
    unreadableEntries,
  };
}

/**
 * Scan a user-granted folder via the Storage Access Framework. Works in both
 * Expo Go and a compiled APK. If `existingUri` is provided we try to reuse a
 * previously granted folder, falling back to a fresh permission request.
 */
export async function scanWithSAF(
  existingUri: string | null,
  onProgress: ProgressFn,
  shouldCancel: CancelFn,
): Promise<{ result: ScanResult; directoryUri: string }> {
  const SAF = FileSystem.StorageAccessFramework;
  let directoryUri = existingUri;

  if (!directoryUri) {
    const perm = await SAF.requestDirectoryPermissionsAsync();
    if (!perm.granted) throw new PermissionDeniedError();
    directoryUri = perm.directoryUri;
  } else {
    try {
      await SAF.readDirectoryAsync(directoryUri);
    } catch {
      const perm = await SAF.requestDirectoryPermissionsAsync();
      if (!perm.granted) throw new PermissionDeniedError();
      directoryUri = perm.directoryUri;
    }
  }

  const rootName = decodeSafName(directoryUri);
  const listChildren: ListChildrenFn = async (node) => {
    // Legacy getInfoAsync(content://) always reports isDirectory=false and
    // uses InputStream.available() for size. SDK 58's typed SAF entries use
    // DocumentFile metadata instead. Never call Directory.info(): it computes
    // a recursive size, duplicating the entire traversal at every level.
    return new Directory(node.uri).list().map((entry) => ({
      uri: entry.uri,
      name: decodeSafName(entry.uri),
      readInfo: (): EntryInfo => {
        if (entry instanceof Directory) return { exists: true, isDirectory: true };
        const info = (entry as File).info();
        return {
          exists: info.exists,
          isDirectory: false,
          size: info.size,
          modificationTime: info.modificationTime == null ? undefined : info.modificationTime / 1000,
        };
      },
    }));
  };

  const result = await buildTree(
    directoryUri,
    rootName,
    "saf",
    listChildren,
    onProgress,
    shouldCancel,
  );
  return { result, directoryUri };
}

function joinFileUri(base: string, name: string): string {
  return `${base.replace(/\/$/, "")}/${encodeURIComponent(name)}`;
}

/**
 * Scan the whole internal storage tree via file:// URIs. Requires the
 * MANAGE_EXTERNAL_STORAGE ("All files access") permission and a compiled APK;
 * it is NOT available in Expo Go. Throws NoAccessError when the root cannot be
 * listed (e.g. permission not granted or sandbox restriction).
 */
export async function scanFullStorage(
  onProgress: ProgressFn,
  shouldCancel: CancelFn,
): Promise<ScanResult> {
  const rootUri = "file:///storage/emulated/0";
  try {
    await FileSystem.readDirectoryAsync(rootUri);
  } catch {
    throw new NoAccessError();
  }

  const listChildren: ListChildrenFn = async (node) => {
    const names = await FileSystem.readDirectoryAsync(node.uri);
    return names.map((n) => ({ uri: joinFileUri(node.uri, n), name: n }));
  };

  return buildTree(
    rootUri,
    "Almacenamiento interno",
    "full",
    listChildren,
    onProgress,
    shouldCancel,
  );
}
