import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import vm from "node:vm";

const require = createRequire(import.meta.url);
const ts = require("typescript");
const source = readFileSync(new URL("../lib/scanner.ts", import.meta.url), "utf8");
const compiled = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;

function scanner(nodes) {
  class File {
    constructor(uri) { this.uri = uri; }
    info() {
      if (nodes[this.uri].error) throw new Error("Sin acceso");
      return { exists: true, size: nodes[this.uri].size, modificationTime: 2000 };
    }
  }
  class Directory {
    constructor(uri) { this.uri = uri; }
    list() {
      const node = nodes[this.uri];
      if (node.error) throw new Error("Sin acceso");
      return node.children.map((uri) => nodes[uri].children ? new Directory(uri) : new File(uri));
    }
  }
  const exports = {};
  vm.runInNewContext(compiled, {
    exports, setTimeout, console,
    require(name) {
      if (name === "expo-file-system") return { Directory, File };
      if (name === "expo-file-system/legacy") return {
        getInfoAsync() { throw new Error("SAF must not use legacy metadata"); },
        StorageAccessFramework: {
          readDirectoryAsync: async () => [],
          requestDirectoryPermissionsAsync: async () => ({ granted: true, directoryUri: "content://Pictures" }),
        },
      };
      if (name === "./format") return {
        decodeSafName: (uri) => uri.split("/").at(-1),
        extOf: (name) => name.split(".").at(-1),
      };
      throw new Error(`Unexpected import ${name}`);
    },
  });
  return exports;
}

test("SAF traverses actual folders, totals metadata sizes and never uses legacy info", async () => {
  const api = scanner({
    "content://Pictures": { children: ["content://Pictures/Sub", "content://Pictures/a.jpg"] },
    "content://Pictures/Sub": { children: ["content://Pictures/Sub/b.png"] },
    "content://Pictures/a.jpg": { size: 120 },
    "content://Pictures/Sub/b.png": { size: 300 },
  });
  const { result } = await api.scanWithSAF(null, () => {}, () => false);
  assert.equal(result.root.size, 420);
  assert.equal(result.root.fileCount, 2);
  assert.equal(result.root.children.find((n) => n.name === "Sub").isDirectory, true);
  assert.equal(result.root.fileTypes.png.size, 300);
  assert.equal(result.allFiles[0].modificationTime, 2);
  assert.equal(result.unreadableEntries, 0);
});

test("unreadable directories and unknown sizes are reported, not zero-byte files", async () => {
  const api = scanner({
    "content://Pictures": { children: ["content://bad", "content://unknown", "content://empty.txt"] },
    "content://bad": { children: [], error: true },
    "content://unknown": {},
    "content://empty.txt": { size: 0 },
  });
  const { result } = await api.scanWithSAF(null, () => {}, () => false);
  assert.equal(result.unreadableEntries, 2);
  assert.equal(result.root.fileCount, 1);
  assert.equal(result.allFiles[0].name, "empty.txt");
});

test("an unreadable root fails instead of returning a successful empty scan", async () => {
  const api = scanner({ "content://Pictures": { children: [], error: true } });
  await assert.rejects(api.scanWithSAF(null, () => {}, () => false), /Sin acceso/);
});

test("cancellation still stops a SAF scan", async () => {
  const api = scanner({ "content://Pictures": { children: [] } });
  await assert.rejects(api.scanWithSAF(null, () => {}, () => true), /cancelled/);
});
