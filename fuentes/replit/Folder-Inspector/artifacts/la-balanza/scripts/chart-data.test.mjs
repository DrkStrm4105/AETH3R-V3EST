import test from "node:test";
import assert from "node:assert/strict";
import { typeComposition, childRanking } from "../lib/chartData.ts";

const node = (overrides = {}) => ({
  name: "Prueba", uri: "file:///test", isDirectory: true,
  size: 0, fileCount: 0, fileTypes: {}, children: [], ...overrides,
});

test("empty folders do not invent chart data", () => {
  assert.deepEqual(typeComposition(node(), "size"), []);
  assert.deepEqual(childRanking(node(), "count"), []);
});

test("composition includes nested aggregated types and preserves totals when grouping", () => {
  const fileTypes = Object.fromEntries(Array.from({ length: 9 }, (_, i) => [
    `e${i}`, { ext: `e${i}`, size: (i + 1) * 10, count: i + 1 },
  ]));
  const parts = typeComposition(node({ fileTypes }), "size");
  assert.equal(parts.length, 5);
  assert.equal(parts[0].label, ".e8");
  assert.equal(parts.at(-1).label, "Otros tipos");
  assert.equal(parts.reduce((sum, part) => sum + part.value, 0), 450);
  assert.equal(typeComposition(node({ fileTypes }), "count").reduce((sum, part) => sum + part.value, 0), 45);
});

test("zero-byte files appear in count mode but not as empty pie slices", () => {
  const sample = node({ fileTypes: { txt: { ext: "txt", size: 0, count: 3 } } });
  assert.deepEqual(typeComposition(sample, "size"), []);
  assert.deepEqual(typeComposition(sample, "count"), [{ label: ".txt", value: 3 }]);
});

test("rankings show largest eight without mutating original child order", () => {
  const children = Array.from({ length: 12 }, (_, i) => node({ name: `${i}`, uri: `file:///${i}`, size: i, fileCount: 12 - i }));
  const sample = node({ children });
  assert.equal(childRanking(sample, "size").length, 8);
  assert.equal(childRanking(sample, "size")[0].value, 11);
  assert.equal(childRanking(sample, "count")[0].value, 12);
  assert.equal(children[0].name, "0");
});

test("invalid values never produce negative slices or NaN geometry", () => {
  const sample = node({ fileTypes: {
    a: { ext: "a", size: -1, count: 0 }, b: { ext: "b", size: NaN, count: Infinity },
  } });
  assert.deepEqual(typeComposition(sample, "size"), []);
  assert.deepEqual(typeComposition(sample, "count"), []);
});
