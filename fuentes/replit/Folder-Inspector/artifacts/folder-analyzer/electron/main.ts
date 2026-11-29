import { app, BrowserWindow, ipcMain, dialog } from 'electron';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import { execFile } from 'child_process';
import { promisify } from 'util';
import { LocalExplorer } from './explorer';

const explorer = new LocalExplorer();
let editorDirty = false;

const execFileAsync = promisify(execFile);

interface FileTypeInfo {
  ext: string;
  size: number;
  count: number;
}

interface FileEntry {
  name: string;
  path: string;
  size: number;
  ext: string;
}

interface FolderNode {
  name: string;
  path: string;
  totalSize: number;
  directFilesSize: number;
  fileTypes: FileTypeInfo[];
  files: FileEntry[];
  children: FolderNode[];
}

type DriveType = 'removable' | 'fixed' | 'network' | 'cd' | 'ram' | 'unknown';

interface DriveInfo {
  path: string;
  label: string;
  type: DriveType;
  totalSize?: number;
  freeSize?: number;
  readable: boolean;
}

interface PortableDevice {
  name: string;
  status?: string;
}

interface DeviceScan {
  drives: DriveInfo[];
  portableDevices: PortableDevice[];
  platform: string;
}

// Accurate read test (enumerates entries). Used for the single, user-chosen
// scan path so we can show a clear MTP error.
function isReadable(p: string): boolean {
  try {
    fs.readdirSync(p);
    return true;
  } catch {
    return false;
  }
}

// Lightweight permission check (no directory enumeration). Used when listing
// every drive so an offline/spun-down volume can't stall the main process.
function canAccess(p: string): boolean {
  try {
    fs.accessSync(p, fs.constants.R_OK);
    return true;
  } catch {
    return false;
  }
}

const DRIVE_ORDER: Record<DriveType, number> = {
  removable: 0,
  fixed: 1,
  cd: 2,
  network: 3,
  ram: 4,
  unknown: 5,
};

function winDriveType(t: unknown): DriveType {
  switch (Number(t)) {
    case 2: return 'removable';
    case 3: return 'fixed';
    case 4: return 'network';
    case 5: return 'cd';
    case 6: return 'ram';
    default: return 'unknown';
  }
}

function toNum(v: unknown): number | undefined {
  if (v === null || v === undefined || v === '') return undefined;
  const n = Number(v);
  return Number.isFinite(n) ? n : undefined;
}

function asArray<T>(v: T | T[] | null | undefined): T[] {
  if (Array.isArray(v)) return v;
  if (v === null || v === undefined) return [];
  return [v];
}

// Static PowerShell: queries logical disks and portable (MTP/PTP) devices.
// No user input is interpolated.
const PS_DEVICES_SCRIPT = [
  '$d = @(Get-CimInstance Win32_LogicalDisk | Select-Object DeviceID,DriveType,Size,FreeSpace,VolumeName);',
  "$p = @(Get-CimInstance Win32_PnPEntity -Filter \"PNPClass='WPD'\" | Select-Object Name,Status);",
  '[PSCustomObject]@{ drives = $d; portable = $p } | ConvertTo-Json -Depth 4',
].join(' ');

async function listDevicesWindows(): Promise<DeviceScan> {
  const { stdout } = await execFileAsync(
    'powershell.exe',
    ['-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-Command', PS_DEVICES_SCRIPT],
    { timeout: 15000, windowsHide: true, maxBuffer: 4 * 1024 * 1024 },
  );
  const parsed = JSON.parse(stdout) as { drives?: unknown; portable?: unknown };

  const drives: DriveInfo[] = asArray(parsed.drives as Record<string, unknown>[]).map(d => {
    const id = String(d['DeviceID'] ?? '').trim(); // e.g. "E:"
    const drivePath = id.endsWith(':') ? id + '\\' : id;
    const volume = d['VolumeName'] ? String(d['VolumeName']) : '';
    return {
      path: drivePath,
      label: volume ? `${volume} (${id})` : id || 'Unidad',
      type: winDriveType(d['DriveType']),
      totalSize: toNum(d['Size']),
      freeSize: toNum(d['FreeSpace']),
      readable: drivePath ? canAccess(drivePath) : false,
    };
  });

  const portableDevices: PortableDevice[] = asArray(parsed.portable as Record<string, unknown>[]).map(p => ({
    name: String(p['Name'] ?? 'Dispositivo portátil'),
    status: p['Status'] ? String(p['Status']) : undefined,
  }));

  drives.sort((a, b) => DRIVE_ORDER[a.type] - DRIVE_ORDER[b.type]);
  return { drives, portableDevices, platform: 'win32' };
}

function listDevicesUnix(): DeviceScan {
  const user = os.userInfo().username;
  const roots =
    process.platform === 'darwin'
      ? ['/Volumes']
      : ['/media', `/media/${user}`, '/run/media', `/run/media/${user}`, '/mnt'];

  const seen = new Set<string>();
  const drives: DriveInfo[] = [];
  for (const root of roots) {
    let entries: fs.Dirent[] = [];
    try {
      entries = fs.readdirSync(root, { withFileTypes: true });
    } catch {
      continue;
    }
    for (const e of entries) {
      if (!e.isDirectory()) continue;
      const full = path.join(root, e.name);
      if (seen.has(full)) continue;
      seen.add(full);
      let totalSize: number | undefined;
      let freeSize: number | undefined;
      try {
        const st = fs.statfsSync(full);
        totalSize = st.blocks * st.bsize;
        freeSize = st.bavail * st.bsize;
      } catch {
        /* ignore */
      }
      drives.push({
        path: full,
        label: path.basename(full),
        type: 'removable',
        totalSize,
        freeSize,
        readable: canAccess(full),
      });
    }
  }
  return { drives, portableDevices: [], platform: process.platform };
}

function scanFolder(folderPath: string): FolderNode {
  const name = path.basename(folderPath);
  const children: FolderNode[] = [];
  const fileTypesMap: Record<string, { size: number; count: number }> = {};
  const files: FileEntry[] = [];
  let directFilesSize = 0;

  let entries: fs.Dirent[] = [];
  try {
    entries = fs.readdirSync(folderPath, { withFileTypes: true });
  } catch {
    return { name, path: folderPath, totalSize: 0, directFilesSize: 0, fileTypes: [], files: [], children: [] };
  }

  for (const entry of entries) {
    const entryPath = path.join(folderPath, entry.name);
    if (entry.isDirectory()) {
      try {
        const child = scanFolder(entryPath);
        children.push(child);
      } catch {
        // skip unreadable dirs
      }
    } else if (entry.isFile()) {
      try {
        const fileStat = fs.statSync(entryPath);
        const ext = path.extname(entry.name).toLowerCase() || '(sin extensión)';
        directFilesSize += fileStat.size;
        files.push({ name: entry.name, path: entryPath, size: fileStat.size, ext });
        if (!fileTypesMap[ext]) fileTypesMap[ext] = { size: 0, count: 0 };
        fileTypesMap[ext].size += fileStat.size;
        fileTypesMap[ext].count++;
      } catch {
        // skip unreadable files
      }
    }
  }

  const childrenSize = children.reduce((sum, c) => sum + c.totalSize, 0);
  const totalSize = directFilesSize + childrenSize;

  // Recursive file-type aggregation: direct files + every descendant's types.
  const allTypes: Record<string, { size: number; count: number }> = {};
  for (const [ext, data] of Object.entries(fileTypesMap)) {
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
    name,
    path: folderPath,
    totalSize,
    directFilesSize,
    fileTypes: Object.entries(allTypes)
      .map(([ext, data]) => ({ ext, ...data }))
      .sort((a, b) => b.size - a.size),
    files,
    children: children.sort((a, b) => b.totalSize - a.totalSize),
  };
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 800,
    minHeight: 600,
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    title: 'Analizador de Carpetas',
    backgroundColor: '#18191c',
    show: false,
  });

  win.once('ready-to-show', () => win.show());
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', event => event.preventDefault());
  win.on('close', (event) => {
    if (editorDirty && dialog.showMessageBoxSync(win, {
      type: 'warning',
      title: 'Cambios sin guardar',
      message: 'Hay cambios sin guardar. ¿Cerrar y descartarlos?',
      buttons: ['Seguir editando', 'Descartar y cerrar'],
      defaultId: 0,
      cancelId: 0,
      noLink: true,
    }) !== 1) event.preventDefault();
  });

  if (process.env['ELECTRON_DEV']) {
    const port = process.env['DEV_PORT'] || '5173';
    win.loadURL(`http://localhost:${port}/folder-analyzer/`);
  } else {
    win.loadFile(path.join(__dirname, '..', 'dist', 'public', 'index.html'));
  }
}

ipcMain.handle('select-folder', async () => {
  const result = await dialog.showOpenDialog({ properties: ['openDirectory'] });
  if (!result.canceled && result.filePaths.length > 0) {
    return result.filePaths[0];
  }
  return null;
});

ipcMain.handle('scan-folder', async (_event, folderPath: string) => {
  if (typeof folderPath !== 'string' || !folderPath) {
    throw new Error('Ruta no válida.');
  }
  if (!isReadable(folderPath)) {
    throw new Error(
      'No se puede leer esta ubicación. Si es un móvil conectado por USB (MTP), copia la carpeta al PC o usa una tarjeta SD/USB que aparezca como unidad.',
    );
  }
  const canonical = fs.realpathSync(folderPath);
  const tree = scanFolder(canonical);
  explorer.authorize(canonical);
  return tree;
});

function trusted(event: Electron.IpcMainEvent | Electron.IpcMainInvokeEvent) {
  if (event.senderFrame !== event.sender.mainFrame)
    throw new Error('Solicitud no autorizada.');
}
ipcMain.handle('explorer:list', (e, p) => { trusted(e); return explorer.listDirectory(p); });
ipcMain.handle('explorer:read', (e, p) => { trusted(e); return explorer.readText(p); });
ipcMain.handle('explorer:save', (e, p, text, revision) => { trusted(e); return explorer.saveText(p, text, revision); });
ipcMain.handle('explorer:create', (e, p, name, kind) => { trusted(e); return explorer.createEntry(p, name, kind); });
ipcMain.handle('explorer:rename', (e, p, name) => { trusted(e); return explorer.renameEntry(p, name); });
ipcMain.on('explorer:dirty', (e, dirty) => { trusted(e); editorDirty = dirty === true; });

ipcMain.handle('list-devices', async (): Promise<DeviceScan> => {
  try {
    if (process.platform === 'win32') return await listDevicesWindows();
    return listDevicesUnix();
  } catch {
    return { drives: [], portableDevices: [], platform: process.platform };
  }
});

app.whenReady().then(() => {
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
