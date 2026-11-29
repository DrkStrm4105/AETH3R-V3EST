// Executes the actual TypeScript geometry via TypeScript's transpiler.
// No browser, filesystem mutation, network, or extra test dependency.
import assert from "node:assert/strict";
import fs from "node:fs";
import ts from "typescript";

const source = fs.readFileSync(new URL("../src/lib/spherical-geometry.ts", import.meta.url), "utf8");
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
});
const { residueLift, residueToBall, cubeToBall, ballToCube, toSpherical } =
  await import(`data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`);
const snapshot = JSON.parse(fs.readFileSync(new URL("../src/data/snapshot.json", import.meta.url), "utf8"));
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-10, `${a} != ${b}`);
let total = 0;
for (const base of snapshot.teorema.bases) {
  const p = base.base, m = Math.floor(p / 2);
  const seen = new Set();
  let interior = 0, boundary = 0;
  for (const s of base.estados) {
    const state = s.slice(0, 3);
    const lift = residueLift(state, p);
    const u = lift.map(a => a / m);
    const y = residueToBall(state, p);
    const radius = Math.hypot(...y);
    assert.ok(radius <= 1 + 1e-12);
    near(radius, Math.max(...u.map(Math.abs)));
    ballToCube(y).forEach((a, i) => near(a, u[i]));
    const key = y.map(a => a.toFixed(10)).join(",");
    assert.ok(!seen.has(key), `Colisión B${p}: ${state}`);
    seen.add(key);
    if (radius < 1 - 1e-10) interior++; else boundary++;
    const anti = state.map(a => (p - a) % p);
    if (p !== 2) residueToBall(anti, p).forEach((a, i) => near(a, -y[i]));
    else assert.deepEqual(anti, state);
    const angles = toSpherical(y);
    if (radius === 0) {
      assert.deepEqual(state, [0, 0, 0]);
      assert.equal(angles.theta, null);
      assert.equal(angles.phi, null);
    } else {
      const theta = angles.theta, phi = angles.phi ?? 0;
      const rebuilt = [
        radius * Math.sin(theta) * Math.cos(phi),
        radius * Math.sin(theta) * Math.sin(phi),
        radius * Math.cos(theta),
      ];
      rebuilt.forEach((a, i) => near(a, y[i]));
    }
    total++;
  }
  assert.equal(seen.size, p ** 3);
  assert.equal(interior, p === 2 ? 1 : (p - 2) ** 3);
  assert.equal(boundary, p ** 3 - interior);
  console.log(`B${p}: ${seen.size} estados distintos; ${interior} interiores, ${boundary} frontera.`);
}
assert.deepEqual(cubeToBall([0, 0, 0]), [0, 0, 0]);
assert.deepEqual(toSpherical([0, 0, 1]), { radius: 1, theta: 0, phi: null });
for (const bad of [[NaN, 0, 0], [Infinity, 0, 0], [2, 0, 0], [0, 0]]) {
  assert.throws(() => cubeToBall(bad), RangeError);
}
assert.throws(() => residueToBall([0.5, 0, 0], 3), RangeError);
assert.throws(() => residueToBall([3, 0, 0], 3), RangeError);
assert.throws(() => residueToBall([0, 0, 0], 1), RangeError);
const positionsAcrossOctants = new Set();
for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) {
  const orientation = [x, y, z];
  const positions = new Set();
  for (const a of [0, 1]) for (const b of [0, 1]) for (const c of [0, 1]) {
    const state = [a, b, c];
    const lift = residueLift(state, 2, orientation);
    lift.forEach((v, i) => assert.equal(((v % 2) + 2) % 2, state[i]));
    const point = residueToBall(state, 2, orientation);
    const key = point.map(v => v.toFixed(10)).join(",");
    positions.add(key); positionsAcrossOctants.add(key);
    near(Math.hypot(...point), a + b + c === 0 ? 0 : 1);
    point.forEach((v, i) => assert.ok(v === 0 || Math.sign(v) === orientation[i]));
  }
  assert.equal(positions.size, 8);
}
assert.equal(positionsAcrossOctants.size, 27); // Representatives, NOT 27 algebraic states.
assert.throws(() => residueToBall([1, 0, 0], 2, [0, 1, 1]), RangeError);
console.log("B2: ocho octantes comprobados; ocho estados por orientación, clases residuales conservadas.");
console.log(`OK: ${total} estados; radio, inyectividad finita, inversa, antípodas y coordenadas polares.`);
