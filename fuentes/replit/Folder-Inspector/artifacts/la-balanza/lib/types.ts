export interface FileTypeInfo {
  ext: string;
  count: number;
  size: number;
}

export type FileTypeMap = Record<string, FileTypeInfo>;

export interface TreeNode {
  name: string;
  uri: string;
  isDirectory: boolean;
  /** Aggregate size in bytes (folders = recursive total, files = own size). */
  size: number;
  /** Recursive file count (files = 1). */
  fileCount: number;
  /** Recursive file-type breakdown, including all nested subfolders. */
  fileTypes: FileTypeMap;
  children?: TreeNode[];
  modificationTime?: number;
}

export interface FileEntry {
  name: string;
  uri: string;
  size: number;
  ext: string;
  /** Human-readable parent path. */
  path: string;
  modificationTime?: number;
}

export type ScanMethod = "saf" | "full";

export interface ScanResult {
  root: TreeNode;
  /** Flat list of every file found, sorted largest-first. */
  allFiles: FileEntry[];
  scannedAt: number;
  method: ScanMethod;
  rootLabel: string;
  /** Entries or directories that could not be read; totals are partial. */
  unreadableEntries?: number;
}

export interface ScanProgress {
  folders: number;
  files: number;
  bytes: number;
  currentPath: string;
}
