import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('electronAPI', {
  selectFolder: (): Promise<string | null> => ipcRenderer.invoke('select-folder'),
  scanFolder: (folderPath: string): Promise<unknown> => ipcRenderer.invoke('scan-folder', folderPath),
  listDevices: (): Promise<unknown> => ipcRenderer.invoke('list-devices'),
  listDirectory: (path: string) => ipcRenderer.invoke('explorer:list', path),
  readText: (path: string) => ipcRenderer.invoke('explorer:read', path),
  saveText: (path: string, text: string, revision: string) => ipcRenderer.invoke('explorer:save', path, text, revision),
  createEntry: (parent: string, name: string, kind: 'file' | 'directory') => ipcRenderer.invoke('explorer:create', parent, name, kind),
  renameEntry: (path: string, name: string) => ipcRenderer.invoke('explorer:rename', path, name),
  setEditorDirty: (dirty: boolean) => ipcRenderer.send('explorer:dirty', dirty),
});
