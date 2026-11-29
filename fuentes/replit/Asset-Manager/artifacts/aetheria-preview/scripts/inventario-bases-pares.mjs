/**
 * Contraste local previamente especificado, no evaluación independiente.
 * Usa cubeToBall real de la vista, pero amplía SOLO en este experimento
 * la elección de representantes a Z/nZ para bases compuestas.
 * Ejecutar desde cualquier directorio con Node. --check verifica el inventario.
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import ts from "typescript";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../../", import.meta.url));
const helperPath = path.join(root, "artifacts/aetheria-preview/src/lib/spherical-geometry.ts");
const source = fs.readFileSync(helperPath, "utf8");
const hash = value => crypto.createHash("sha256").update(value).digest("hex");
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
});
const { cubeToBall } = await import(`data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`);

// Fijado antes de la primera ejecución; no sello temporal externo.
const protocol = {
  hipotesis: "Las bases pares permanecen en un único octante esférico.",
  lectura: "Se interpreta «pares» como bases pares, no como pares de estados.",
  falsador: "Una base par ocupa más de un octante abierto bajo representantes centrados.",
  alternativas: [
    "La restricción depende de la paridad de la base.",
    "La restricción depende de la elección de representantes.",
  ],
  pares: [2, 4, 6, 8, 10, 12, 14],
  controles_primos_impares: [3, 5, 7, 11, 13, 17],
  modelos: ["no_negativo", "centrado_empate_positivo", "centrado_empate_negativo"],
  octante: "Signos estrictos x,y,z; los puntos sobre planos coordenados se cuentan aparte.",
  sistema: "(Z/nZ)^3; las bases compuestas NO se tratan como campos.",
  proyeccion: "f(u)=u*norma_infinito(u)/norma_2(u), f(0)=0.",
  normalizacion: "No negativo: dividir por n-1. Centrado: dividir por floor(n/2).",
  empate: "Para n par, n/2 equivale a -n/2. Se ensayan ambas elecciones, sin duplicar estados.",
  criterio: "Conteo exhaustivo finito; sin estimación estadística ni aleatoriedad.",
  autor: "Replit Agent; expuesto al corpus; independencia no acreditada.",
  limites: "No se ejecutan M_off ni firmas de cámaras. No se evalúa el «género» sin definición operacional.",
};

function lift(a, n, model) {
  if (model === "no_negativo") return a;
  const half = Math.floor(n / 2);
  const cutNegative = model === "centrado_empate_negativo" && n % 2 === 0;
  return (cutNegative ? a >= half : a > half) ? a - n : a;
}

const rows = [];
for (const n of [...protocol.pares, ...protocol.controles_primos_impares]) {
  const models = [];
  for (const model of protocol.modelos) {
    const octants = {}, positions = new Set();
    let planes = 0, fixed = 0, boundary = 0;
    for (let x = 0; x < n; x++) for (let y = 0; y < n; y++) for (let z = 0; z < n; z++) {
      const state = [x, y, z];
      const lifted = state.map(a => lift(a, n, model));
      const divisor = model === "no_negativo" ? n - 1 : Math.floor(n / 2);
      const u = lifted.map(a => a / divisor);
      const sphere = cubeToBall(u); // El mismo mapeo que usa la vista.
      const radius = Math.hypot(...sphere);
      assert.ok(radius <= 1 + 1e-12);
      assert.ok(Math.abs(radius - Math.max(...u.map(Math.abs))) < 1e-12);
      assert.ok(lifted.every((a, i) => ((a % n) + n) % n === state[i]));
      assert.ok(sphere.every((a, i) => Math.sign(a) === Math.sign(lifted[i])));
      const key = sphere.map(a => a.toFixed(10)).join(",");
      assert.ok(!positions.has(key), `Colisión B${n}, ${model}`);
      positions.add(key);
      if (sphere.some(a => a === 0)) planes++;
      else {
        const octant = sphere.map(a => a > 0 ? "+" : "-").join("");
        octants[octant] = (octants[octant] ?? 0) + 1;
      }
      if (state.every(a => (n - a) % n === a)) fixed++;
      if (Math.abs(radius - 1) < 1e-12) boundary++;
    }
    assert.equal(positions.size, n ** 3);
    assert.equal(planes + Object.values(octants).reduce((a, b) => a + b, 0), n ** 3);
    assert.equal(fixed, n % 2 === 0 ? 8 : 1);
    const occupied = Object.keys(octants).length;
    assert.equal(occupied, model === "no_negativo" || n === 2 ? 1 : 8);
    models.push({
      modelo: model, octantes_abiertos: occupied, conteos_por_octante: octants,
      en_planos_coordenados: planes, puntos_fijos_negacion: fixed,
      orbitas_negacion: (n ** 3 + fixed) / 2, puntos_frontera: boundary,
      estados_distintos: positions.size,
    });
  }
  rows.push({ base: n, estados: n ** 3, grupo: n % 2 === 0 ? "par" : "control primo impar", modelos: models });
}

const counterexample = {
  base: 4, modelo: "centrado_empate_positivo",
  estados: [[1, 1, 1], [3, 3, 3]].map(state => {
    const centered = state.map(a => lift(a, 4, "centrado_empate_positivo"));
    return { estado: state, representante: centered, bola: cubeToBall(centered.map(a => a / 2)) };
  }),
};
const inventory = {
  protocolo: protocol,
  identificacion_sha256: { helper: hash(source), experimento: hash(fs.readFileSync(fileURLToPath(import.meta.url))) },
  resultados: rows, contraejemplo: counterexample,
  conclusion: "La hipótesis no se sostiene en el régimen centrado ensayado: B4..B14 pares ocupan 8 octantes. Con representantes no negativos todas las bases quedan en +++.",
};
const out = path.join(root, "lab_aetheria/archivos_lab");
const jsonPath = path.join(out, "INVENTARIO_BASES_PARES_ESFERICAS.json");
const mdPath = path.join(out, "ANEXO_BASES_PARES_ESFERICAS.md");
const md = `# Anexo local — bases pares en la bola unitaria

## Estado y alcance

Anexo experimental solicitado por el usuario. Corrida local determinista y finita; sin sello nuevo ni promoción.
No acredita sincronización con el corpus canónico de Windows. El reloj del sistema no fija vencimientos del Lab.
Evaluador: Replit Agent, expuesto a la conversación; independencia no acreditada.

Se interpreta «los demás pares» como bases pares. Hipótesis operacional: «las bases pares permanecen en un único octante».
Falsador fijado en el script antes de ejecutar: una base par ocupa más de un octante abierto con representantes centrados.
No es un preregistro externo. No se altera retrospectivamente la hipótesis después de ver los resultados.

## Contrato de representación

- X: todos los triples de (Z/nZ)³ en las trece bases enumeradas.
- Π: signos y conteos de las posiciones obtenidas con la transformación radial real de la vista.
- F: tres convenciones de representantes, normalizadas a [-1,1]³.
- G: no se afirma invariancia de octante. Se comprueba la negación modular como involución por conteo de puntos fijos.
- 𝒯: enumeración exhaustiva de cada conjunto finito; semilla no aplicable, sin aleatoriedad.
- d, ε: norma euclídea para radio; tolerancia 10⁻¹². Detección de colisiones a diez decimales.
- A: signos estrictos para octantes abiertos; puntos con coordenada cero separados, sin asignación arbitraria.
- κ: no aplicable; closure_status: none.

No negativo: a ∈ {0,…,n−1}, u=a/(n−1).
Centrado positivo: c=a si a≤⌊n/2⌋; en otro caso c=a−n, u=c/⌊n/2⌋.
Centrado negativo: para n par se elige −n/2 en vez de +n/2; los demás residuos no cambian.
En todos los casos f(u)=u·‖u‖∞/‖u‖₂ y f(0)=0.

El mapeo no cambia los signos ni preserva volumen. Los estados no se duplican.
Las bases compuestas se calculan como anillos modulares, no como campos primos.
La ampliación a bases pares es de este experimento: no se han añadido al selector del atlas.

## Inventario de resultados

Los octantes contados aquí son abiertos; el JSON conserva sus poblaciones y los puntos sobre planos.

| Base | Estados | No negativo | Centrado, empate + | Centrado, empate − | Fijos de −s |
|---|---:|---:|---:|---:|---:|
${rows.map(r => `| B${r.base} | ${r.estados} | ${r.modelos[0].octantes_abiertos} | ${r.modelos[1].octantes_abiertos} | ${r.modelos[2].octantes_abiertos} | ${r.modelos[0].puntos_fijos_negacion} |`).join("\n")}

## Resultado e interpretación

**La hipótesis no se sostiene con representantes centrados:** las seis bases pares B4, B6, B8, B10, B12 y B14 ocupan los ocho octantes.
Con representantes no negativos, todas las bases —incluidos los seis primos impares de control— quedan en el sector no negativo.
Por tanto, esa restricción es de la representación en este ensayo, no una propiedad exclusiva de paridad o primalidad.

**Contraejemplo explícito en B4:** (1,1,1) se levanta a (1,1,1), y (3,3,3) a (−1,−1,−1).
Tras normalizar y esferificar dan aproximadamente (0.288675,0.288675,0.288675) y su opuesto.
Ambos tienen radio 0.5: están en octantes opuestos, dentro de la bola.

**Lo que sí distingue las bases pares:** contienen el residuo no nulo n/2 fijo bajo negación.
En dimensión tres existen ocho puntos fijos, pues cada coordenada puede ser 0 o n/2.
En bases impares solo el origen es fijo. El cociente por negación tiene (n³+8)/2 órbitas para las pares,
y (n³+1)/2 para las impares. Estas son órbitas algebraicas, NO clases medidas por las cámaras.

B2 es el extremo: sus ocho estados son fijos. Cada elección uniforme de representantes por eje muestra un octante;
las orientaciones con signo permiten recorrer los ocho sin añadir estados algebraicos.

## Límites

- No se ejecutaron M_off ni las firmas de cámaras para las bases compuestas.
- No se midió ni definió el «género» de la teoría del usuario.
- No se deduce primalidad a partir de esta geometría: los controles impares aquí son primos, no todos los impares posibles.
- Los conteos son comprobaciones de la representación; no son evidencia física ni calibración A/B/C/D.
- No se modifica el atlas, el snapshot, la vista cúbica, B0/B1 ni los sellos.
- SHA-256 identifica los archivos de la corrida; no acredita autoría independiente ni cadena de custodia.

## Reproducción e inventario de evidencias

- Script: artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs
- Geometría compartida: artifacts/aetheria-preview/src/lib/spherical-geometry.ts
- Datos completos: INVENTARIO_BASES_PARES_ESFERICAS.json, junto a este anexo.
- Ejecutar: node artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs
- Verificar sin sobrescribir: node artifacts/aetheria-preview/scripts/inventario-bases-pares.mjs --check
- SHA-256 geometría: ${inventory.identificacion_sha256.helper}
- SHA-256 experimento: ${inventory.identificacion_sha256.experimento}
`;
if (process.argv.includes("--check")) {
  assert.deepEqual(JSON.parse(fs.readFileSync(jsonPath, "utf8")), inventory);
  assert.equal(fs.readFileSync(mdPath, "utf8"), md);
  console.log("Inventario y anexo reproducidos exactamente; no se escribió ningún archivo.");
} else {
  fs.writeFileSync(jsonPath, JSON.stringify(inventory, null, 2) + "\n");
  fs.writeFileSync(mdPath, md);
  console.log(mdPath);
}
console.table(rows.map(r => ({
  base: r.base, estados: r.estados,
  no_negativo: r.modelos[0].octantes_abiertos,
  centrado: r.modelos[1].octantes_abiertos,
  centrado_alternativo: r.modelos[2].octantes_abiertos,
  fijos_negacion: r.modelos[0].puntos_fijos_negacion,
})));
