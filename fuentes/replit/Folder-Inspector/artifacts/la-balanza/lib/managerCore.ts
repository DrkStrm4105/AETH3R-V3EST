/** Filesystem-independent safety rules; shared by Android operations and tests. */
export const STORAGE_ROOT = "file:///storage/emulated/0";

export interface ManagedEntry {
  uri: string;
  name: string;
  isDirectory: boolean;
  size: number;
  modificationTime?: number;
}

export interface ManagerFS {
  info(uri: string): Promise<{ exists: boolean; isDirectory?: boolean; size?: number; modificationTime?: number }>;
  list(uri: string): Promise<string[]>;
  mkdir(uri: string): Promise<void>;
  copy(from: string, to: string): Promise<void>;
  move(from: string, to: string): Promise<void>;
  remove(uri: string): Promise<void>;
}

export function safePath(uri: string, mutation = false): string {
  const path = decodeURIComponent(uri).replace(/\/+$/, "");
  if (path !== STORAGE_ROOT && !path.startsWith(`${STORAGE_ROOT}/`)) {
    throw new Error("Solo se permite gestionar el almacenamiento compartido interno.");
  }
  if (path.split("/").some((p) => p === "." || p === "..") || /[\u0000-\u001f\\]/.test(path)) {
    throw new Error("Ruta no válida.");
  }
  if (/^file:\/\/\/storage\/emulated\/0\/Android\/(data|obb)(\/|$)/i.test(path)) {
    throw new Error("Android protege esta carpeta. El acceso ampliado no elimina esa restricción.");
  }
  if (mutation && (path === STORAGE_ROOT || path === `${STORAGE_ROOT}/Android`)) {
    throw new Error("No se puede modificar la raíz del almacenamiento ni la carpeta Android.");
  }
  return path;
}

export function childUri(parent: string, name: string): string {
  safePath(parent);
  if (!name.trim() || name !== name.trim() || name === "." || name === ".." ||
      /[/\\\u0000-\u001f]/.test(name) || new TextEncoder().encode(name).length > 240) {
    throw new Error("Usa un nombre de hasta 240 bytes, sin barras ni espacios al principio o al final.");
  }
  const uri = `${parent.replace(/\/+$/, "")}/${encodeURIComponent(name)}`;
  safePath(uri, true);
  return uri;
}

export function createManager(fs: ManagerFS) {
  async function exists(uri: string) {
    safePath(uri);
    const info = await fs.info(uri);
    if (!info.exists) throw new Error("El elemento ya no existe. Actualiza la carpeta.");
    return info;
  }
  async function vacant(uri: string) {
    safePath(uri, true);
    if ((await fs.info(uri)).exists) throw new Error("Ya existe un elemento con ese nombre. No se ha sobrescrito.");
  }
  async function folder(uri: string) {
    if (!(await exists(uri)).isDirectory) throw new Error("El destino no es una carpeta.");
  }
  return {
    async list(uri: string): Promise<ManagedEntry[]> {
      safePath(uri);
      await folder(uri);
      const names = await fs.list(uri);
      const entries: ManagedEntry[] = [];
      for (let i = 0; i < names.length; i += 12) {
        const batch = await Promise.all(names.slice(i, i + 12).map(async (name) => {
          const path = `${uri.replace(/\/+$/, "")}/${encodeURIComponent(name)}`;
          // Protected Android subfolders are never traversed by this manager.
          const info = await fs.info(path);
          return info.exists ? {
            uri: path, name, isDirectory: !!info.isDirectory,
            size: info.size ?? 0, modificationTime: info.modificationTime,
          } : null;
        }));
        for (const entry of batch) if (entry) entries.push(entry);
      }
      return entries;
    },
    async mkdir(parent: string, name: string) {
      await folder(parent);
      const to = childUri(parent, name);
      await vacant(to);
      await fs.mkdir(to);
    },
    async transfer(from: string, parent: string, name: string, mode: "copy" | "move") {
      const source = safePath(from, true);
      await exists(from);
      await folder(parent);
      const to = childUri(parent, name);
      const target = safePath(to, true);
      if (target === source || target.startsWith(`${source}/`)) {
        throw new Error("El destino no puede ser el propio elemento ni estar dentro de él.");
      }
      await vacant(to);
      try {
        if (mode === "copy") await fs.copy(from, to);
        else await fs.move(from, to);
      } catch (error) {
        throw new Error(`La operación no se completó. Revisa origen y destino; puede haber contenido parcial en ${decodeURIComponent(to)}. ${error instanceof Error ? error.message : ""}`);
      }
    },
    async remove(uri: string) {
      safePath(uri, true);
      await exists(uri);
      await fs.remove(uri);
    },
  };
}
