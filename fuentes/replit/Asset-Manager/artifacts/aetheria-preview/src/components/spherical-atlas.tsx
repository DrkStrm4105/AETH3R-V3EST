import { useEffect, useMemo, useRef, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp, ChevronDown, RotateCcw, ZoomIn, ZoomOut } from "lucide-react";
import { residueLift, residueToBall, toSpherical, type Vec3 } from "@/lib/spherical-geometry";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import type { AtlasBase } from "@/components/residue-atlas";

type Axis = "none" | "x" | "y" | "z";
const mod = (a: number, p: number) => ((a % p) + p) % p;
// Same hue rule as the cubic atlas so class colours match.
const classColor = (id: number, alpha = 1) => `hsla(${((id * 137.508) % 360).toFixed(1)}, 52%, 46%, ${alpha})`;
const fmt = (n: number) => (Math.abs(n) < 5e-13 ? "0" : n.toFixed(4));
const keyOf = (v: readonly number[]) => v.map(n => n.toFixed(9)).join(",");
const DEFAULT_ROT = { a: -0.6, b: 0.45 };

interface Pt { c: Vec3; cls: number | null; ball: Vec3 }

function CoordinateInput({ value, min, max, name, onCommit }: {
  value: number; min: number; max: number; name: string; onCommit: (value: number) => void;
}) {
  const [draft, setDraft] = useState(String(value));
  useEffect(() => { setDraft(String(value)); }, [value]);
  return <input type="number" step={1} min={min} max={max} value={draft}
    data-testid={`input-sphere-sel-${name}`} aria-label={`Coordenada ${name}`}
    onChange={e => {
      const raw = e.target.value;
      setDraft(raw);
      if (raw === "") return;
      const n = Number(raw);
      if (Number.isFinite(n)) onCommit(Math.max(min, Math.min(max, Math.trunc(n))));
    }}
    onBlur={() => setDraft(String(value))}
    className="w-14 bg-background border border-border px-1 py-0.5" />;
}

export function SphericalAtlas({ bases }: { bases: AtlasBase[] }) {
  const sorted = useMemo(() => [...bases].sort((a, b) => a.base - b.base), [bases]);
  const [p, setP] = useState(sorted[0]?.base ?? 3);
  const base = sorted.find(b => b.base === p) ?? sorted[0];
  const [sel, setSel] = useState<Vec3>([1, 0, 0]);
  const [b2Orientation, setB2Orientation] = useState<Vec3>([1, 1, 1]);
  const [rot, setRot] = useState(DEFAULT_ROT);
  const [zoom, setZoom] = useState(1);
  const [axis, setAxis] = useState<Axis>("none");
  const [slice, setSlice] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const projRef = useRef<{ x: number; y: number; c: Vec3 }[]>([]);
  const drag = useRef<{ x: number; y: number; moved: number } | null>(null);
  const [overlap2D, setOverlap2D] = useState(0);
  const [cordsOn, setCordsOn] = useState(true);
  const [surfaceRevision, setSurfaceRevision] = useState(0);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    if (window.location.hash === "#atlas-esferico") {
      document.getElementById("atlas-esferico")?.scrollIntoView();
    }
    const redraw = () => setSurfaceRevision(n => n + 1);
    const resize = new ResizeObserver(redraw);
    resize.observe(canvas);
    const theme = new MutationObserver(redraw);
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "style"] });
    return () => { resize.disconnect(); theme.disconnect(); };
  }, []);

  const points = useMemo<Pt[]>(() => {
    const lookup = new Map<string, number>();
    base?.estados?.forEach(e => { if (e.length >= 4) lookup.set(`${e[0]},${e[1]},${e[2]}`, e[3]); });
    const out: Pt[] = [];
    for (let x = 0; x < p; x++) for (let y = 0; y < p; y++) for (let z = 0; z < p; z++) {
      const c: Vec3 = [x, y, z];
      const k = lookup.get(`${x},${y},${z}`);
      out.push({ c, cls: k === undefined ? null : k, ball: residueToBall(c, p, b2Orientation) });
    }
    return out;
  }, [base, p, b2Orientation]);

  // Real coincidences in 3D (independent of view).
  const coincident = useMemo(() => {
    const m = new Map<string, number>();
    points.forEach(pt => m.set(keyOf(pt.ball), (m.get(keyOf(pt.ball)) ?? 0) + 1));
    return m;
  }, [points]);
  const nCoincidentGroups = useMemo(() => [...coincident.values()].filter(v => v > 1).length, [coincident]);

  const selPt = points[sel[0] * p * p + sel[1] * p + sel[2]];
  const anti: Vec3 = [mod(-sel[0], p), mod(-sel[1], p), mod(-sel[2], p)];
  const antiPt = points[anti[0] * p * p + anti[1] * p + anti[2]];
  const isSelfAnti = anti.every((v, i) => v === sel[i]);
  const lift = residueLift(sel, p, b2Orientation);
  const sph = toSpherical(selPt?.ball ?? [0, 0, 0]);
  const members = useMemo(() => (selPt?.cls == null ? 0 : points.filter(q => q.cls === selPt.cls).length), [points, selPt]);
  const sameSpot = selPt ? (coincident.get(keyOf(selPt.ball)) ?? 1) : 1;

  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv || !selPt) return;
    const dpr = window.devicePixelRatio || 1;
    const w = cv.clientWidth, h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr;
    const ctx = cv.getContext("2d")!;
    ctx.scale(dpr, dpr);
    const css = getComputedStyle(document.documentElement);
    const v = (n: string) => `hsl(${css.getPropertyValue(n).trim()})`;
    const fg = v("--foreground"), primary = v("--primary"), accent = v("--accent"), muted = v("--muted-foreground");
    ctx.clearRect(0, 0, w, h);
    const R = Math.min(w, h) * 0.4 * zoom;
    const ca = Math.cos(rot.a), sa = Math.sin(rot.a), cb = Math.cos(rot.b), sb = Math.sin(rot.b);
    // ball axes: x->screen x, z->up, y->depth
    const project = (q: readonly number[]) => {
      const X = q[0], Y = q[2], Z = q[1];
      const x1 = X * ca - Z * sa, z1 = X * sa + Z * ca;
      const y2 = Y * cb - z1 * sb, z2 = Y * sb + z1 * cb;
      const k = 1 / (1 + z2 / 4);
      return { x: w / 2 + x1 * R * k, y: h / 2 - y2 * R * k, d: z2, k };
    };
    const ring = (f: (t: number) => number[]) => {
      ctx.beginPath();
      for (let i = 0; i <= 72; i++) { const s = project(f((i / 72) * Math.PI * 2)); i ? ctx.lineTo(s.x, s.y) : ctx.moveTo(s.x, s.y); }
      ctx.stroke();
    };
    ctx.lineWidth = 1; ctx.strokeStyle = muted;
    ctx.globalAlpha = 0.18;
    for (let m = 0; m < 6; m++) { const ph = (m / 6) * Math.PI; ring(t => [Math.cos(t) * Math.cos(ph), Math.cos(t) * Math.sin(ph), Math.sin(t)]); }
    for (const lat of [-Math.PI / 3, -Math.PI / 6, Math.PI / 6, Math.PI / 3]) ring(t => [Math.cos(lat) * Math.cos(t), Math.cos(lat) * Math.sin(t), Math.sin(lat)]);
    ctx.globalAlpha = 0.5; ring(t => [Math.cos(t), Math.sin(t), 0]);
    ctx.globalAlpha = 0.3;
    ([[1, 0, 0], [0, 1, 0], [0, 0, 1]] as const).forEach((a, i) => {
      const s1 = project(a.map(n => -n)), s2 = project(a);
      ctx.beginPath(); ctx.moveTo(s1.x, s1.y); ctx.lineTo(s2.x, s2.y); ctx.stroke();
      ctx.fillStyle = muted; ctx.font = "11px ui-monospace, monospace"; ctx.fillText(["x", "y", "z"][i], s2.x + 4, s2.y - 4);
    });
    ctx.globalAlpha = 1;

    // B2 only: bipolar cords encode bit b_i as polar sign 2*b_i-1. Visual tension, not a computed force.
    if (p === 2 && cordsOn) {
      ctx.font = "10px ui-monospace, monospace";
      for (let i = 0; i < 3; i++) {
        const sign = b2Orientation[i] * (2 * sel[i] - 1);
        for (const s0 of [1, -1]) {
          const pole = [0, 0, 0]; pole[i] = s0;
          const a = project([0, 0, 0]), b = project(pole);
          const taut = s0 === sign;
          ctx.strokeStyle = taut ? accent : muted;
          ctx.globalAlpha = taut ? 0.95 : 0.3;
          ctx.lineWidth = taut ? 3 : 1;
          ctx.setLineDash(taut ? [] : [2, 5]);
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          ctx.setLineDash([]);
          ctx.beginPath(); ctx.arc(b.x, b.y, taut ? 4 : 2.5, 0, Math.PI * 2); ctx.fillStyle = taut ? accent : muted; ctx.fill();
          const nearRight = b.x > w - 88;
          ctx.textAlign = nearRight ? "right" : "left";
          ctx.fillText(`${s0 > 0 ? "+" : "−"}${"xyz"[i]} · bit ${s0 === b2Orientation[i] ? 1 : 0}`, b.x + (nearRight ? -6 : 6), b.y + 12);
          ctx.textAlign = "left";
        }
      }
      ctx.globalAlpha = 1;
    }

    const ai = axis === "x" ? 0 : axis === "y" ? 1 : 2;
    const r0 = Math.max(1.6, Math.min(6, (R / p) * 0.18));
    const drawn = points.map(q => ({ q, s: project(q.ball) })).sort((a, b) => b.s.d - a.s.d);
    projRef.current = [];
    const sk = sel.join(","), ak = anti.join(",");
    for (const { q, s } of drawn) {
      const inSlice = axis === "none" || q.c[ai] === slice;
      if (inSlice) projRef.current.push({ x: s.x, y: s.y, c: q.c });
      const key = q.c.join(",");
      const isMem = selPt.cls != null && q.cls === selPt.cls;
      const special = key === sk || key === ak;
      const alpha = !inSlice ? 0.05 : selPt.cls != null && !isMem && !special ? 0.28 : 0.9;
      ctx.beginPath(); ctx.arc(s.x, s.y, r0 * s.k * (special ? 1.8 : isMem ? 1.3 : 1), 0, Math.PI * 2);
      ctx.fillStyle = q.cls == null ? `hsla(0,0%,50%,${alpha * 0.5})` : classColor(q.cls, alpha);
      ctx.fill();
    }
    const o = project([0, 0, 0]), sp = project(selPt.ball), ap = project(antiPt.ball);
    ctx.strokeStyle = primary; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(o.x, o.y); ctx.lineTo(sp.x, sp.y); ctx.stroke();
    if (!isSelfAnti) {
      ctx.setLineDash([4, 4]); ctx.strokeStyle = accent; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(sp.x, sp.y); ctx.lineTo(ap.x, ap.y); ctx.stroke(); ctx.setLineDash([]);
      ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(ap.x, ap.y, r0 * 2.6, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(o.x, o.y, 4, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = primary; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.arc(sp.x, sp.y, r0 * 3, 0, Math.PI * 2); ctx.stroke();
    // 2D overlaps at selected point that are NOT 3D coincidences
    const selKey = keyOf(selPt.ball);
    setOverlap2D(drawn.filter(({ q, s }) => q.c.join(",") !== sk && keyOf(q.ball) !== selKey && (s.x - sp.x) ** 2 + (s.y - sp.y) ** 2 < 16).length);
  }, [points, rot, zoom, axis, slice, sel, anti, selPt, antiPt, isSelfAnti, p, cordsOn, surfaceRevision, b2Orientation]);

  const onDown = (e: React.PointerEvent) => { drag.current = { x: e.clientX, y: e.clientY, moved: 0 }; (e.target as Element).setPointerCapture(e.pointerId); };
  const onMove = (e: React.PointerEvent) => {
    const d = drag.current; if (!d) return;
    const dx = e.clientX - d.x, dy = e.clientY - d.y;
    drag.current = { x: e.clientX, y: e.clientY, moved: d.moved + Math.abs(dx) + Math.abs(dy) };
    setRot(r => ({ a: r.a + dx * 0.01, b: Math.max(-1.5, Math.min(1.5, r.b + dy * 0.01)) }));
  };
  const onUp = (e: React.PointerEvent) => {
    const d = drag.current; drag.current = null;
    if (!d || d.moved > 4) return;
    const rect = canvasRef.current!.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    let best: Vec3 | null = null, bd = 144;
    for (const q of projRef.current) { const dd = (q.x - mx) ** 2 + (q.y - my) ** 2; if (dd < bd) { bd = dd; best = q.c; } }
    if (best) setSel([...best] as Vec3);
  };
  const turn = (da: number, db: number) => setRot(r => ({ a: r.a + da, b: Math.max(-1.5, Math.min(1.5, r.b + db)) }));
  const onKey = (e: React.KeyboardEvent) => {
    const m: Record<string, [number, number]> = { ArrowLeft: [-0.15, 0], ArrowRight: [0.15, 0], ArrowUp: [0, -0.15], ArrowDown: [0, 0.15] };
    if (m[e.key]) { e.preventDefault(); turn(...m[e.key]); }
  };

  const btn = "inline-flex items-center gap-1 px-2 py-1 border border-border font-mono text-xs hover:bg-primary/10 hover:text-primary transition-colors rounded-sm";
  const ang = (a: number | null) => (a === null ? "indefinido" : `${fmt(a)} rad`);

  return (
    <div className="space-y-6" data-testid="spherical-atlas">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Seleccionar base (vista esférica)">
        {sorted.map(b => (
          <button key={b.base} aria-pressed={b.base === p} onClick={() => {
            setP(b.base); setSel([1, 0, 0]); setSlice(0);
          }} data-testid={`button-sphere-base-${b.base}`}
            className={`${btn} ${b.base === p ? "border-primary bg-primary/10 text-primary" : ""}`}>B{b.base}</button>
        ))}
      </div>

      {p === 2 && (
        <p className="text-xs border border-dashed border-accent/50 bg-accent/5 p-3 text-muted-foreground leading-relaxed" data-testid="text-b2-limit">
          B2 admite −1, 0 y +1 en las coordenadas visuales. Introduce −1 o +1 para orientar cada eje y recorrer los ocho octantes; se muestra un octante por orientación. −1 y +1 representan el mismo residuo 1: cambian la imagen, no los ocho estados ni sus clases. El origen permanece en el centro.
          <span className="block mt-2">Cuerdas polares: tres diámetros atraviesan el origen. La mitad resaltada tiene signo σ_i·(2·b_i − 1), donde σ_i es la orientación elegida del eje. Es tensión visual, no una fuerza física ni una ley temporal. Los polos son referencias, no estados extra ni antípodas algebraicas.</span>
        </p>
      )}

      <div className="grid grid-cols-1 md:grid-cols-[1fr_16rem] gap-6">
        <div className="space-y-3">
          <canvas ref={canvasRef} tabIndex={0} onKeyDown={onKey}
            className="w-full aspect-square border border-border bg-background/60 cursor-grab active:cursor-grabbing touch-none rounded-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            role="img" aria-label={`Bola unidad con ${p ** 3} estados de F_${p}^3, origen en el centro. Flechas o arrastre para rotar; clic para seleccionar.`}
            onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp}
            onPointerCancel={() => { drag.current = null; }} data-testid="canvas-sphere" />
          <div className="flex flex-wrap items-center gap-2">
            <button className={btn} onClick={() => turn(-0.2, 0)} aria-label="Rotar a la izquierda" data-testid="button-sphere-left"><ArrowLeft className="h-3 w-3" /></button>
            <button className={btn} onClick={() => turn(0.2, 0)} aria-label="Rotar a la derecha" data-testid="button-sphere-right"><ArrowRight className="h-3 w-3" /></button>
            <button className={btn} onClick={() => turn(0, -0.2)} aria-label="Rotar hacia arriba" data-testid="button-sphere-up"><ArrowUp className="h-3 w-3" /></button>
            <button className={btn} onClick={() => turn(0, 0.2)} aria-label="Rotar hacia abajo" data-testid="button-sphere-down"><ArrowDown className="h-3 w-3" /></button>
            <button className={btn} onClick={() => setZoom(z => Math.min(4, z * 1.25))} aria-label="Acercar" data-testid="button-sphere-zoom-in"><ZoomIn className="h-3 w-3" /></button>
            <button className={btn} onClick={() => setZoom(z => Math.max(0.4, z / 1.25))} aria-label="Alejar" data-testid="button-sphere-zoom-out"><ZoomOut className="h-3 w-3" /></button>
            <button className={btn} onClick={() => { setZoom(1); setRot(DEFAULT_ROT); }} aria-label="Restablecer vista" data-testid="button-sphere-reset"><RotateCcw className="h-3 w-3" /> vista</button>
            <label className="font-mono text-xs text-muted-foreground flex items-center gap-1">corte (residuo)
              <select value={axis} onChange={e => setAxis(e.target.value as Axis)} className="bg-background border border-border px-1 py-0.5" data-testid="select-sphere-slice-axis">
                <option value="none">ninguno</option><option value="x">x =</option><option value="y">y =</option><option value="z">z =</option>
              </select>
            </label>
            {axis !== "none" && (
              <label className="font-mono text-xs text-muted-foreground flex items-center gap-1">
                <input type="range" min={0} max={p - 1} value={slice} onChange={e => setSlice(Number(e.target.value))} aria-label="Valor del corte por residuo" data-testid="input-sphere-slice" />{slice}
              </label>
            )}
            {p === 2 && (
              <label className="font-mono text-xs text-muted-foreground flex items-center gap-1">
                <input type="checkbox" checked={cordsOn} onChange={e => setCordsOn(e.target.checked)} data-testid="toggle-b2-cords" />
                cuerdas polares B2
              </label>
            )}
          </div>
          <fieldset className="flex flex-wrap gap-2 font-mono text-xs text-muted-foreground">
            <legend className="sr-only">Residuo seleccionado</legend>
            {(["x", "y", "z"] as const).map((n, i) => (
              <label key={n} className="flex items-center gap-1">{n}
                <CoordinateInput key={`${p}-${n}`} min={p === 2 ? -1 : 0} max={p - 1}
                  value={p === 2 ? lift[i] : sel[i]} name={n}
                  onCommit={value => {
                    const c = [...sel] as Vec3;
                    if (p === 2 && value !== 0) {
                      setB2Orientation(previous => {
                        const next = [...previous] as Vec3;
                        next[i] = value < 0 ? -1 : 1;
                        return next;
                      });
                    }
                    c[i] = mod(value, p); setSel(c);
                  }} />
              </label>
            ))}
          </fieldset>
        </div>

        <aside className="space-y-4 font-mono text-xs" aria-live="polite">
          <div className="space-y-1 border border-primary/40 p-3" data-testid="text-sphere-selected">
            <p className="uppercase tracking-widest text-primary">Seleccionado</p>
            <p>residuo: ({sel.join(", ")})</p>
            <p>levantado: ({lift.join(", ")})</p>
            <p className="break-words">bola: ({selPt?.ball.map(fmt).join(", ")})</p>
            <p>radio: {fmt(sph.radius)}</p>
            <p>θ polar: {ang(sph.theta)}</p>
            <p>φ azimut: {ang(sph.phi)}{sph.phi === null && sph.radius > 0 && " (sobre el eje z)"}</p>
            <p>Clase observada: {selPt?.cls ?? "sin datos"}{selPt?.cls != null && ` (${members} miembros)`}</p>
            <p className="text-accent">−s mod {p} = ({anti.join(", ")}){isSelfAnti && " (autoantípoda)"}</p>
          </div>
          {p === 2 && cordsOn && (
            <div className="space-y-1 border border-accent/50 p-3" data-testid="text-b2-polarity">
              <p className="uppercase tracking-widest text-accent">Polaridad (reloj bipolar)</p>
              {(["x", "y", "z"] as const).map((n, i) => (
                <p key={n}>{n}: bit {sel[i]} → signo {b2Orientation[i] * (2 * sel[i] - 1) > 0 ? "+1" : "−1"}</p>
              ))}
              <p className="text-muted-foreground">Estado binario {sel.join("")} · 8 combinaciones</p>
              <p className="text-muted-foreground">Orientación de ejes: ({b2Orientation.map(s => s > 0 ? "+" : "−").join(", ")})</p>
            </div>
          )}
          <div className="space-y-1 border border-border p-3 bg-card/40 text-muted-foreground">
            <p>Coincidencias 3D reales: {nCoincidentGroups === 0 ? "ninguna" : `${nCoincidentGroups} grupos`}</p>
            <p>Estados en esta misma posición 3D: {sameSpot}</p>
            <p>Solapes solo en proyección 2D aquí: {overlap2D}{overlap2D > 0 && " (rote para separarlos)"}</p>
          </div>
          <ul className="space-y-1 text-muted-foreground">
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full bg-foreground" /> origen (0,0,0), centro</li>
            <li className="flex items-center gap-2"><span className="h-0.5 w-3 bg-primary" /> segmento radial al seleccionado</li>
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full border-2 border-accent" /> antípoda −s</li>
            <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-full" style={{ background: classColor(3) }} /> color = clase observada (igual que el cubo)</li>
          </ul>
        </aside>
      </div>

      <div className="text-xs text-muted-foreground leading-relaxed border-l-2 border-accent/30 pl-3 space-y-2">
        <p>Convención de coordenadas, no topología demostrada ni transformación que preserve volumen. Los estados interiores se conservan dentro de la bola: el radio es la capa del cubo (norma infinito), no se proyecta todo a la superficie.</p>
        <Collapsible>
          <CollapsibleTrigger className="flex items-center gap-1 font-mono text-accent group" data-testid="button-sphere-formula">
            Fórmula <ChevronDown className="h-3 w-3 transition-transform group-data-[state=open]:rotate-180" />
          </CollapsibleTrigger>
          <CollapsibleContent className="pt-2 font-mono space-y-1">
            <p>c = a si a ≤ ⌊p/2⌋, si no a − p;  u = c / ⌊p/2⌋</p>
            <p>En B2: c_i = σ_i·a_i, con σ_i ∈ {"{−1,+1}"} elegido por eje; u = c.</p>
            <p>y = u · ‖u‖∞ / ‖u‖₂  (y = 0 si u = 0)  ⇒  ‖y‖₂ = ‖u‖∞</p>
            <p className="font-sans">Para primos impares los residuos quedan centrados y −s cae opuesto por el centro. No se usa Banach–Tarski: esto es una deformación finita y computable, y no la justifica ningún argumento de conservación de volumen.</p>
          </CollapsibleContent>
        </Collapsible>
      </div>
    </div>
  );
}
