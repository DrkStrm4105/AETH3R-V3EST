import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { LocalExplorer } from './explorer';

function fixture(fn: (explorer: LocalExplorer, root: string) => void) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'folder-explorer-'));
  try {
    const explorer = new LocalExplorer();
    explorer.authorize(root);
    fn(explorer, root);
  } finally { fs.rmSync(root, { recursive: true, force: true }); }
}

test('create, list, rename file and directory; duplicate never overwrites', () => fixture((e, root) => {
  const dir = e.createEntry(root, 'carpeta', 'directory');
  const file = e.createEntry(dir, 'nota.txt', 'file');
  assert.equal(e.listDirectory(root)[0].kind, 'directory');
  assert.throws(() => e.createEntry(dir, 'nota.txt', 'file'));
  const renamed = e.renameEntry(file, 'nueva.txt');
  assert.ok(fs.existsSync(renamed));
  e.createEntry(dir, 'ocupado.txt', 'file');
  assert.throws(() => e.renameEntry(renamed, 'ocupado.txt'));
  const movedDir = e.renameEntry(dir, 'otra');
  assert.ok(fs.existsSync(path.join(movedDir, 'nueva.txt')));
}));

test('UTF-8, BOM and line endings round-trip; external changes rejected', () => fixture((e, root) => {
  const file = path.join(root, 'texto.txt');
  fs.writeFileSync(file, '\ufeffEspaña\r\nsegunda línea\r\n');
  const doc = e.readText(file);
  const saved = e.saveText(file, doc.text + 'fin\r\n', doc.revision);
  assert.equal(saved.text, '\ufeffEspaña\r\nsegunda línea\r\nfin\r\n');
  fs.writeFileSync(file, 'cambio externo');
  assert.throws(() => e.saveText(file, 'no sobreescribir', saved.revision), /cambió/);
  assert.equal(fs.readFileSync(file, 'utf8'), 'cambio externo');
  assert.equal(fs.readdirSync(root).length, 1);
}));

test('scope, reserved names, symlinks, binaries and size limits', () => fixture((e, root) => {
  assert.throws(() => e.listDirectory(path.dirname(root)), /fuera/);
  assert.throws(() => e.renameEntry(root, 'otro'), /raíz/);
  for (const name of ['../escape', '..', 'CON.txt', 'a/b', 'trailing.', '']) {
    assert.throws(() => e.createEntry(root, name, 'file'));
  }
  const binary = path.join(root, 'binary');
  fs.writeFileSync(binary, Buffer.from([0, 1, 2]));
  assert.throws(() => e.readText(binary), /binario/);
  fs.writeFileSync(binary, Buffer.from([0xff, 0xfe]));
  assert.throws(() => e.readText(binary), /UTF-8/);
  fs.writeFileSync(binary, Buffer.alloc(2 * 1024 * 1024 + 1));
  assert.throws(() => e.readText(binary), /2 MiB/);
  fs.symlinkSync(os.tmpdir(), path.join(root, 'enlace'));
  assert.throws(() => e.listDirectory(path.join(root, 'enlace')), /enlaces/);
}));
