export interface FileTypeInfo {
  ext: string;
  size: number;
  count: number;
}

export interface FileEntry {
  name: string;
  path: string;
  size: number;
  ext: string;
}

export interface FolderNode {
  name: string;
  path: string;
  totalSize: number;
  directFilesSize: number;
  fileTypes: FileTypeInfo[];
  files: FileEntry[];
  children: FolderNode[];
}

export type DriveType = 'removable' | 'fixed' | 'network' | 'cd' | 'ram' | 'unknown';

export interface DriveInfo {
  path: string;
  label: string;
  type: DriveType;
  totalSize?: number;
  freeSize?: number;
  readable: boolean;
}

export interface PortableDevice {
  name: string;
  status?: string;
}

export interface DeviceScan {
  drives: DriveInfo[];
  portableDevices: PortableDevice[];
  platform: string;
}

export function formatSize(bytes: number): string {
  if (bytes === 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  const val = bytes / Math.pow(1024, i);
  return `${val.toFixed(i === 0 ? 0 : 1)} ${units[i]}`;
}

export function extOf(fileName: string): string {
  const dotIdx = fileName.lastIndexOf('.');
  return dotIdx > 0 ? fileName.slice(dotIdx).toLowerCase() : '(sin extensión)';
}

interface TempNode {
  name: string;
  path: string;
  children: Map<string, TempNode>;
  fileTypesMap: Record<string, { size: number; count: number }>;
  files: FileEntry[];
  directFilesSize: number;
}

export interface FileLike {
  webkitRelativePath: string;
  size: number;
}

export function buildTreeFromFiles(files: ReadonlyArray<FileLike>): FolderNode | null {
  if (files.length === 0) return null;

  const rootName = files[0].webkitRelativePath.split('/')[0] || 'carpeta';
  const root: TempNode = {
    name: rootName,
    path: rootName,
    children: new Map(),
    fileTypesMap: {},
    files: [],
    directFilesSize: 0,
  };

  for (const file of files) {
    const parts = file.webkitRelativePath.split('/');
    if (parts.length < 2) continue;

    let current = root;
    for (let i = 1; i < parts.length - 1; i++) {
      const folderName = parts[i];
      if (!current.children.has(folderName)) {
        current.children.set(folderName, {
          name: folderName,
          path: parts.slice(0, i + 1).join('/'),
          children: new Map(),
          fileTypesMap: {},
          files: [],
          directFilesSize: 0,
        });
      }
      current = current.children.get(folderName)!;
    }

    const fileName = parts[parts.length - 1];
    const ext = extOf(fileName);
    current.directFilesSize += file.size;
    current.files.push({ name: fileName, path: file.webkitRelativePath, size: file.size, ext });
    if (!current.fileTypesMap[ext]) current.fileTypesMap[ext] = { size: 0, count: 0 };
    current.fileTypesMap[ext].size += file.size;
    current.fileTypesMap[ext].count++;
  }

  function convert(node: TempNode): FolderNode {
    const children = Array.from(node.children.values()).map(convert);
    const childrenSize = children.reduce((sum, c) => sum + c.totalSize, 0);

    // Recursive file-type aggregation: direct files + every descendant's types.
    const allTypes: Record<string, { size: number; count: number }> = {};
    for (const [ext, data] of Object.entries(node.fileTypesMap)) {
      allTypes[ext] = { size: data.size, count: data.count };
    }
    for (const child of children) {
      for (const ft of child.fileTypes) {
        if (!allTypes[ft.ext]) allTypes[ft.ext] = { size: 0, count: 0 };
        allTypes[ft.ext].size += ft.size;
        allTypes[ft.ext].count += ft.count;
      }
    }

    return {
      name: node.name,
      path: node.path,
      totalSize: node.directFilesSize + childrenSize,
      directFilesSize: node.directFilesSize,
      fileTypes: Object.entries(allTypes)
        .map(([ext, data]) => ({ ext, ...data }))
        .sort((a, b) => b.size - a.size),
      files: node.files,
      children: children.sort((a, b) => b.totalSize - a.totalSize),
    };
  }

  return convert(root);
}
