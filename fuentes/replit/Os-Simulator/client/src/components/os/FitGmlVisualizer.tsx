import { useState, useEffect, useMemo, useCallback } from "react";
import {
  Hexagon, Send, Zap, Target, Loader2, AlertTriangle,
  CheckCircle2, RefreshCw, ChevronRight, Wifi, WifiOff, Info,
} from "lucide-react";
import { tokensFor, OS_ICON_SIZE, OS_TEXT_SIZE } from "@/lib/os-tokens";

// FIT-GML LAB pertenece al cuadrante VECTOR (flujo experimental, transiciones)
const T = tokensFor("vector");

type EnvelopeMode = string;

interface FitGmlEnvelope<T = any> {
  ok: boolean;
  result: T | null;
  warnings: string[];
  mode: EnvelopeMode;
  kind?: string;
}

interface FractalCellDTO {
  cell_id: string;
  payload: any;
  timestamp_iso: string;
  children: FractalCellDTO[];
}

interface FractalTapeDTO {
  root: FractalCellDTO;
  linear_log: any[];
  stats: {
    total_cells: number;
    depth: number;
    linear_log_size: number;
    merkle_hash: string;
  };
}

interface GMLObjectDTO {
  kind: "point" | "line" | "polygon" | "sphere_ref";
  coords: number[][];
  attrs: Record<string, any>;
  periodic_mask?: number[];
}

interface ParseEventResult {
  gml: GMLObjectDTO;
  cell_id: string;
  tape_merkle: string;
}

interface MpqcPredictResult {
  next_state: number[];
  controller: { state_dim: number; control_dim: number; seed: number; mode: string };
}

interface MpqcOptimizeResult {
  controls: number[][];
  trajectory: number[][];
  final_state: number[];
  final_cost: number;
  horizon: number;
  recommendation_for_hermes: boolean;
  authority: boolean;
  controller: any;
}

interface AuditStatus {
  initialized: boolean;
  threshold: number;
  appends_seen: number;
  anchors_recorded: number;
  errors: number;
  last_anchor_status?: string | null;
  last_anchor_ts?: number | null;
  last_merkle_anchored?: string | null;
}

const EVENT_TYPES = [
  { value: "tick", label: "tick (point)" },
  { value: "heartbeat", label: "heartbeat (point)" },
  { value: "bing", label: "bing (point)" },
  { value: "transition", label: "transition (line)" },
  { value: "edge", label: "edge (line)" },
  { value: "trajectory", label: "trajectory (line)" },
  { value: "state", label: "state (polygon)" },
  { value: "phase", label: "phase (polygon)" },
  { value: "region", label: "region (polygon)" },
  { value: "memory_ref", label: "memory_ref (sphere)" },
  { value: "crystal", label: "crystal (sphere)" },
];

function ModeBadge({ mode, ok }: { mode?: string; ok?: boolean }) {
  if (!mode) return null;
  const palette = !ok
    ? "bg-red-900/40 text-red-300 border-red-500/40"
    : mode === "simulated_classical"
    ? "bg-yellow-900/40 text-yellow-300 border-yellow-500/40"
    : mode === "disabled"
    ? "bg-zinc-900/40 text-zinc-400 border-zinc-500/40"
    : mode === "error"
    ? "bg-red-900/40 text-red-300 border-red-500/40"
    : "bg-green-900/40 text-green-300 border-green-500/40";
  return (
    <span
      className={`px-1.5 py-0.5 text-[9px] font-mono rounded border ${palette}`}
      data-testid={`badge-mode-${mode}`}
    >
      {mode}
    </span>
  );
}

function WarningsBlock({ warnings }: { warnings?: string[] }) {
  if (!warnings || warnings.length === 0) return null;
  return (
    <div className="mt-2 p-2 border border-yellow-500/30 bg-yellow-900/10 rounded text-[10px] text-yellow-300/90">
      {warnings.map((w, i) => (
        <div key={i} className="flex items-start gap-1" data-testid={`warning-${i}`}>
          <AlertTriangle size={10} className="mt-0.5 shrink-0" />
          <span>{w}</span>
        </div>
      ))}
    </div>
  );
}

async function postJson<T>(url: string, body: any): Promise<FitGmlEnvelope<T>> {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return (await res.json()) as FitGmlEnvelope<T>;
}

async function getJson<T>(url: string): Promise<FitGmlEnvelope<T>> {
  const res = await fetch(url);
  return (await res.json()) as FitGmlEnvelope<T>;
}

// ═══════════════════════════════════════════════════════════════════════
// TAB: FRACTAL TAPE
// ═══════════════════════════════════════════════════════════════════════
function CellNode({ cell, depth = 0 }: { cell: FractalCellDTO; depth?: number }) {
  const [open, setOpen] = useState(depth < 2);
  const hasChildren = cell.children && cell.children.length > 0;
  const payloadPreview = useMemo(() => {
    const s = JSON.stringify(cell.payload);
    return s.length > 60 ? s.slice(0, 60) + "…" : s;
  }, [cell.payload]);
  const kindHint = cell.payload?.gml?.kind || cell.payload?.kind || "data";

  return (
    <div
      className="border-l border-green-500/20 ml-1"
      style={{ paddingLeft: 6 }}
      data-testid={`cell-${cell.cell_id}`}
    >
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-1 text-[10px] font-mono text-green-300/90 hover:text-green-200 py-0.5"
      >
        {hasChildren ? (
          <ChevronRight
            size={10}
            className={`transition-transform ${open ? "rotate-90" : ""}`}
          />
        ) : (
          <span className="w-[10px]" />
        )}
        <span className="text-purple-300">{cell.cell_id.slice(0, 8)}</span>
        <span className="text-zinc-500">[{kindHint}]</span>
        <span className="text-green-200/70 truncate max-w-[180px]" title={JSON.stringify(cell.payload, null, 2)}>
          {payloadPreview}
        </span>
        {hasChildren && (
          <span className="text-yellow-400/60">×{cell.children.length}</span>
        )}
      </button>
      {open && hasChildren && (
        <div>
          {cell.children.map((c) => (
            <CellNode key={c.cell_id} cell={c} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  );
}

function TapeTab({ tape, audit, loading, error, onRefresh }: {
  tape: FractalTapeDTO | null;
  audit: AuditStatus | null;
  loading: boolean;
  error: string | null;
  onRefresh: () => void;
}) {
  const merkleNow = tape?.stats.merkle_hash;
  const merkleAnchored = audit?.last_merkle_anchored;
  const isAnchored = !!(merkleNow && merkleAnchored && merkleNow === merkleAnchored);
  const sinceAnchor = audit
    ? Math.max(0, audit.appends_seen - audit.anchors_recorded * audit.threshold)
    : 0;
  const nextAnchorIn = audit ? Math.max(0, audit.threshold - sinceAnchor) : null;
  return (
    <div className="p-3 space-y-2 text-green-200">
      <div className="flex items-center justify-between">
        <h3 className="text-xs font-mono text-green-300">CINTA FRACTAL</h3>
        <button
          onClick={onRefresh}
          disabled={loading}
          className="text-[10px] flex items-center gap-1 px-2 py-1 border border-green-500/30 hover:bg-green-500/10 rounded disabled:opacity-50"
          data-testid="button-refresh-tape"
        >
          <RefreshCw size={10} className={loading ? "animate-spin" : ""} />
          refrescar
        </button>
      </div>
      {error && (
        <div className="text-[10px] text-red-400 border border-red-500/30 bg-red-900/20 p-2 rounded">
          {error}
        </div>
      )}
      {tape && (
        <>
          <div className="grid grid-cols-2 gap-2 text-[10px] font-mono">
            <div className="border border-green-500/20 p-1.5 rounded">
              <div className="text-green-400/60">celdas totales</div>
              <div className="text-green-200" data-testid="text-total-cells">
                {tape.stats.total_cells}
              </div>
            </div>
            <div className="border border-green-500/20 p-1.5 rounded">
              <div className="text-green-400/60">profundidad</div>
              <div className="text-green-200" data-testid="text-depth">
                {tape.stats.depth}
              </div>
            </div>
            <div className="border border-green-500/20 p-1.5 rounded">
              <div className="text-green-400/60">log lineal (compat)</div>
              <div className="text-green-200" data-testid="text-linear-log-size">
                {tape.stats.linear_log_size}
              </div>
            </div>
            <div className="border border-green-500/20 p-1.5 rounded">
              <div className="text-green-400/60">merkle root</div>
              <div className="text-purple-300 truncate" title={tape.stats.merkle_hash} data-testid="text-merkle-hash">
                {tape.stats.merkle_hash.slice(0, 16)}…
              </div>
            </div>
          </div>

          {/* HLC anchor block — cierra el loop visual: TAPE → HLC chain del wallet */}
          <div
            className={`border rounded p-2 text-[10px] font-mono ${
              isAnchored
                ? "border-purple-500/40 bg-purple-900/15"
                : "border-zinc-700/40 bg-black/30"
            }`}
            data-testid="block-hlc-anchor"
          >
            <div className="flex items-center justify-between mb-1">
              <span className="text-purple-300">ANCLA HLC ↔ WALLET CHAIN</span>
              {audit ? (
                isAnchored ? (
                  <span
                    className="px-1.5 py-0.5 rounded border border-purple-400/60 bg-purple-700/40 text-purple-100 text-[9px]"
                    data-testid="badge-anchor-synced"
                  >
                    MERKLE ANCLADO
                  </span>
                ) : (
                  <span
                    className="px-1.5 py-0.5 rounded border border-yellow-500/40 bg-yellow-900/20 text-yellow-300 text-[9px]"
                    data-testid="badge-anchor-pending"
                  >
                    pendiente +{nextAnchorIn}
                  </span>
                )
              ) : (
                <span className="text-zinc-500 text-[9px]">sin auditor</span>
              )}
            </div>
            {audit ? (
              <div className="grid grid-cols-2 gap-x-3 gap-y-0.5">
                <div className="text-zinc-500">
                  threshold: <span className="text-zinc-200" data-testid="text-anchor-threshold">{audit.threshold}</span>
                </div>
                <div className="text-zinc-500">
                  appends_seen: <span className="text-zinc-200" data-testid="text-appends-seen">{audit.appends_seen}</span>
                </div>
                <div className="text-zinc-500">
                  anchors: <span className="text-zinc-200" data-testid="text-anchors-recorded">{audit.anchors_recorded}</span>
                </div>
                <div className="text-zinc-500">
                  errors: <span className={audit.errors > 0 ? "text-red-300" : "text-zinc-200"}>{audit.errors}</span>
                </div>
                <div className="text-zinc-500">
                  last status: <span className={audit.last_anchor_status === "ok" ? "text-green-300" : "text-zinc-300"}>
                    {audit.last_anchor_status || "—"}
                  </span>
                </div>
                <div className="text-zinc-500">
                  inicializado: <span className={audit.initialized ? "text-green-300" : "text-red-300"}>
                    {audit.initialized ? "sí" : "no"}
                  </span>
                </div>
                {audit.last_merkle_anchored && (
                  <div className="col-span-2 text-zinc-500 truncate" title={audit.last_merkle_anchored}>
                    último anclado: <span className="text-purple-300">{audit.last_merkle_anchored.slice(0, 16)}…</span>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-zinc-500 text-[9px]">esperando audit-status…</div>
            )}
          </div>

          <div className="border border-green-500/20 rounded p-2 max-h-[260px] overflow-y-auto bg-black/30">
            <CellNode cell={tape.root} />
          </div>
        </>
      )}
      {!tape && !loading && !error && (
        <div className="text-[10px] text-zinc-500 italic">sin datos — refrescá</div>
      )}
      {loading && !tape && (
        <div className="flex items-center gap-2 text-[10px] text-green-400">
          <Loader2 size={12} className="animate-spin" /> cargando cinta…
        </div>
      )}
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════
// TAB: PARSE EVENT
// ═══════════════════════════════════════════════════════════════════════
function ParseEventTab({ onParsed, onApiResult }: {
  onParsed: () => void;
  onApiResult: (env: FitGmlEnvelope<any>) => void;
}) {
  const [type, setType] = useState("tick");
  const [phase, setPhase] = useState(0.5);
  const [intensity, setIntensity] = useState(1.0);
  const [tick, setTick] = useState(7);
  const [period, setPeriod] = useState(12);
  const [density, setDensity] = useState(0.5);
  const [sides, setSides] = useState(5);
  const [submitting, setSubmitting] = useState(false);
  const [last, setLast] = useState<FitGmlEnvelope<ParseEventResult> | null>(null);

  const submit = useCallback(async () => {
    setSubmitting(true);
    try {
      const event: any = { type, phase, intensity, source: "FitGmlVisualizer" };
      if (["tick", "heartbeat", "bing"].includes(type)) {
        event.tick = tick;
        event.period = period;
        event.density = density;
      }
      if (["state", "phase", "region"].includes(type)) {
        event.sides = sides;
      }
      const res = await postJson<ParseEventResult>("/api/fit-gml/parse-event", { event });
      setLast(res);
      onApiResult(res);
      if (res.ok) onParsed();
    } catch (e: any) {
      const env: FitGmlEnvelope<any> = {
        ok: false, result: null, warnings: [String(e)], mode: "network_error",
      };
      setLast(env);
      onApiResult(env);
    } finally {
      setSubmitting(false);
    }
  }, [type, phase, intensity, tick, period, density, sides, onParsed, onApiResult]);

  return (
    <div className="p-3 space-y-2 text-green-200 text-[10px] font-mono">
      <h3 className="text-xs text-green-300">PARSE EVENT → GML</h3>
      <div className="space-y-1.5">
        <label className="block">
          <span className="text-green-400/70">type</span>
          <select
            value={type}
            onChange={(e) => setType(e.target.value)}
            className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
            data-testid="select-event-type"
          >
            {EVENT_TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </label>
        <div className="grid grid-cols-2 gap-2">
          <label className="block">
            <span className="text-green-400/70">phase (rad)</span>
            <input
              type="number" step="0.1" value={phase}
              onChange={(e) => setPhase(parseFloat(e.target.value) || 0)}
              className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
              data-testid="input-phase"
            />
          </label>
          <label className="block">
            <span className="text-green-400/70">intensity</span>
            <input
              type="number" step="0.1" value={intensity}
              onChange={(e) => setIntensity(parseFloat(e.target.value) || 0)}
              className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
              data-testid="input-intensity"
            />
          </label>
        </div>
        {["tick", "heartbeat", "bing"].includes(type) && (
          <div className="grid grid-cols-3 gap-2">
            <label className="block">
              <span className="text-green-400/70">tick</span>
              <input
                type="number" value={tick}
                onChange={(e) => setTick(parseInt(e.target.value) || 0)}
                className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
                data-testid="input-tick"
              />
            </label>
            <label className="block">
              <span className="text-green-400/70">period</span>
              <input
                type="number" value={period} min={1}
                onChange={(e) => setPeriod(parseInt(e.target.value) || 1)}
                className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
                data-testid="input-period"
              />
            </label>
            <label className="block">
              <span className="text-green-400/70">density</span>
              <input
                type="number" step="0.1" min={0} max={1} value={density}
                onChange={(e) => setDensity(parseFloat(e.target.value) || 0)}
                className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
                data-testid="input-density"
              />
            </label>
          </div>
        )}
        {["state", "phase", "region"].includes(type) && (
          <label className="block">
            <span className="text-green-400/70">sides (polígono)</span>
            <input
              type="number" min={3} max={20} value={sides}
              onChange={(e) => setSides(parseInt(e.target.value) || 3)}
              className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
              data-testid="input-sides"
            />
          </label>
        )}
        <button
          onClick={submit}
          disabled={submitting}
          className="w-full mt-1 px-2 py-1.5 border border-green-500/40 bg-green-500/10 hover:bg-green-500/20 rounded flex items-center justify-center gap-1 disabled:opacity-50"
          data-testid="button-parse-event"
        >
          {submitting ? <Loader2 size={11} className="animate-spin" /> : <Send size={11} />}
          parse + append
        </button>
      </div>
      {last && (
        <div className="mt-2 border border-green-500/20 rounded p-2 bg-black/30">
          <div className="flex items-center gap-1 mb-1">
            {last.ok ? (
              <CheckCircle2 size={11} className="text-green-400" />
            ) : (
              <AlertTriangle size={11} className="text-red-400" />
            )}
            <ModeBadge mode={last.mode} ok={last.ok} />
            {last.kind && <span className="text-red-300 text-[9px]">{last.kind}</span>}
          </div>
          {last.ok && last.result && (
            <>
              <div className="text-green-300 text-[9px]">cell_id: <span className="text-purple-300">{last.result.cell_id}</span></div>
              <div className="text-green-300 text-[9px]">kind: <span className="text-yellow-300">{last.result.gml.kind}</span></div>
              <div className="text-green-300 text-[9px]">coords ({last.result.gml.coords.length}):</div>
              <div className="text-green-200/80 text-[9px] pl-2 max-h-20 overflow-y-auto">
                {last.result.gml.coords.map((c, i) => (
                  <div key={i}>[{c.map((x) => x.toFixed(3)).join(", ")}]</div>
                ))}
              </div>
              {last.result.gml.periodic_mask && (
                <div className="mt-1">
                  <div className="text-green-400/70 text-[9px]">periodic_mask:</div>
                  <div className="flex gap-0.5 mt-0.5">
                    {last.result.gml.periodic_mask.map((b, i) => (
                      <div
                        key={i}
                        className={`w-3 h-3 rounded-sm ${b ? "bg-green-400" : "bg-zinc-700"}`}
                        title={`tick ${i}: ${b}`}
                      />
                    ))}
                  </div>
                </div>
              )}
              <div className="text-zinc-500 text-[9px] mt-1">
                tape merkle: <span className="text-purple-300">{last.result.tape_merkle.slice(0, 16)}…</span>
              </div>
            </>
          )}
          <WarningsBlock warnings={last.warnings} />
        </div>
      )}
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════
// TAB: MPQC
// ═══════════════════════════════════════════════════════════════════════
function MpqcTab({ onApiResult }: { onApiResult: (env: FitGmlEnvelope<any>) => void }) {
  const [stateStr, setStateStr] = useState("1.0, 0.0, 0.5, -0.3");
  const [controlStr, setControlStr] = useState("0.2, -0.1");
  const [targetStr, setTargetStr] = useState("0.0, 0.0, 0.0, 0.0");
  const [horizon, setHorizon] = useState(5);
  const [candidates, setCandidates] = useState(32);
  const [predicting, setPredicting] = useState(false);
  const [optimizing, setOptimizing] = useState(false);
  const [predictResp, setPredictResp] = useState<FitGmlEnvelope<MpqcPredictResult> | null>(null);
  const [optimizeResp, setOptimizeResp] = useState<FitGmlEnvelope<MpqcOptimizeResult> | null>(null);

  const parseVec = (s: string): number[] =>
    s.split(",").map((x) => parseFloat(x.trim())).filter((n) => !isNaN(n));

  const doPredict = async () => {
    setPredicting(true);
    try {
      const res = await postJson<MpqcPredictResult>("/api/mpqc/predict", {
        state: parseVec(stateStr),
        control: parseVec(controlStr),
      });
      setPredictResp(res);
      onApiResult(res);
    } catch (e: any) {
      const env: FitGmlEnvelope<any> = {
        ok: false, result: null, warnings: [String(e)], mode: "network_error",
      };
      setPredictResp(env); onApiResult(env);
    } finally { setPredicting(false); }
  };

  const doOptimize = async () => {
    setOptimizing(true);
    try {
      const res = await postJson<MpqcOptimizeResult>("/api/mpqc/optimize", {
        state: parseVec(stateStr),
        target: parseVec(targetStr),
        horizon,
        candidates_per_step: candidates,
      });
      setOptimizeResp(res);
      onApiResult(res);
    } catch (e: any) {
      const env: FitGmlEnvelope<any> = {
        ok: false, result: null, warnings: [String(e)], mode: "network_error",
      };
      setOptimizeResp(env); onApiResult(env);
    } finally { setOptimizing(false); }
  };

  return (
    <div className="p-3 space-y-3 text-green-200 text-[10px] font-mono">
      <div className="flex items-center gap-1 p-1.5 border border-yellow-500/40 bg-yellow-900/10 rounded text-[9px] text-yellow-300">
        <Info size={10} className="shrink-0" />
        <span>NO es computación cuántica real. Controlador clásico simulado. Recomendación, no autoridad.</span>
      </div>
      <h3 className="text-xs text-green-300">MPQC SIMULATED</h3>
      <label className="block">
        <span className="text-green-400/70">state (csv)</span>
        <input
          value={stateStr} onChange={(e) => setStateStr(e.target.value)}
          className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
          data-testid="input-mpqc-state"
        />
      </label>

      <div className="border border-green-500/20 rounded p-2 space-y-1.5">
        <div className="text-green-300 flex items-center gap-1"><Zap size={10} /> PREDICT</div>
        <label className="block">
          <span className="text-green-400/70">control (csv)</span>
          <input
            value={controlStr} onChange={(e) => setControlStr(e.target.value)}
            className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
            data-testid="input-mpqc-control"
          />
        </label>
        <button
          onClick={doPredict} disabled={predicting}
          className="w-full px-2 py-1 border border-green-500/40 bg-green-500/10 hover:bg-green-500/20 rounded flex items-center justify-center gap-1 disabled:opacity-50"
          data-testid="button-mpqc-predict"
        >
          {predicting ? <Loader2 size={11} className="animate-spin" /> : <Zap size={11} />}
          predict_next_state
        </button>
        {predictResp && (
          <div className="mt-1 p-1.5 bg-black/30 rounded">
            <div className="flex items-center gap-1">
              {predictResp.ok ? <CheckCircle2 size={11} className="text-green-400" /> : <AlertTriangle size={11} className="text-red-400" />}
              <ModeBadge mode={predictResp.mode} ok={predictResp.ok} />
            </div>
            {predictResp.ok && predictResp.result && (
              <div className="text-[9px] mt-1">
                next_state: <span className="text-yellow-300">[{predictResp.result.next_state.map((x) => x.toFixed(4)).join(", ")}]</span>
              </div>
            )}
            <WarningsBlock warnings={predictResp.warnings} />
          </div>
        )}
      </div>

      <div className="border border-green-500/20 rounded p-2 space-y-1.5">
        <div className="text-green-300 flex items-center gap-1"><Target size={10} /> OPTIMIZE</div>
        <label className="block">
          <span className="text-green-400/70">target (csv)</span>
          <input
            value={targetStr} onChange={(e) => setTargetStr(e.target.value)}
            className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
            data-testid="input-mpqc-target"
          />
        </label>
        <div className="grid grid-cols-2 gap-2">
          <label className="block">
            <span className="text-green-400/70">horizon</span>
            <input
              type="number" value={horizon} min={1} max={50}
              onChange={(e) => setHorizon(parseInt(e.target.value) || 1)}
              className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
              data-testid="input-mpqc-horizon"
            />
          </label>
          <label className="block">
            <span className="text-green-400/70">candidates/step</span>
            <input
              type="number" value={candidates} min={1} max={256}
              onChange={(e) => setCandidates(parseInt(e.target.value) || 1)}
              className="mt-0.5 w-full bg-black/40 border border-green-500/30 rounded px-1.5 py-1 text-green-200"
              data-testid="input-mpqc-candidates"
            />
          </label>
        </div>
        <button
          onClick={doOptimize} disabled={optimizing}
          className="w-full px-2 py-1 border border-green-500/40 bg-green-500/10 hover:bg-green-500/20 rounded flex items-center justify-center gap-1 disabled:opacity-50"
          data-testid="button-mpqc-optimize"
        >
          {optimizing ? <Loader2 size={11} className="animate-spin" /> : <Target size={11} />}
          optimize_control (greedy seed)
        </button>
        {optimizeResp && (
          <div className="mt-1 p-1.5 bg-black/30 rounded">
            <div className="flex items-center gap-1 flex-wrap">
              {optimizeResp.ok ? <CheckCircle2 size={11} className="text-green-400" /> : <AlertTriangle size={11} className="text-red-400" />}
              <ModeBadge mode={optimizeResp.mode} ok={optimizeResp.ok} />
              {optimizeResp.ok && optimizeResp.result && (
                <span className="text-[9px] text-zinc-400">authority={String(optimizeResp.result.authority)}</span>
              )}
            </div>
            {optimizeResp.ok && optimizeResp.result && (
              <div className="text-[9px] mt-1 space-y-0.5">
                <div>final_cost: <span className="text-yellow-300">{optimizeResp.result.final_cost.toFixed(4)}</span></div>
                <div>final_state: <span className="text-green-300">[{optimizeResp.result.final_state.map((x) => x.toFixed(3)).join(", ")}]</span></div>
                <details className="text-zinc-400">
                  <summary className="cursor-pointer">trayectoria ({optimizeResp.result.trajectory.length} pasos)</summary>
                  <div className="pl-2 mt-1 max-h-24 overflow-y-auto">
                    {optimizeResp.result.trajectory.map((s, i) => (
                      <div key={i}>t={i}: [{s.map((x) => x.toFixed(2)).join(", ")}]</div>
                    ))}
                  </div>
                </details>
              </div>
            )}
            <WarningsBlock warnings={optimizeResp.warnings} />
          </div>
        )}
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════
// MAIN COMPONENT
// ═══════════════════════════════════════════════════════════════════════
type TabId = "tape" | "parse" | "mpqc";

export default function FitGmlVisualizer() {
  const [tab, setTab] = useState<TabId>("tape");
  const [tape, setTape] = useState<FractalTapeDTO | null>(null);
  const [tapeLoading, setTapeLoading] = useState(false);
  const [tapeError, setTapeError] = useState<string | null>(null);
  const [featureEnabled, setFeatureEnabled] = useState<boolean | null>(null);
  const [lastApi, setLastApi] = useState<FitGmlEnvelope<any> | null>(null);
  const [audit, setAudit] = useState<AuditStatus | null>(null);

  const [offlineDemo, setOfflineDemo] = useState(false);

  const buildOfflineDemo = (): FractalTapeDTO => ({
    root: {
      cell_id: "root",
      payload: { kind: "tape_root", demo: true },
      timestamp_iso: "1970-01-01T00:00:00.000000Z",
      children: [
        {
          cell_id: "demo-a",
          payload: { kind: "demo", note: "API offline — datos sintéticos" },
          timestamp_iso: "1970-01-01T00:00:00.000000Z",
          children: [],
        },
      ],
    },
    linear_log: [],
    stats: {
      total_cells: 2,
      depth: 2,
      linear_log_size: 0,
      merkle_hash: "0".repeat(64),
    },
  });

  const fetchAudit = useCallback(async () => {
    try {
      const r = await fetch("/api/fit-gml/audit-status");
      const d = await r.json();
      if (d?.success && d?.audit) {
        setAudit(d.audit as AuditStatus);
      }
    } catch {
      // silencioso: audit es complementario, no bloquea TAPE
    }
  }, []);

  const fetchTape = useCallback(async () => {
    setTapeLoading(true);
    setTapeError(null);
    try {
      const res = await getJson<FractalTapeDTO>("/api/fit-gml/fractal-tape");
      setLastApi(res);
      setOfflineDemo(false);
      if (!res.ok) {
        setTapeError(res.warnings?.[0] || res.kind || "API returned ok=false");
        if (res.kind === "DisabledFeature") {
          setFeatureEnabled(false);
        } else {
          setFeatureEnabled(true); // API responde pero hubo error lógico
        }
        return;
      }
      setTape(res.result);
      setFeatureEnabled(true);
    } catch (e: any) {
      // Solo en este caso (red caída) usamos el fallback demo etiquetado
      setTapeError(`network: ${e?.message || e} — mostrando demo offline`);
      setFeatureEnabled(null);
      setTape(buildOfflineDemo());
      setOfflineDemo(true);
    } finally {
      setTapeLoading(false);
    }
  }, []);

  const refreshAll = useCallback(() => {
    fetchTape();
    fetchAudit();
  }, [fetchTape, fetchAudit]);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  const tabs: { id: TabId; label: string; icon: any }[] = [
    { id: "tape", label: "TAPE", icon: Hexagon },
    { id: "parse", label: "PARSE", icon: Send },
    { id: "mpqc", label: "MPQC", icon: Zap },
  ];

  return (
    <div className="flex flex-col h-full bg-black text-green-200 font-mono">
      {/* Header status bar (consume os-tokens del cuadrante VECTOR) */}
      <div className={`flex items-center justify-between px-2 py-1.5 border-b ${T.borderAccent} bg-black/60`}>
        <div className="flex items-center gap-1.5">
          <Hexagon size={OS_ICON_SIZE.small} className={T.iconClass} />
          <span className={`${OS_TEXT_SIZE.data} ${T.textAccent}`}>FIT-GML LAB</span>
          <span className={`${OS_TEXT_SIZE.data} text-zinc-500`}>experimental</span>
        </div>
        <div className="flex items-center gap-1.5">
          {offlineDemo && (
            <span className="text-[9px] text-orange-400 flex items-center gap-1" data-testid="status-offline-demo">
              <WifiOff size={9} /> demo-offline
            </span>
          )}
          {featureEnabled === null && !offlineDemo && (
            <span className="text-[9px] text-zinc-500 flex items-center gap-1">
              <Loader2 size={9} className="animate-spin" /> probing
            </span>
          )}
          {featureEnabled === true && (
            <span className="text-[9px] text-green-400 flex items-center gap-1" data-testid="status-feature-enabled">
              <Wifi size={9} /> FEATURE_FIT_GML=on
            </span>
          )}
          {featureEnabled === false && (
            <span className="text-[9px] text-red-400 flex items-center gap-1" data-testid="status-feature-disabled">
              <WifiOff size={9} /> FEATURE_FIT_GML=off
            </span>
          )}
          {lastApi && <ModeBadge mode={lastApi.mode} ok={lastApi.ok} />}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-green-500/20 bg-black/40">
        {tabs.map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`flex-1 px-2 py-1.5 text-[11px] flex items-center justify-center gap-1 border-r border-green-500/20 last:border-r-0 ${
                tab === t.id
                  ? "bg-green-700/30 text-green-200"
                  : "text-green-300/60 hover:bg-green-500/10"
              }`}
              data-testid={`tab-fitgml-${t.id}`}
            >
              <Icon size={11} /> {t.label}
            </button>
          );
        })}
      </div>

      {/* Body */}
      <div className="flex-1 overflow-y-auto">
        {featureEnabled === false ? (
          <div className="p-4 text-center text-red-300 text-[11px]">
            <WifiOff size={20} className="mx-auto mb-2 opacity-60" />
            <div>FEATURE_FIT_GML está desactivado.</div>
            <div className="text-[9px] text-zinc-500 mt-1">Setá la env var a "true" para habilitar el laboratorio.</div>
          </div>
        ) : (
          <>
            {tab === "tape" && (
              <TapeTab tape={tape} audit={audit} loading={tapeLoading} error={tapeError} onRefresh={refreshAll} />
            )}
            {tab === "parse" && (
              <ParseEventTab onParsed={refreshAll} onApiResult={setLastApi} />
            )}
            {tab === "mpqc" && (
              <MpqcTab onApiResult={setLastApi} />
            )}
          </>
        )}
      </div>
    </div>
  );
}
