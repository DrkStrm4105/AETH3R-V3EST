import test from "node:test";
import assert from "node:assert/strict";
import * as fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { createManager, childUri, safePath, STORAGE_ROOT as root } from "../lib/managerCore.ts";

async function fixture(t) {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), "balanza-manager-"));
  t.after(() => fs.rm(temp, { recursive: true, force: true }));
  const local = (uri) => path.join(temp, decodeURIComponent(uri).slice(root.length));
  const manager = createManager({
    info: async (uri) => {
      try {
        const s = await fs.stat(local(uri));
        return { exists: true, isDirectory: s.isDirectory(), size: s.size };
      } catch (e) { if (e.code === "ENOENT") return { exists: false }; throw e; }
    },
    list: (uri) => fs.readdir(local(uri)),
    mkdir: (uri) => fs.mkdir(local(uri)),
    copy: (from, to) => fs.cp(local(from), local(to), { recursive: true, force: false, errorOnExist: true }),
    move: (from, to) => fs.rename(local(from), local(to)),
    remove: (uri) => fs.rm(local(uri), { recursive: true }),
  });
  return { temp, local, manager };
}

test("rejects traversal, private paths, protected Android folders and root mutations", () => {
  for (const uri of [
    "file:///data/user/0", `${root}/../secret`, `${root}/%2e%2e/secret`,
    `${root}/Android/data/example`, `${root}/Android/obb`, `${root}/bad%00name`,
  ]) assert.throws(() => safePath(uri));
  assert.throws(() => safePath(root, true));
  assert.throws(() => safePath(`${root}/Android`, true));
  assert.equal(safePath(`${root}/Android/media`), `${root}/Android/media`);
});

test("validates names without losing accents or literal percent characters", () => {
  for (const name of ["", "..", ".", " x", "x ", "a/b", "a\\b", "\u0000", "a".repeat(241)]) {
    assert.throws(() => childUri(root, name));
  }
  assert.equal(childUri(root, "Dibujo 50% á.png"), `${root}/Dibujo%2050%25%20%C3%A1.png`);
});

test("creates and lists empty folders", async (t) => {
  const { manager } = await fixture(t);
  await manager.mkdir(root, "Vacía");
  const entries = await manager.list(root);
  assert.equal(entries[0].name, "Vacía");
  assert.equal(entries[0].isDirectory, true);
  assert.deepEqual(await manager.list(childUri(root, "Vacía")), []);
});

test("copies complete nested folders and keeps the original", async (t) => {
  const { manager, temp } = await fixture(t);
  await fs.mkdir(path.join(temp, "Origen", "Sub"), { recursive: true });
  await fs.writeFile(path.join(temp, "Origen", "Sub", "dibujo.txt"), "Contenido original");
  await manager.transfer(`${root}/Origen`, root, "Copia", "copy");
  assert.equal(await fs.readFile(path.join(temp, "Copia", "Sub", "dibujo.txt"), "utf8"), "Contenido original");
  assert.equal(await fs.readFile(path.join(temp, "Origen", "Sub", "dibujo.txt"), "utf8"), "Contenido original");
});

test("moves files to a selected folder", async (t) => {
  const { manager, temp } = await fixture(t);
  await fs.writeFile(path.join(temp, "nota.txt"), "nota");
  await manager.mkdir(root, "Destino");
  await manager.transfer(`${root}/nota.txt`, `${root}/Destino`, "nota.txt", "move");
  assert.equal(await fs.readFile(path.join(temp, "Destino", "nota.txt"), "utf8"), "nota");
  await assert.rejects(fs.stat(path.join(temp, "nota.txt")), { code: "ENOENT" });
});

test("renames folders while preserving contents", async (t) => {
  const { manager, temp } = await fixture(t);
  await manager.mkdir(root, "Antes");
  await fs.writeFile(path.join(temp, "Antes", "nota.txt"), "nota");
  await manager.transfer(`${root}/Antes`, root, "Después", "move");
  assert.equal(await fs.readFile(path.join(temp, "Después", "nota.txt"), "utf8"), "nota");
});

test("never overwrites an existing destination", async (t) => {
  const { manager, temp } = await fixture(t);
  await fs.writeFile(path.join(temp, "a.txt"), "A");
  await fs.writeFile(path.join(temp, "b.txt"), "B");
  for (const mode of ["copy", "move"]) {
    await assert.rejects(manager.transfer(`${root}/a.txt`, root, "b.txt", mode), /Ya existe/);
  }
  assert.equal(await fs.readFile(path.join(temp, "a.txt"), "utf8"), "A");
  assert.equal(await fs.readFile(path.join(temp, "b.txt"), "utf8"), "B");
});

test("rejects copying or moving a folder into itself", async (t) => {
  const { manager } = await fixture(t);
  await manager.mkdir(root, "Origen");
  await manager.mkdir(`${root}/Origen`, "Sub");
  for (const mode of ["copy", "move"]) {
    await assert.rejects(manager.transfer(`${root}/Origen`, `${root}/Origen/Sub`, "Duplicado", mode), /dentro de él/);
    await assert.rejects(manager.transfer(`${root}/Origen`, root, "Origen", mode), /propio elemento/);
  }
});

test("rejects a missing source, non-folder destination and duplicate folder creation", async (t) => {
  const { manager, temp } = await fixture(t);
  await fs.writeFile(path.join(temp, "nota.txt"), "nota");
  await assert.rejects(manager.transfer(`${root}/ausente`, root, "copia", "copy"), /ya no existe/);
  await assert.rejects(manager.mkdir(`${root}/nota.txt`, "Sub"), /no es una carpeta/);
  await assert.rejects(manager.mkdir(root, "nota.txt"), /Ya existe/);
});

test("deletes a selected folder recursively but refuses storage root", async (t) => {
  const { manager, temp } = await fixture(t);
  await manager.mkdir(root, "Eliminar");
  await fs.writeFile(path.join(temp, "Eliminar", "nota.txt"), "nota");
  await manager.remove(`${root}/Eliminar`);
  await assert.rejects(fs.stat(path.join(temp, "Eliminar")), { code: "ENOENT" });
  await assert.rejects(manager.remove(root), /raíz/);
  await assert.rejects(manager.remove(`${root}/ausente`), /ya no existe/);
});

test("surfaces failed transfers rather than reporting success", async () => {
  const manager = createManager({
    info: async (uri) => ({ exists: uri !== `${root}/Copia`, isDirectory: true }),
    list: async () => [],
    mkdir: async () => {},
    copy: async () => { throw new Error("Sin espacio"); },
    move: async () => { throw new Error("Sin permiso"); },
    remove: async () => {},
  });
  await assert.rejects(manager.transfer(`${root}/Origen`, root, "Copia", "copy"), /contenido parcial.*Sin espacio/);
  await assert.rejects(manager.transfer(`${root}/Origen`, root, "Copia", "move"), /Sin permiso/);
});
