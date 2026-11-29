/**
 * Suplemento local; no modifica el atlas ni las evidencias anteriores.
 * Ejecutar con Node desde cualquier directorio; --check no escribe archivos.
 * El protocolo se fijó en PROTOCOLO_PRIMALIDAD_PARIDAD.md antes de ejecutar.
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import ts from "typescript";

const root = fileURLToPath(new URL("../../../", import.meta.url));
const lab = "lab_aetheria/archivos_lab/";
const helper = "artifacts/aetheria-preview/src/lib/spherical-geometry.ts";
const script = "artifacts/aetheria-preview/scripts/inventario-primalidad-paridad.mjs";
const protocol = `${lab}PROTOCOLO_PRIMALIDAD_PARIDAD.md`;
const priorScript = "artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs";
const priorJson = `${lab}INVENTARIO_BASES_PARES_ESFERICAS.json`;
const priorMd = `${lab}ANEXO_BASES_PARES_ESFERICAS.md`;
const read = p => fs.readFileSync(path.join(root, p), "utf8");
const sha = p => crypto.createHash("sha256").update(read(p)).digest("hex");
const source = read(helper);
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
});
const { cubeToBall, ballToCube, residueLift } = await import(
  `data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`
);
const bases = [
  { grupo: "par", valores: [2, 4, 6, 8, 10, 12, 14] },
  { grupo: "primo impar", valores: [3, 5, 7, 11, 13, 17] },
  { grupo: "compuesto impar", valores: [9, 15, 21, 25, 27, 33] },
];
const models = ["no_negativo", "centrado_empate_positivo", "centrado_empate_negativo"];
const signs = ["+++", "++-", "+-+", "+--", "-++", "-+-", "--+", "---"];
const close = (a, b) => Math.abs(a - b) < 1e-12;
const neg = (a, n) => (n - a) % n;
const id = (s, n) => (s[0] * n + s[1]) * n + s[2];
function lift(a, n, model) {
  if (model === "no_negativo") return a;
  const half = Math.floor(n / 2);
  const negativeTie = model === "centrado_empate_negativo" && n % 2 === 0;
  return (negativeTie ? a >= half : a > half) ? a - n : a;
}
function arithmetic(n) {
  const roots = [], units = [], zeroDivisors = [];
  for (let a = 0; a < n; a++) {
    if ((a * a) % n === 1) roots.push(a);
    const inverse = Array.from({ length: n - 1 }, (_, i) => i + 1)
      .find(b => (a * b) % n === 1);
    if (inverse !== undefined) units.push({ residuo: a, inverso: inverse });
    if (a !== 0) {
      const witness = Array.from({ length: n - 1 }, (_, i) => i + 1)
        .find(b => (a * b) % n === 0);
      if (witness !== undefined) zeroDivisors.push({ residuo: a, testigo: witness });
    }
  }
  assert.equal(units.length + zeroDivisors.length, n - 1);
  return { raices_de_uno: roots, unidades: units, divisores_cero_no_nulos: zeroDivisors };
}
function enumerate(n, model) {
  const octants = Object.fromEntries(signs.map(s => [s, 0]));
  const positions = new Set(), visited = new Set(), fixedStates = [];
  let planes = 0, boundary = 0, singles = 0, pairs = 0, antipodal = 0;
  for (let x = 0; x < n; x++) for (let y = 0; y < n; y++) for (let z = 0; z < n; z++) {
    const state = [x, y, z], negative = state.map(a => neg(a, n));
    assert.deepEqual(negative.map(a => neg(a, n)), state);
    const stateId = id(state, n), negativeId = id(negative, n);
    if (stateId === negativeId) fixedStates.push(state);
    if (!visited.has(stateId)) {
      assert.ok(!visited.has(negativeId));
      visited.add(stateId);
      visited.add(negativeId);
      if (stateId === negativeId) singles++;
      else pairs++;
    }
    const lifted = state.map(a => lift(a, n, model));
    const negLifted = negative.map(a => lift(a, n, model));
    if (n % 2 && model !== "no_negativo") {
      assert.deepEqual(lifted, residueLift(state, n));
    }
    assert.ok(lifted.every((a, i) => ((a % n) + n) % n === state[i]));
    const divisor = model === "no_negativo" ? n - 1 : Math.floor(n / 2);
    const u = lifted.map(a => a / divisor), sphere = cubeToBall(u);
    const other = cubeToBall(negLifted.map(a => a / divisor));
    const isAntipodal = sphere.every((a, i) => close(a, -other[i]));
    assert.equal(isAntipodal, lifted.every((a, i) => a + negLifted[i] === 0));
    if (isAntipodal) antipodal++;
    const radius = Math.hypot(...sphere);
    assert.ok(radius <= 1 + 1e-12);
    assert.ok(close(radius, Math.max(...u.map(Math.abs))));
    assert.ok(ballToCube(sphere).every((a, i) => close(a, u[i])));
    assert.ok(sphere.every((a, i) => Math.sign(a) === Math.sign(lifted[i])));
    const key = sphere.map(a => a.toFixed(10)).join(",");
    assert.ok(!positions.has(key), `Colisión en B${n}, ${model}`);
    positions.add(key);
    if (sphere.some(a => a === 0)) planes++;
    else octants[sphere.map(a => a > 0 ? "+" : "-").join("")]++;
    if (close(radius, 1)) boundary++;
  }
  assert.equal(visited.size, n ** 3);
  assert.equal(positions.size, n ** 3);
  assert.equal(singles + 2 * pairs, n ** 3);
  assert.equal(singles, fixedStates.length);
  assert.equal(singles + pairs, (n ** 3 + singles) / 2);
  assert.equal(planes + Object.values(octants).reduce((a, b) => a + b), n ** 3);
  // Fórmulas independientes para comprobar cada población, no solo ocupación.
  const reps = Array.from({ length: n }, (_, a) => lift(a, n, model));
  const positive = reps.filter(a => a > 0).length, negative = reps.filter(a => a < 0).length;
  for (const sign of signs) {
    assert.equal(octants[sign], [...sign].reduce((p, s) => p * (s === "+" ? positive : negative), 1));
  }
  assert.equal(planes, n ** 3 - (n - 1) ** 3);
  const interior = reps.filter(a => Math.abs(a) < (model === "no_negativo" ? n - 1 : Math.floor(n / 2))).length;
  assert.equal(boundary, n ** 3 - interior ** 3);
  return {
    modelo: model, octantes_abiertos: Object.values(octants).filter(v => v > 0).length,
    conteos_por_octante: octants, en_planos_coordenados: planes,
    puntos_fijos_negacion: singles, estados_fijos_negacion: fixedStates,
    orbitas_tamano_1: singles, orbitas_tamano_2: pairs, orbitas_negacion: singles + pairs,
    estados_con_negacion_antipodal: antipodal,
    puntos_frontera: boundary, estados_distintos: positions.size,
  };
}
const rows = bases.flatMap(({ grupo, valores }) => valores.map(n => ({
  base: n, grupo, estados: n ** 3,
  aritmetica: arithmetic(n), modelos: models.map(m => enumerate(n, m)),
})));
// Comparar las bases de referencia con los datos previos, sin reescribirlos.
const old = JSON.parse(read(priorJson));
for (const r of old.resultados) {
  const current = rows.find(row => row.base === r.base);
  assert.ok(current);
  for (const m of r.modelos) {
    const actual = current.modelos.find(row => row.modelo === m.modelo);
    for (const [key, value] of Object.entries(m)) {
      if (key === "conteos_por_octante") {
        assert.deepEqual(Object.fromEntries(Object.entries(actual[key]).filter(([, v]) => v > 0)), value);
      } else assert.deepEqual(actual[key], value);
    }
  }
}
const composites = rows.filter(r => r.grupo === "compuesto impar");
const exclusivityWitnesses = composites.filter(r => r.modelos.slice(1).every(m =>
  m.puntos_fijos_negacion === 1 && m.orbitas_tamano_2 === (r.estados - 1) / 2
  && m.octantes_abiertos === 8 && m.estados_con_negacion_antipodal === r.estados));
const parityFailures = rows.filter(r => r.modelos.some(m =>
  m.puntos_fijos_negacion !== (r.base % 2 ? 1 : 8)
  || m.octantes_abiertos !== (m.modelo === "no_negativo" || r.base === 2 ? 1 : 8)
  || (m.modelo === "no_negativo" && m.conteos_por_octante["+++"] !== (r.base - 1) ** 3)
  || (r.base % 2 && m.modelo !== "no_negativo" && m.estados_con_negacion_antipodal !== r.estados)
) || (r.base % 2 && JSON.stringify({ ...r.modelos[1], modelo: "" }) !== JSON.stringify({ ...r.modelos[2], modelo: "" })));
const rootsWitnesses = composites.filter(r =>
  JSON.stringify(r.aritmetica.raices_de_uno) === JSON.stringify([1, r.base - 1]));
const hypotheses = {
  H_exclusividad: { falsada: exclusivityWitnesses.length > 0, contraejemplos: exclusivityWitnesses.map(r => r.base) },
  H_paridad_representacion: { falsada: parityFailures.length > 0, discrepancias: parityFailures.map(r => r.base) },
  H_raices_exclusivas: { falsada: rootsWitnesses.length > 0, contraejemplos: rootsWitnesses.map(r => r.base) },
};
const example = [1, 8].map(a => {
  const state = [a, a, a], representative = residueLift(state, 9);
  return { estado: state, representante: representative, bola: cubeToBall(representative.map(v => v / 4)) };
});
const inventory = {
  protocolo: read(protocol), bases, modelos: models,
  identificacion_sha256: Object.fromEntries([protocol, script, helper, priorScript, priorJson, priorMd].map(p => [p, sha(p)])),
  resultados: rows, contraste: hypotheses, contraejemplo_B9: example,
};
const table = rows.map(r => {
  const [a, b, c] = r.modelos;
  return `| B${r.base} | ${r.grupo} | ${r.estados} | ${a.octantes_abiertos}/${b.octantes_abiertos}/${c.octantes_abiertos} | ${b.en_planos_coordenados} | ${b.puntos_fijos_negacion} | ${b.orbitas_tamano_2} | ${b.orbitas_negacion} |`;
}).join("\n");
const md = `# Suplemento — distinguir primalidad de paridad

## Protocolo y alcance

Ensayo local exhaustivo, determinista y reproducible. El protocolo
[PROTOCOLO_PRIMALIDAD_PARIDAD.md](PROTOCOLO_PRIMALIDAD_PARIDAD.md) se fijó antes
de ejecutar; no es un prerregistro externo ni una evaluación independiente.
Replit Agent conoce el corpus. No hay sello nuevo ni promoción.
El [anexo anterior](ANEXO_BASES_PARES_ESFERICAS.md) y su inventario se conservan
sin cambios como traza; sus trece bases se recalculan y comparan campo a campo.

Se usa (Z/nZ)³ y la geometría real compartida del atlas, sin modificarlo.
No negativo: a/(n−1). Centrado: a si a≤⌊n/2⌋, a−n en caso contrario,
dividido por ⌊n/2⌋; en pares se prueba también −n/2 en vez de +n/2.
Ambas convenciones centradas coinciden para los impares.
La transformación f(u)=u‖u‖∞/‖u‖₂, f(0)=0, preserva signos, no volumen.
Se trata de una bola con interior, no solo de su superficie.
Octantes abiertos: signos estrictos; planos separados. Tolerancia geométrica
10⁻¹²; posiciones identificadas a diez decimales; inversa, radios y signos comprobados.

## Inventario geométrico y algebraico

Octantes en orden: no negativo / centrado empate + / centrado empate −.
Los conteos de planos, fijos y órbitas son iguales en las tres convenciones.
El JSON contiene poblaciones por octante (incluidos ceros), estados fijos,
frontera y número de estados cuya negación es el opuesto geométrico.
Las órbitas se enumeran por visita de s y −s, y luego se comprueba la fórmula.

| Base | Grupo | Estados | Octantes NN/C+/C− | En planos | Fijos / órbitas de 1 | Órbitas de 2 | Órbitas totales |
|---|---|---:|---:|---:|---:|---:|---:|
${table}

### Poblaciones de los controles compuestos

En no negativo hay (n−1)³ puntos en +++ y ninguno en otros octantes abiertos.
En cada convención centrada impar, cada uno de los ocho octantes tiene
((n−1)/2)³ puntos. En planos hay n³−(n−1)³ puntos, contados una sola vez.

| Base | +++ no negativo | Cada octante centrado | En planos | Estados antipodales NN/C+/C− |
|---|---:|---:|---:|---:|
${composites.map(r => `| B${r.base} | ${r.modelos[0].conteos_por_octante["+++"]} | ${r.modelos[1].conteos_por_octante["+++"]} | ${r.modelos[1].en_planos_coordenados} | ${r.modelos.map(m => m.estados_con_negacion_antipodal).join("/")} |`).join("\n")}

«Antipodal» aquí significa f(lift(−s))=−f(lift(s)), no equivalencia por cámaras.
El origen satisface esa igualdad, pero es una órbita de uno, no una pareja.
Con no negativos solo el origen cumple la igualdad. En pares centrados la
cumplen (n−1)³ estados: los que no tienen ninguna coordenada n/2.
Los dos representantes de ese residuo son el mismo estado modular; no se duplican.

## Contraste de las hipótesis fijadas

- **H_exclusividad: ${hypotheses.H_exclusividad.falsada ? "falsada" : "no falsada"}.**
  Contraejemplos compuestos: ${exclusivityWitnesses.map(r => `B${r.base}`).join(", ")}.
  Todos tienen ocho octantes centrados, un solo fijo, parejas para todos los
  estados restantes y negación geométricamente antipodal bajo ambas convenciones
  centradas. Esas observaciones no separan primalidad de imparidad.
- **H_paridad_representación: ${hypotheses.H_paridad_representacion.falsada ? "falsada" : "no falsada en las 19 bases ejecutadas"}.**
  Discrepancias: ${parityFailures.length}. No negativo restringe todas las bases
  a +++ más planos. Centrado ocupa ocho octantes salvo B2. Un fijo frente a
  ocho distingue impar/par, no primo/compuesto: B2 es primo y tiene ocho fijos.
- **H_raices_exclusivas: ${hypotheses.H_raices_exclusivas.falsada ? "falsada" : "no falsada"}.**
  ${rootsWitnesses.map(r => `B${r.base}`).join(", ")} también tienen exactamente
  las raíces ±1 de x²=1. Esta lectura multiplicativa no es la negación aditiva.

**Contraejemplo explícito B9:** los estados (1,1,1) y (8,8,8) tienen
representantes centrados (1,1,1) y (−1,−1,−1); al dividir por 4 y esferificar
dan ±(${example[0].bola.map(v => v.toFixed(9)).join(", ")}), radio 1/4.
B9 es compuesto y presenta esa pareja de signos opuestos.

## Qué sí distingue la aritmética multiplicativa

Se buscan inversos y testigos de producto cero directamente entre los residuos.
El JSON conserva todos los inversos y un testigo no nulo por divisor de cero.

| Base | Raíces de x²=1 | Unidades | Divisores de cero no nulos | Ejemplo de producto cero |
|---|---|---:|---:|---|
${rows.map(r => {
  const a = r.aritmetica, w = a.divisores_cero_no_nulos[0];
  return `| B${r.base} | ${a.raices_de_uno.join(", ")} | ${a.unidades.length} | ${a.divisores_cero_no_nulos.length} | ${w ? `${w.residuo}·${w.testigo} ≡ 0 (mod ${r.base})` : "ninguno"} |`;
}).join("\n")}

Los primos tienen todos sus residuos no nulos invertibles y ningún divisor de
cero no nulo. Cada compuesto ensayado tiene divisores de cero y no todos sus
residuos no nulos son invertibles. Esto sí separa primalidad de composición
en Z/nZ, no los octantes ni los pares aditivos. Las raíces adicionales de 1
en B15, B21 y B33 distinguen esos casos, pero su ausencia no certifica primalidad.
En B2, +1 y −1 son el mismo residuo.

### Justificación algebraica, distinta del alcance de la corrida

La negación es una involución para todo módulo n: −(−s)=s.
Sus fijos resuelven 2s=0; hay gcd(2,n) soluciones por coordenada y
gcd(2,n)³ en dimensión tres. Todo lo demás se agrupa en órbitas de dos, dando
(n³+gcd(2,n)³)/2 órbitas. Ningún paso requiere que n sea primo.
En impares, el levantamiento centrado cumple c(−a)=−c(a) y f es impar,
lo que explica la simetría observada.

Para un primo p, todo residuo no nulo tiene inverso por Bézout. Si n=ab
con 1<a,b<n, a y b son divisores de cero: ab≡0. Es la distinción campo/anillo.
Para p primo impar, (x−1)(x+1)=0 en el campo implica x=±1.
Para p^k impar, gcd(x−1,x+1) divide 2, de modo que p^k debe dividir
completamente uno de los factores: también hay solo dos raíces.
Para el producto de dos primos impares distintos, el teorema chino del resto
permite dos signos independientes y da cuatro raíces.
Esto explica, sin generalizar por mera muestra, por qué B9/B25/B27 y
B15/B21/B33 difieren multiplicativamente pero no en la negación aditiva.

## Límites

- «±1» se ha operacionalizado en las lecturas anteriores; no se pretende
  refutar toda posible interpretación de la idea del usuario.
- Las bases compuestas son anillos Z/nZ; no se usan campos F9, F25 o F27,
  cuyas operaciones son diferentes pese a compartir cardinalidad.
- No se ejecutaron M_off ni firmas de cámaras; estas órbitas NO son clases
  medidas por cámaras. La coincidencia de una fórmula no establece equivalencia.
- No se interpreta «género» sin definición operacional. No hay inferencia
  física, calibración A/B/C/D, independencia acreditada ni sincronización
  acreditada con un corpus externo.
- Atlas visible, snapshot, sellos, umbrales, B0 y B1 permanecen intactos.
- Los hashes identifican contenidos, no certifican autoría ni fecha de prerregistro.

## Reproducción

Requiere Node y TypeScript ya disponibles en el workspace.
Desde la raíz:

\`\`\`sh
node ${script}
node ${script} --check
node ${priorScript} --check
\`\`\`

El primer comando genera solo este suplemento y su JSON. --check recalcula y
compara ambos exactamente sin escribir; se puede invocar también mediante ruta
absoluta desde otro directorio. Una discrepancia termina con error explícito.
Datos: [INVENTARIO_PRIMALIDAD_PARIDAD.json](INVENTARIO_PRIMALIDAD_PARIDAD.json).

### SHA-256 de las entradas

${Object.entries(inventory.identificacion_sha256).map(([p, h]) => `- ${p}: \`${h}\``).join("\n")}
`;
const outputs = [
  [`${lab}INVENTARIO_PRIMALIDAD_PARIDAD.json`, JSON.stringify(inventory, null, 2) + "\n"],
  [`${lab}SUPLEMENTO_PRIMALIDAD_PARIDAD.md`, md],
];
assert.ok(process.argv.slice(2).every(arg => arg === "--check"), "Solo se admite --check.");
for (const [p, text] of outputs) {
  if (process.argv.includes("--check")) assert.equal(read(p), text, `Evidencia distinta: ${p}`);
  else fs.writeFileSync(path.join(root, p), text);
}
console.log(process.argv.includes("--check") ? "Suplemento y JSON reproducidos exactamente; sin escritura." : "Suplemento y JSON generados.");
console.log(JSON.stringify(hypotheses, null, 2));
