import * as fs from 'node:fs';
import * as path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';
import type { ExplorerEntry, TextDocument } from '../src/explorerApi';

const MAX_BYTES = 2 * 1024 * 1024;
const digest = (bytes: Buffer) => createHash('sha256').update(bytes).digest('hex');

/** Only the explicitly scanned root is available to editing IPC. */
export class LocalExplorer {
  private root: string | null = null;

  authorize(root: string) {
    this.root = fs.realpathSync(root);
  }

  private checked(input: string): string {
    if (!this.root || typeof input !== 'string' || !path.isAbsolute(input))
      throw new Error('Selecciona una carpeta antes de explorar.');
    const absolute = path.resolve(input);
    const relative = path.relative(this.root, absolute);
    if (relative === '..' || relative.startsWith(`..${path.sep}`) || path.isAbsolute(relative))
      throw new Error('La ruta está fuera de la carpeta seleccionada.');
    let current = this.root;
    for (const segment of relative.split(path.sep).filter(Boolean)) {
      current = path.join(current, segment);
      if (fs.lstatSync(current).isSymbolicLink())
        throw new Error('Los enlaces simbólicos no se pueden editar.');
    }
    return absolute;
  }

  private name(name: string) {
    if (typeof name !== 'string' || !name || name.length > 255 ||
        /[<>:"/\\|?*\u0000-\u001f]/.test(name) || /[. ]$/.test(name) ||
        /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(name))
      throw new Error('Nombre no válido. No uses rutas, caracteres reservados ni puntos o espacios al final.');
    return name;
  }

  listDirectory(input: string): ExplorerEntry[] {
    const dir = this.checked(input);
    return fs.readdirSync(dir, { withFileTypes: true })
      .filter(entry => entry.isDirectory() || entry.isFile())
      .map(entry => {
        const full = path.join(dir, entry.name);
        return { name: entry.name, path: full, kind: entry.isDirectory() ? 'directory' : 'file',
          size: entry.isFile() ? fs.statSync(full).size : 0 };
      });
  }

  readText(input: string): TextDocument {
    const full = this.checked(input);
    const stat = fs.statSync(full);
    if (!stat.isFile()) throw new Error('Selecciona un archivo de texto.');
    if (stat.size > MAX_BYTES) throw new Error('El editor admite archivos de hasta 2 MiB.');
    const bytes = fs.readFileSync(full);
    let text: string;
    try {
      text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
    } catch {
      throw new Error('Este archivo no es texto UTF-8. No se modificó.');
    }
    if (/[\u0000-\u0008\u000e-\u001f]/.test(text))
      throw new Error('Este archivo parece binario y no se puede editar como texto.');
    return { path: full, text, revision: digest(bytes) };
  }

  saveText(input: string, text: string, revision: string): TextDocument {
    const full = this.checked(input);
    if (typeof text !== 'string' || Buffer.byteLength(text, 'utf8') > MAX_BYTES)
      throw new Error('El texto supera el límite de 2 MiB.');
    if (/[\u0000-\u0008\u000e-\u001f]/.test(text))
      throw new Error('El texto contiene caracteres binarios. No se guardó.');
    const original = this.readText(full);
    if (original.revision !== revision)
      throw new Error('El archivo cambió fuera del editor. Conserva tu texto y vuelve a abrirlo antes de guardar.');
    const stat = fs.statSync(full);
    if (stat.nlink > 1) throw new Error('No se editan archivos con enlaces físicos.');
    fs.accessSync(full, fs.constants.W_OK);
    const temp = path.join(path.dirname(full), `.editor-${randomUUID()}.tmp`);
    try {
      const fd = fs.openSync(temp, 'wx', stat.mode);
      try {
        fs.writeFileSync(fd, text, 'utf8');
        fs.fsyncSync(fd);
      } finally { fs.closeSync(fd); }
      // Recheck before replacing: never silently overwrite an external edit.
      this.checked(full);
      if (digest(fs.readFileSync(full)) !== revision)
        throw new Error('El archivo cambió durante el guardado. Tu texto sigue en el editor.');
      fs.renameSync(temp, full);
    } finally {
      if (fs.existsSync(temp)) fs.unlinkSync(temp);
    }
    return this.readText(full);
  }

  createEntry(parent: string, name: string, kind: 'file' | 'directory'): string {
    const dir = this.checked(parent);
    const target = path.join(dir, this.name(name));
    if (kind === 'directory') fs.mkdirSync(target);
    else if (kind === 'file') fs.closeSync(fs.openSync(target, 'wx'));
    else throw new Error('Tipo de entrada no válido.');
    return target;
  }

  renameEntry(input: string, name: string): string {
    const full = this.checked(input);
    if (full === this.root) throw new Error('No se puede renombrar la carpeta raíz seleccionada.');
    const target = path.join(path.dirname(full), this.name(name));
    if (target === full) return full;
    if (fs.existsSync(target)) throw new Error('Ya existe un elemento con ese nombre. No se sobrescribió.');
    fs.renameSync(full, target);
    return target;
  }
}
