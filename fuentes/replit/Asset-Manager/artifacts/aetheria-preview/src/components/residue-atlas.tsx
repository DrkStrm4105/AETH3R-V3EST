import { useEffect, useMemo, useRef, useState } from "react";
import { RotateCcw, ZoomIn, ZoomOut } from "lucide-react";
import { residueLift, type Vec3 } from "@/lib/spherical-geometry";
import { CubeCoordinateInput } from "@/components/cube-coordinate-input";

export interface AtlasBase {
  base: number;
  n_clases_total: number;
  esperado: number | null;
  delta?: number | null;
  H_a_confirmada: boolean;
  pares_antipodales?: number;
  n_estados?: number;
  n_clases_antipodales?: number;
  formula_aplicable?: boolean;
  estados?: number[][];
}

type Axis = "none" | "x" | "y" | "z";
const mod = (a: number, p: number) => ((a % p) + p) % p;

function classColor(id: number, alpha = 1) {
  const hue = (id * 137.508) % 360;
  return `hsla(${hue.toFixed(1)}, 52%, 46%, ${alpha})`;
}

export function ResidueAtlas({ bases }: { bases: AtlasBase[] }) {
  const sorted = useMemo(() => [...bases].sort((a, b) => a.base - b.base), [bases]);
  const [p, setP] = useState(sorted[0]?.base ?? 3);
  const base = sorted.find(b => b.base === p) ?? sorted[0];
  const [sel, setSel] = useState<[number, number, number]>([1, 0, 0]);
  const [signed, setSigned] = useState(true);
  const [orientation, setOrientation] = useState<Vec3>([1, 1, 1]);
  const [rot, setRot] = useState({ a: -0.6, b: 0.45 });
  const [zoom, setZoom] = useState(1);
  const [axis, setAxis] = useState<Axis>("none");
  const [slice, setSlice] = useState(0);
  const [surfaceRevision, setSurfaceRevision] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const projRef = useRef<{ x: number; y: number; s: number[] }[]>([]);
  const drag = useRef<{ x: number; y: number; distance: number } | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    if (window.location.hash === "#atlas-espacial") {
      document.getElementById("atlas-espacial")?.scrollIntoView();
    }
    const redraw = () => setSurfaceRevision(n => n + 1);
    const resize = new ResizeObserver(redraw);
    resize.observe(canvas);
    const theme = new MutationObserver(redraw);
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "style"] });
    return () => { resize.disconnect(); theme.disconnect(); };
  }, []);

  // Geometric states always generated; observed class only from real data.
  const states = useMemo(() => {
    const out: { c: [number, number, number]; cls: number | null }[] = [];
    const data = base?.estados;
    const lookup = new Map<string, number>();
    data?.forEach(e => { if (e.length >= 4) lookup.set(`${e[0]},${e[1]},${e[2]}`, e[3]); });
    for (let x = 0; x < p; x++) for (let y = 0; y < p; y++) for (let z = 0; z < p; z++) {
      const k = lookup.get(`${x},${y},${z}`);
      out.push({ c: [x, y, z], cls: k === undefined ? null : k });
    }
    return out;
  }, [base, p]);
  const hasObserved = states.some(s => s.cls !== null);

  const visualSel = signed ? residueLift(sel, p, orientation) : sel;

  const idx = (c: number[]) => c[0] * p * p + c[1] * p + c[2];
  const selState = states[idx(sel)];
  const anti: [number, number, number] = [mod(-sel[0], p), mod(-sel[1], p), mod(-sel[2], p)];
  const isSelfAnti = anti.every((v, i) => v === sel[i]);
  const members = useMemo(
    () => (selState?.cls == null ? [] : states.filter(s => s.cls === selState.cls).map(s => s.c)),
    [states, selState],
  );
  const memberSet = useMemo(() => new Set(members.map(m => m.join(","))), [members]);
  const antiInClass = memberSet.has(anti.join(","));

  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv) return;
    const dpr = window.devicePixelRatio || 1;
    const w = cv.clientWidth, h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr;
    const ctx = cv.getContext("2d")!;
    ctx.scale(dpr, dpr);
    const css = getComputedStyle(document.documentElement);
    const v = (n: string) => `hsl(${css.getPropertyValue(n).trim()})`;
    const fg = v("--foreground"), primary = v("--primary"), accent = v("--accent"), muted = v("--muted-foreground");
    ctx.clearRect(0, 0, w, h);
    const extent = signed ? Math.floor(p / 2) : p - 1;
    const scale = (Math.min(w, h) / ((2 * extent + 1) * 1.9)) * zoom;
    const ca = Math.cos(rot.a), sa = Math.sin(rot.a), cb = Math.cos(rot.b), sb = Math.sin(rot.b);
    const projectRaw = (c: number[]) => {
      const X = c[0], Y = c[2], Z = c[1];
      const x1 = X * ca - Z * sa, z1 = X * sa + Z * ca;
      const y2 = Y * cb - z1 * sb, z2 = Y * sb + z1 * cb;
      const persp = 1 / (1 + z2 / (p * 3.2));
      return { x: w / 2 + x1 * scale * persp, y: h / 2 - y2 * scale * persp, d: z2, k: persp };
    };
    const project = (c: number[]) => projectRaw(signed ? residueLift(c, p, orientation) : c);
    // bounding cube
    ctx.strokeStyle = muted; ctx.globalAlpha = 0.25; ctx.lineWidth = 1;
    const ends = [-extent, extent];
    const corners = ends.flatMap(a => ends.flatMap(b => ends.map(c => [a, b, c])));
    corners.forEach((c1, i) => corners.forEach((c2, j) => {
      if (j <= i) return;
      if (c1.filter((v2, k) => v2 !== c2[k]).length !== 1) return;
      const a = projectRaw(c1), b = projectRaw(c2);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }));
    ctx.globalAlpha = 1;
    if (signed) {
      ctx.strokeStyle = muted; ctx.globalAlpha = 0.4;
      for (let i = 0; i < 3; i++) {
        const from = [0, 0, 0], to = [0, 0, 0];
        from[i] = -extent; to[i] = extent;
        const a = projectRaw(from), b = projectRaw(to);
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      }
      ctx.globalAlpha = 1;
    }
    const pts = states.map(s => ({ s, pr: project(s.c) })).sort((a, b) => b.pr.d - a.pr.d);
    const ai = axis === "x" ? 0 : axis === "y" ? 1 : 2;
    const r0 = Math.max(1.6, Math.min(7, scale * 0.22));
    projRef.current = [];
    for (const { s, pr } of pts) {
      const inSlice = axis === "none" || s.c[ai] === slice;
      const key = s.c.join(",");
      const isSel = key === sel.join(","), isAnti = key === anti.join(","), isMem = memberSet.has(key);
      const isOrigin = s.c[0] === 0 && s.c[1] === 0 && s.c[2] === 0;
      if (inSlice) projRef.current.push({ x: pr.x, y: pr.y, s: s.c });
      const alpha = !inSlice ? 0.05 : selState?.cls != null && !isMem && !isSel && !isAnti ? 0.28 : 0.9;
      const r = r0 * pr.k * (isSel || isAnti || isOrigin ? 1.9 : isMem ? 1.35 : 1);
      ctx.beginPath(); ctx.arc(pr.x, pr.y, r, 0, Math.PI * 2);
      ctx.fillStyle = s.cls == null ? `hsla(0,0%,50%,${alpha * 0.5})` : classColor(s.cls, alpha);
      ctx.fill();
      if (isOrigin) { ctx.strokeStyle = fg; ctx.lineWidth = 1.5; ctx.stroke(); }
    }
    const sp = project(sel), ap = project(anti);
    if (!isSelfAnti) {
      ctx.setLineDash([4, 4]); ctx.strokeStyle = accent; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(sp.x, sp.y); ctx.lineTo(ap.x, ap.y); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = accent; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(ap.x, ap.y, r0 * 2.6, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.strokeStyle = primary; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.arc(sp.x, sp.y, r0 * 3, 0, Math.PI * 2); ctx.stroke();
    ctx.font = "11px ui-monospace, monospace"; ctx.fillStyle = muted;
    const lbl = (c: number[], t: string) => { const q = project(c); ctx.fillText(t, q.x + 6, q.y - 6); };
    lbl([0, 0, 0], "0");
    if (signed) {
      for (let i = 0; i < 3; i++) for (const sign of [-1, 1]) {
        const c = [0, 0, 0]; c[i] = sign * extent;
        const q = projectRaw(c);
        ctx.fillText(`${"xyz"[i]}=${sign > 0 ? "+" : "−"}${extent}`, q.x + 6, q.y - 6);
      }
    } else {
      lbl([p - 1, 0, 0], `x=${p - 1}`); lbl([0, p - 1, 0], `y=${p - 1}`); lbl([0, 0, p - 1], `z=${p - 1}`);
    }
  }, [states, rot, zoom, axis, slice, sel, anti, memberSet, selState, isSelfAnti, p, surfaceRevision, signed, orientation]);

  const onDown = (e: React.PointerEvent) => { drag.current = { x: e.clientX, y: e.clientY, distance: 0 }; (e.target as Element).setPointerCapture(e.pointerId); };
  const onMove = (e: React.PointerEvent) => {
    if (!drag.current) return;
    const dx = e.clientX - drag.current.x, dy = e.clientY - drag.current.y;
    drag.current = { x: e.clientX, y: e.clientY, distance: drag.current.distance + Math.hypot(dx, dy) };
    setRot(r => ({ a: r.a + dx * 0.01, b: Math.max(-1.5, Math.min(1.5, r.b + dy * 0.01)) }));
  };
  const onUp = (e: React.PointerEvent) => {
    const start = drag.current; drag.current = null;
    if (!start || start.distance > 5) return;
    const rect = canvasRef.current!.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    let best: number[] | null = null, bd = 144;
    for (const q of projRef.current) { const d = (q.x - mx) ** 2 + (q.y - my) ** 2; if (d < bd) { bd = d; best = q.s; } }
    if (best) setSel([best[0], best[1], best[2]]);
  };

  const applicable = base?.formula_aplicable ?? base?.base !== 2;
  const nAnti = base?.n_clases_antipodales ?? (p === 2 ? 8 : (p ** 3 + 1) / 2);
  const btn = "inline-flex items-center gap-1 px-2 py-1 border border-border font-mono text-xs hover:bg-primary/10 hover:text-primary transition-colors rounded-sm";

  return (
    <div id="atlas-espacial" className="space-y-6 scroll-mt-8" data-testid="residue-atlas">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Seleccionar base">
        {sorted.map(b => (
          <button key={b.base} aria-pressed={b.base === p} onClick={() => {
            setP(b.base); setSel([1, 0, 0]); setSlice(0);
          }}
            data-testid={`button-base-${b.base}`}
            className={`${btn} ${b.base === p ? "border-primary bg-primary/10 text-primary" : ""}`}>
            B{b.base}
          </button>
        ))}
      </div>

      <div className="space-y-2">
        <label className="flex items-center gap-2 font-mono text-xs">
          <input type="checkbox" checked={signed} onChange={e => setSigned(e.target.checked)}
            data-testid="toggle-cube-signed" />
          Coordenadas con signo
        </label>
        <p className="text-xs text-muted-foreground">
          {signed
            ? p === 2
              ? "B2: escribe −1, 0 o +1. El signo de 1 orienta cada eje y permite recorrer los ocho octantes, uno por vez. ±1 son el mismo residuo; el cubo exterior es una referencia, no estados añadidos."
              : "Representantes centrados: admite valores negativos. Por ejemplo, −1 representa el residuo p−1. Las clases y el número de estados no cambian."
            : "Residuos no negativos: coordenadas entre 0 y p−1, dentro de un cubo de referencia centrado en 0. Los sectores vacíos no añaden estados."}
        </p>
        <p className="text-xs font-mono text-primary">Centro del cubo: (0,0,0) · fijo en ambas representaciones.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-[1fr_15rem] gap-6">
        <div className="space-y-3">
          <canvas ref={canvasRef} className="w-full aspect-square border border-border bg-background/60 cursor-grab active:cursor-grabbing touch-none rounded-sm"
            role="img" aria-label={`Retícula de residuos F_${p}^3 con ${p ** 3} estados. Arrastre para rotar; clic para seleccionar.`}
            onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp}
            onPointerCancel={() => { drag.current = null; }} data-testid="canvas-atlas" />
          <div className="flex flex-wrap items-center gap-2">
            <button className={btn} onClick={() => setRot(r => ({ ...r, a: r.a - 0.2 }))} aria-label="Girar a la izquierda">Giro −</button>
            <button className={btn} onClick={() => setRot(r => ({ ...r, a: r.a + 0.2 }))} aria-label="Girar a la derecha">Giro +</button>
            <button className={btn} onClick={() => setZoom(z => Math.min(4, z * 1.25))} aria-label="Acercar" data-testid="button-zoom-in"><ZoomIn className="h-3 w-3" /></button>
            <button className={btn} onClick={() => setZoom(z => Math.max(0.4, z / 1.25))} aria-label="Alejar" data-testid="button-zoom-out"><ZoomOut className="h-3 w-3" /></button>
            <button className={btn} onClick={() => { setZoom(1); setRot({ a: -0.6, b: 0.45 }); }} aria-label="Restablecer vista" data-testid="button-reset"><RotateCcw className="h-3 w-3" /> vista</button>
            <label className="font-mono text-xs text-muted-foreground flex items-center gap-1">corte (residuo)
              <select value={axis} onChange={e => setAxis(e.target.value as Axis)} className="bg-background border border-border px-1 py-0.5" data-testid="select-slice-axis">
                <option value="none">ninguno</option><option value="x">x =</option><option value="y">y =</option><option value="z">z =</option>
              </select>
            </label>
            {axis !== "none" && (
              <label className="font-mono text-xs text-muted-foreground flex items-center gap-1">
                <input type="range" min={0} max={p - 1} value={slice} onChange={e => setSlice(Number(e.target.value))} aria-label="Valor del corte" data-testid="input-slice" />
                {slice}
              </label>
            )}
          </div>
          <fieldset className="flex flex-wrap gap-2 font-mono text-xs text-muted-foreground">
            <legend className="sr-only">Estado seleccionado</legend>
            {(["x", "y", "z"] as const).map((n, i) => (
              <label key={n} className="flex items-center gap-1">{n}
                {signed ? <CubeCoordinateInput key={`${p}-${n}`} value={visualSel[i]}
                  min={-Math.floor(p / 2)} max={Math.floor(p / 2)} name={n}
                  onValue={value => {
                    if (p === 2 && value !== 0) setOrientation(previous => {
                      const next = [...previous] as Vec3;
                      next[i] = value < 0 ? -1 : 1;
                      return next;
                    });
                    const next = [...sel] as Vec3;
                    next[i] = mod(value, p);
                    setSel(next);
                  }} /> : <input type="number" min={0} max={p - 1} value={sel[i]} data-testid={`input-sel-${n}`}
                  onChange={e => {
                    const value = Number(e.target.value);
                    if (!Number.isFinite(value)) return;
                    const c = [...sel] as [number, number, number];
                    c[i] = mod(Math.trunc(value), p);
                    setSel(c);
                  }}
                  className="w-14 bg-background border border-border px-1 py-0.5" />}
              </label>
            ))}
          </fieldset>
        </div>

        <aside className="space-y-4 font-mono text-xs" aria-live="polite">
          <div className="space-y-1 border border-border p-3 bg-card/40">
            <p className="uppercase tracking-widest text-muted-foreground">Base {p}</p>
            <p>Estados geométricos: <span className="text-foreground">{base?.n_estados ?? p ** 3}</span></p>
            <p>Clases observadas: <span className="text-foreground">{base?.n_clases_total}</span></p>
            <p>Clases antipodales (mat.): <span className="text-foreground">{nAnti}</span></p>
            <p className={applicable ? (base?.H_a_confirmada ? "text-green-700" : "text-destructive") : "text-muted-foreground italic"} data-testid="status-formula">
              {!applicable ? (p === 2 ? `Fórmula de primo impar no aplicable: ${p ** 3} autoantípodas (−s = s) frente a ${base?.n_clases_total} clase observada` : "Fórmula de primo impar no aplicable") : base?.H_a_confirmada ? "Coincide con (p³+1)/2" : `Falla medida (Δ ${base?.delta ?? "—"})`}
            </p>
          </div>
          <div className="space-y-1 border border-primary/40 p-3" data-testid="text-selected">
            <p className="uppercase tracking-widest text-primary">Seleccionado</p>
            <p>s = ({sel.join(", ")})</p>
            {signed && <p data-testid="text-cube-visual">Coordenada visual: ({visualSel.join(", ")})</p>}
            <p className="text-accent">−s mod {p} = ({anti.join(", ")}){isSelfAnti && " (auto-antípoda)"}</p>
            <p>Clase observada: {selState?.cls ?? "sin datos"}</p>
            {selState?.cls != null && <>
              <p>Miembros: {members.length}</p>
              <p className="text-muted-foreground">−s en la misma clase observada: {antiInClass ? "sí" : "no"}</p>
              <p className="max-h-24 overflow-auto text-muted-foreground break-words">{members.slice(0, 40).map(m => `(${m.join(",")})`).join(" ")}{members.length > 40 && " …"}</p>
            </>}
          </div>
          <ul className="space-y-1 text-muted-foreground">
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full border-2 border-primary" /> estado seleccionado</li>
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full border-2 border-accent" /> antípoda −s (equivalencia matemática)</li>
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full bg-foreground/40 ring-1 ring-foreground" /> origen (0,0,0)</li>
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full" style={{ background: classColor(3) }} /> color = clase de firma observada</li>
            {!hasObserved && <li className="italic">Sin estados observados aún: puntos grises.</li>}
          </ul>
        </aside>
      </div>
      <p className="text-xs text-muted-foreground leading-relaxed border-l-2 border-accent/30 pl-3">
        Representación discreta de la retícula de residuos F_p³, no una topología continua demostrada. La posición en pantalla no es la identidad del estado; la vecindad elegida es modular (p−1 y 0 son contiguos) y la distancia dibujada no expresa una métrica validada del laboratorio. Los colores codifican clases observadas; pueden ser parecidos, por lo que el identificador y los miembros determinan la clase. La antípoda se muestra aparte y nunca se usa para inferir clases.
      </p>
    </div>
  );
}
