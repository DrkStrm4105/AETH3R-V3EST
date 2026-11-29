import { useState, useEffect, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Atom, Network, BookOpen, FlaskConical, Loader2, AlertTriangle,
  CheckCircle2, RotateCcw, ChevronRight, Wifi, WifiOff,
} from "lucide-react";
import { tokensFor, OS_ICON_SIZE, OS_TEXT_SIZE } from "@/lib/os-tokens";

// Base Radikal Lab pertenece al cuadrante VECTOR (flujo: traducción/codificación experimental).
const T = tokensFor("vector");

type Mode = "exact" | "approx" | "symbolic" | "unknown";

interface ApiEnvelope {
  success: boolean;
  mode?: Mode;
  warnings?: string[];
  error?: string;
  kind?: string;
}

interface TranslateResponse extends ApiEnvelope {
  decimal?: number;
  from?: { base: string; digits: any[]; frac_digits?: number[]; string: string };
  to?: { base: string; digits: any[]; frac_digits?: number[]; string: string };
  axiom?: string;
}

interface ExamplesResponse extends ApiEnvelope {
  examples?: {
    translate: { label: string; value: any; from: string; to: string }[];
    encode_int: { label: string; value: number; n: number; k: number }[];
    encode_text: { label: string; text: string; n: number; k: number }[];
    axiom: string;
    modes_doc: Record<string, string>;
  };
}

interface ManifestResponse extends ApiEnvelope {
  manifest?: any;
}

interface EncodeResponse extends ApiEnvelope {
  type?: "integer" | "text";
  fragments?: { index: number; share: string; n: number; k: number; prime: string }[];
  chunks?: { chunk_index: number; byte_length: number; fragments: any[] }[];
  n?: number;
  k?: number;
  scheme?: string;
}

interface DecodeResponse extends ApiEnvelope {
  type?: "integer" | "text";
  value?: string;
  value_hex?: string;
  text?: string;
}

const BASES = [
  { value: "10", label: "Decimal (10)" },
  { value: "2", label: "Binario (2)" },
  { value: "3", label: "Ternario (3)" },
  { value: "8", label: "Octal (8)" },
  { value: "16", label: "Hexadecimal (16)" },
  { value: "BR-3", label: "BR-3 (ternario balanceado)" },
  { value: "BR-PHI", label: "BR-φ (base áurea)" },
];

function ModeBadge({ mode }: { mode?: Mode | string }) {
  if (!mode) return null;
  const styles: Record<string, string> = {
    exact: "bg-green-900/40 text-green-300 border-green-500/40",
    approx: "bg-yellow-900/40 text-yellow-300 border-yellow-500/40",
    symbolic: "bg-purple-900/40 text-purple-300 border-purple-500/40",
    unknown: "bg-zinc-900/40 text-zinc-400 border-zinc-500/40",
  };
  return (
    <span
      className={`px-2 py-0.5 text-[10px] font-mono rounded border ${styles[mode] || styles.unknown}`}
      data-testid={`badge-mode-${mode}`}
    >
      mode={mode}
    </span>
  );
}

function StatusBar({
  apiOnline,
  lastMode,
  lastWarnings,
  lastChecksum,
}: {
  apiOnline: boolean;
  lastMode?: Mode | string;
  lastWarnings: string[];
  lastChecksum?: string;
}) {
  return (
    <div
      className={`border-b ${T.borderAccent} bg-black/60 px-3 py-1.5 flex items-center gap-3 ${OS_TEXT_SIZE.label} font-mono ${T.textAccent}`}
      data-testid="status-bar"
    >
      <div className="flex items-center gap-1" data-testid="status-api">
        {apiOnline ? (
          <>
            <Wifi size={OS_ICON_SIZE.small} className={T.iconClass} />
            <span className={T.iconClass}>API online</span>
          </>
        ) : (
          <>
            <WifiOff size={OS_ICON_SIZE.small} className="text-red-400" />
            <span className="text-red-400">API offline</span>
          </>
        )}
      </div>
      <span className="text-zinc-600">|</span>
      <div className="flex items-center gap-1">
        <span className="text-zinc-500">último modo:</span>
        <ModeBadge mode={lastMode} />
      </div>
      <span className="text-zinc-600">|</span>
      <div
        className="flex items-center gap-1 truncate flex-1"
        title={lastWarnings.join(" · ") || "sin warnings"}
        data-testid="status-warnings"
      >
        {lastWarnings.length > 0 ? (
          <>
            <AlertTriangle size={OS_ICON_SIZE.small} className="text-yellow-400 shrink-0" />
            <span className="text-yellow-300 truncate">{lastWarnings[0]}</span>
            {lastWarnings.length > 1 && (
              <span className="text-zinc-500">+{lastWarnings.length - 1}</span>
            )}
          </>
        ) : (
          <span className="text-zinc-600">sin warnings</span>
        )}
      </div>
      {lastChecksum && (
        <>
          <span className="text-zinc-600">|</span>
          <span
            className="text-cyan-400 truncate"
            title={lastChecksum}
            data-testid="status-checksum"
          >
            {lastChecksum.slice(0, 12)}…
          </span>
        </>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────
// Tab: Traductor
// ─────────────────────────────────────────────────────────────────────
interface TranslatorPrefill {
  value: any;
  from: string;
  to: string;
  nonce: number;
}

function TranslatorTab({
  onApiResult,
  prefill,
}: {
  onApiResult: (mode: Mode | string | undefined, warns: string[], checksum?: string) => void;
  prefill: TranslatorPrefill | null;
}) {
  const [value, setValue] = useState("42");
  const [fromBase, setFromBase] = useState("10");
  const [toBase, setToBase] = useState("BR-3");
  const [result, setResult] = useState<TranslateResponse | null>(null);
  const [roundTrip, setRoundTrip] = useState<TranslateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Aplicar prefill desde la pestaña Ejemplos
  useEffect(() => {
    if (prefill) {
      setValue(String(prefill.value));
      setFromBase(prefill.from);
      setToBase(prefill.to);
      setResult(null);
      setRoundTrip(null);
      setError(null);
    }
  }, [prefill?.nonce]);

  const doTranslate = async () => {
    setLoading(true);
    setError(null);
    setRoundTrip(null);
    try {
      const params = new URLSearchParams({ value, from: fromBase, to: toBase });
      const r = await fetch(`/api/base-radikal/translate?${params}`);
      let data: TranslateResponse;
      try {
        data = await r.json();
      } catch {
        throw new Error(`HTTP ${r.status} sin JSON válido`);
      }
      setResult(data);
      onApiResult(data.mode, data.warnings || [], undefined);
      if (!data.success) {
        setError(data.error || `HTTP ${r.status}`);
      } else if (data.to?.string && data.decimal !== undefined) {
        // round-trip: traducir el resultado de vuelta al formato origen
        try {
          const rtParams = new URLSearchParams({
            value: data.to.string,
            from: toBase,
            to: fromBase,
          });
          const rt = await fetch(`/api/base-radikal/translate?${rtParams}`);
          let rtData: TranslateResponse;
          try {
            rtData = await rt.json();
          } catch {
            rtData = {
              success: false,
              error: `HTTP ${rt.status} sin JSON válido`,
              kind: "ParseError",
            } as TranslateResponse;
          }
          setRoundTrip(rtData);
          // El round-trip también actualiza el status bar (es la última op real)
          if (rtData.success) {
            onApiResult(rtData.mode, rtData.warnings || [], undefined);
          }
        } catch (rtErr: any) {
          setRoundTrip({
            success: false,
            error: rtErr.message || "Error round-trip",
            kind: "NetworkError",
          } as TranslateResponse);
        }
      }
    } catch (e: any) {
      setError(e.message || String(e));
      onApiResult(undefined, [`network: ${e.message || e}`], undefined);
    } finally {
      setLoading(false);
    }
  };

  const roundTripOk =
    roundTrip?.success &&
    roundTrip.decimal !== undefined &&
    result?.decimal !== undefined &&
    roundTrip.decimal === result.decimal;

  return (
    <div className="p-3 space-y-3" data-testid="tab-translator">
      <div className="grid grid-cols-[1fr_auto_1fr_auto] gap-2 items-end">
        <label className="flex flex-col text-[11px] text-green-300/70">
          <span>FROM</span>
          <select
            value={fromBase}
            onChange={(e) => setFromBase(e.target.value)}
            className="bg-black/60 border border-green-500/30 text-green-300 text-xs p-1 rounded font-mono"
            data-testid="select-from-base"
          >
            {BASES.map((b) => (
              <option key={b.value} value={b.value}>
                {b.label}
              </option>
            ))}
          </select>
        </label>
        <ChevronRight className="text-green-500/50 mb-1" size={16} />
        <label className="flex flex-col text-[11px] text-green-300/70">
          <span>TO</span>
          <select
            value={toBase}
            onChange={(e) => setToBase(e.target.value)}
            className="bg-black/60 border border-green-500/30 text-green-300 text-xs p-1 rounded font-mono"
            data-testid="select-to-base"
          >
            {BASES.map((b) => (
              <option key={b.value} value={b.value}>
                {b.label}
              </option>
            ))}
          </select>
        </label>
        <button
          onClick={() => {
            setFromBase(toBase);
            setToBase(fromBase);
            if (result?.to?.string) setValue(result.to.string);
          }}
          className="px-2 py-1 text-[10px] border border-green-500/30 text-green-300 hover:bg-green-500/10 rounded font-mono"
          title="Intercambiar bases"
          data-testid="button-swap-bases"
        >
          ⇄
        </button>
      </div>

      <label className="flex flex-col text-[11px] text-green-300/70">
        <span>VALOR (en base {fromBase})</span>
        <input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          className="bg-black/60 border border-green-500/30 text-green-300 text-sm p-1.5 rounded font-mono"
          placeholder="Ej: 42, -42, 1TT0, 10.01"
          data-testid="input-translate-value"
          onKeyDown={(e) => e.key === "Enter" && doTranslate()}
        />
      </label>

      <button
        onClick={doTranslate}
        disabled={loading || !value}
        className="w-full py-2 bg-green-700/40 hover:bg-green-700/60 border border-green-500/50 text-green-200 text-xs rounded font-mono disabled:opacity-50 flex items-center justify-center gap-2"
        data-testid="button-translate"
      >
        {loading ? <Loader2 size={14} className="animate-spin" /> : <Atom size={14} />}
        TRADUCIR
      </button>

      {error && (
        <div
          className="border border-red-500/40 bg-red-900/20 p-2 text-xs text-red-300 font-mono rounded flex items-start gap-2"
          data-testid="error-translate"
        >
          <AlertTriangle size={14} className="shrink-0 mt-0.5" />
          <span>
            <strong>{result?.kind || "Error"}:</strong> {error}
          </span>
        </div>
      )}

      {result?.success && (
        <div className="space-y-2 text-xs font-mono" data-testid="result-translate">
          <div className="border border-green-500/30 bg-black/40 p-2 rounded space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-green-300/60">VALOR ORIGINAL</span>
              <ModeBadge mode={result.mode} />
            </div>
            <div className="text-green-200" data-testid="text-original">
              {value}{" "}
              <span className="text-green-500/40">
                (base {result.from?.base})
              </span>
            </div>
            <div className="text-green-300/60 mt-2">DECIMAL CANÓNICO</div>
            <div className="text-cyan-300" data-testid="text-decimal">
              {result.decimal}
            </div>
            <div className="text-green-300/60 mt-2">REPRESENTACIÓN DESTINO</div>
            <div className="text-yellow-300 break-all" data-testid="text-destination">
              {result.to?.string}{" "}
              <span className="text-green-500/40">(base {result.to?.base})</span>
            </div>
            {result.to?.frac_digits && result.to.frac_digits.length > 0 && (
              <div className="text-[10px] text-green-500/50">
                · cifras enteras: {result.to.digits.length} · cifras fraccionarias:{" "}
                {result.to.frac_digits.length}
              </div>
            )}
          </div>

          <div className="border border-cyan-500/30 bg-black/40 p-2 rounded space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <RotateCcw size={12} className="text-cyan-400" />
              <span className="text-cyan-300/70 text-[11px]">
                ROUND-TRIP ({toBase} → {fromBase})
              </span>
              {roundTrip ? (
                roundTripOk ? (
                  <CheckCircle2 size={12} className="text-green-400" />
                ) : (
                  <AlertTriangle size={12} className="text-red-400" />
                )
              ) : (
                <Loader2 size={12} className="animate-spin text-cyan-400" />
              )}
              {roundTrip?.mode && <ModeBadge mode={roundTrip.mode} />}
            </div>
            {roundTrip?.success ? (
              <div
                className={roundTripOk ? "text-green-300" : "text-red-300"}
                data-testid="text-roundtrip"
              >
                {roundTrip.from?.string} → {roundTrip.decimal}{" "}
                {roundTripOk ? "✓ exacto" : "✗ no coincide"}
              </div>
            ) : (
              <div className="text-red-300" data-testid="text-roundtrip-error">
                {roundTrip
                  ? `${roundTrip.kind || "Error"}: ${roundTrip.error}`
                  : "calculando..."}
              </div>
            )}
            {roundTrip?.warnings && roundTrip.warnings.length > 0 && (
              <div className="text-yellow-300/80 text-[10px]">
                ⚠ {roundTrip.warnings.join(" · ")}
              </div>
            )}
          </div>

          {result.warnings && result.warnings.length > 0 && (
            <div className="border border-yellow-500/40 bg-yellow-900/10 p-2 rounded space-y-1">
              <div className="text-yellow-300/70 text-[11px] flex items-center gap-1">
                <AlertTriangle size={12} /> WARNINGS
              </div>
              {result.warnings.map((w, i) => (
                <div key={i} className="text-yellow-200 text-[11px]" data-testid={`warning-${i}`}>
                  · {w}
                </div>
              ))}
            </div>
          )}

          {result.axiom && (
            <div className="text-center text-[10px] text-purple-400/60 italic mt-2">
              {result.axiom}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────
// Tab: Ejemplos
// ─────────────────────────────────────────────────────────────────────
function ExamplesTab({
  onApiResult,
  onRunTranslate,
}: {
  onApiResult: (mode: Mode | string | undefined, warns: string[]) => void;
  onRunTranslate: (value: any, from: string, to: string) => void;
}) {
  const { data, isLoading, error } = useQuery<ExamplesResponse>({
    queryKey: ["base-radikal-examples"],
    queryFn: () => fetch("/api/base-radikal/examples").then((r) => r.json()),
  });

  const [runResult, setRunResult] = useState<{
    label: string;
    payload: TranslateResponse | EncodeResponse;
  } | null>(null);
  const [running, setRunning] = useState<string | null>(null);

  useEffect(() => {
    if (data?.success) onApiResult(data.mode, data.warnings || []);
  }, [data, onApiResult]);

  const safeRun = async (
    label: string,
    fetcher: () => Promise<Response>,
  ) => {
    setRunning(label);
    try {
      const r = await fetcher();
      let payload: any;
      try {
        payload = await r.json();
      } catch {
        payload = {
          success: false,
          error: `HTTP ${r.status} sin JSON válido`,
          kind: "ParseError",
        };
      }
      setRunResult({ label, payload });
      onApiResult(payload.mode, payload.warnings || []);
    } catch (e: any) {
      const payload = {
        success: false,
        error: e.message || String(e),
        kind: "NetworkError",
      };
      setRunResult({ label, payload: payload as any });
      onApiResult(undefined, [`network: ${e.message || e}`]);
    } finally {
      setRunning(null);
    }
  };

  const runTranslate = (label: string, value: any, from: string, to: string) =>
    safeRun(label, () => {
      const params = new URLSearchParams({ value: String(value), from, to });
      return fetch(`/api/base-radikal/translate?${params}`);
    });

  const runEncodeInt = (label: string, value: number, n: number, k: number) =>
    safeRun(label, () =>
      fetch("/api/base-radikal/encode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value, n, k }),
      }),
    );

  const runEncodeText = (label: string, text: string, n: number, k: number) =>
    safeRun(label, () =>
      fetch("/api/base-radikal/encode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, n, k }),
      }),
    );

  if (isLoading) {
    return (
      <div className="p-4 text-center text-green-300/60 text-xs flex items-center justify-center gap-2">
        <Loader2 className="animate-spin" size={14} /> Cargando ejemplos…
      </div>
    );
  }
  if (error || !data?.success) {
    return (
      <div className="p-4 text-red-300 text-xs font-mono">
        Error cargando /api/base-radikal/examples
      </div>
    );
  }
  const ex = data.examples!;

  return (
    <div className="p-3 space-y-3" data-testid="tab-examples">
      <div className="text-[11px] text-green-300/60 italic">
        {ex.axiom} · cada ejemplo dispara el endpoint real de la API
      </div>

      <section>
        <div className="text-[11px] text-green-300/70 mb-1 flex items-center gap-1">
          <Atom size={12} /> TRADUCCIÓN
        </div>
        <div className="space-y-1">
          {ex.translate.map((t) => (
            <div
              key={t.label}
              className="flex items-center gap-2 border border-green-500/20 bg-black/40 p-1.5 rounded"
            >
              <button
                onClick={() => runTranslate(t.label, t.value, t.from, t.to)}
                disabled={running !== null}
                className="text-[10px] px-2 py-0.5 bg-green-700/40 hover:bg-green-700/60 border border-green-500/40 text-green-200 rounded font-mono disabled:opacity-50"
                data-testid={`button-run-translate-${t.label}`}
              >
                {running === t.label ? (
                  <Loader2 size={10} className="animate-spin" />
                ) : (
                  "RUN"
                )}
              </button>
              <button
                onClick={() => onRunTranslate(t.value, t.from, t.to)}
                className="text-[10px] px-2 py-0.5 border border-cyan-500/30 text-cyan-300 hover:bg-cyan-500/10 rounded font-mono"
                title="Cargar en TRADUCTOR"
                data-testid={`button-load-translate-${t.label}`}
              >
                ⇗
              </button>
              <span className="text-[11px] text-green-300 font-mono flex-1 truncate">
                {t.label}
              </span>
            </div>
          ))}
        </div>
      </section>

      <section>
        <div className="text-[11px] text-green-300/70 mb-1 flex items-center gap-1">
          <Network size={12} /> FRAGMENTACIÓN ENTERO (Shamir k-de-n)
        </div>
        <div className="space-y-1">
          {ex.encode_int.map((e) => (
            <div
              key={e.label}
              className="flex items-center gap-2 border border-green-500/20 bg-black/40 p-1.5 rounded"
            >
              <button
                onClick={() => runEncodeInt(e.label, e.value, e.n, e.k)}
                disabled={running !== null}
                className="text-[10px] px-2 py-0.5 bg-green-700/40 hover:bg-green-700/60 border border-green-500/40 text-green-200 rounded font-mono disabled:opacity-50"
                data-testid={`button-run-encint-${e.label}`}
              >
                {running === e.label ? (
                  <Loader2 size={10} className="animate-spin" />
                ) : (
                  "RUN"
                )}
              </button>
              <span className="text-[11px] text-green-300 font-mono flex-1 truncate">
                {e.label}
              </span>
              <span className="text-[10px] text-zinc-500">
                n={e.n} k={e.k}
              </span>
            </div>
          ))}
        </div>
      </section>

      <section>
        <div className="text-[11px] text-green-300/70 mb-1 flex items-center gap-1">
          <Network size={12} /> FRAGMENTACIÓN TEXTO
        </div>
        <div className="space-y-1">
          {ex.encode_text.map((e) => (
            <div
              key={e.label}
              className="flex items-center gap-2 border border-green-500/20 bg-black/40 p-1.5 rounded"
            >
              <button
                onClick={() => runEncodeText(e.label, e.text, e.n, e.k)}
                disabled={running !== null}
                className="text-[10px] px-2 py-0.5 bg-green-700/40 hover:bg-green-700/60 border border-green-500/40 text-green-200 rounded font-mono disabled:opacity-50"
                data-testid={`button-run-enctxt-${e.label}`}
              >
                {running === e.label ? (
                  <Loader2 size={10} className="animate-spin" />
                ) : (
                  "RUN"
                )}
              </button>
              <span className="text-[11px] text-green-300 font-mono flex-1 truncate">
                {e.label}
              </span>
              <span className="text-[10px] text-zinc-500">
                n={e.n} k={e.k}
              </span>
            </div>
          ))}
        </div>
      </section>

      {runResult && (
        <div
          className="border border-cyan-500/30 bg-black/60 p-2 rounded space-y-1 text-[11px] font-mono"
          data-testid="result-example-run"
        >
          <div className="flex items-center justify-between">
            <span className="text-cyan-300">{runResult.label}</span>
            <ModeBadge mode={(runResult.payload as any).mode} />
          </div>
          <pre className="text-green-300 whitespace-pre-wrap break-all max-h-40 overflow-y-auto text-[10px]">
            {JSON.stringify(runResult.payload, null, 2)}
          </pre>
        </div>
      )}

      <details className="text-[10px] text-green-300/70">
        <summary className="cursor-pointer">Documentación de modos</summary>
        <ul className="pl-3 space-y-1 mt-1">
          {Object.entries(ex.modes_doc).map(([k, v]) => (
            <li key={k}>
              <span className="text-yellow-300">{k}:</span> {v}
            </li>
          ))}
        </ul>
      </details>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────
// Tab: Holografía
// ─────────────────────────────────────────────────────────────────────
function HolographyTab({
  onApiResult,
}: {
  onApiResult: (mode: Mode | string | undefined, warns: string[]) => void;
}) {
  const [secret, setSecret] = useState("1729");
  const [n, setN] = useState(7);
  const [k, setK] = useState(4);
  const [encoded, setEncoded] = useState<EncodeResponse | null>(null);
  const [decodeAttempts, setDecodeAttempts] = useState<
    { howMany: number; result: DecodeResponse }[]
  >([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const doEncode = async () => {
    setBusy(true);
    setError(null);
    setDecodeAttempts([]);
    try {
      const r = await fetch("/api/base-radikal/encode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value: parseInt(secret, 10), n, k }),
      });
      let data: EncodeResponse;
      try {
        data = await r.json();
      } catch {
        data = {
          success: false,
          error: `HTTP ${r.status} sin JSON válido`,
          kind: "ParseError",
        } as EncodeResponse;
      }
      setEncoded(data);
      onApiResult(data.mode, data.warnings || []);
      if (!data.success) setError(data.error || "Error encoding");
    } catch (e: any) {
      setError(e.message || String(e));
      onApiResult(undefined, [`network: ${e.message || e}`]);
    } finally {
      setBusy(false);
    }
  };

  const tryDecode = async (howMany: number) => {
    if (!encoded?.fragments) return;
    setBusy(true);
    setError(null);
    try {
      const subset = encoded.fragments.slice(0, howMany);
      const r = await fetch("/api/base-radikal/decode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ fragments: subset }),
      });
      let data: DecodeResponse;
      try {
        data = await r.json();
      } catch {
        data = {
          success: false,
          error: `HTTP ${r.status} sin JSON válido`,
          kind: "ParseError",
        } as DecodeResponse;
      }
      setDecodeAttempts((prev) => [...prev, { howMany, result: data }]);
      onApiResult(data.mode, data.warnings || []);
    } catch (e: any) {
      const data = {
        success: false,
        error: e.message || String(e),
        kind: "NetworkError",
      } as DecodeResponse;
      setDecodeAttempts((prev) => [...prev, { howMany, result: data }]);
      onApiResult(undefined, [`network: ${e.message || e}`]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="p-3 space-y-3" data-testid="tab-holography">
      <div className="text-[10px] text-green-300/60 italic border-l-2 border-purple-500/40 pl-2">
        No es "memoria infinita". Es <strong>fragmentación reconstructiva k-de-n</strong> sobre Shamir/GF(2^127-1).
      </div>

      <div className="grid grid-cols-3 gap-2 items-end">
        <label className="flex flex-col text-[11px] text-green-300/70 col-span-3">
          <span>SECRETO (entero)</span>
          <input
            type="number"
            value={secret}
            onChange={(e) => setSecret(e.target.value)}
            className="bg-black/60 border border-green-500/30 text-green-300 text-sm p-1.5 rounded font-mono"
            data-testid="input-secret"
          />
        </label>
        <label className="flex flex-col text-[11px] text-green-300/70">
          <span>n (total)</span>
          <input
            type="number"
            min={2}
            max={20}
            value={n}
            onChange={(e) => setN(parseInt(e.target.value, 10))}
            className="bg-black/60 border border-green-500/30 text-green-300 text-sm p-1.5 rounded font-mono"
            data-testid="input-n"
          />
        </label>
        <label className="flex flex-col text-[11px] text-green-300/70">
          <span>k (threshold)</span>
          <input
            type="number"
            min={1}
            max={n}
            value={k}
            onChange={(e) => setK(parseInt(e.target.value, 10))}
            className="bg-black/60 border border-green-500/30 text-green-300 text-sm p-1.5 rounded font-mono"
            data-testid="input-k"
          />
        </label>
        <button
          onClick={doEncode}
          disabled={busy || !secret}
          className="bg-green-700/40 hover:bg-green-700/60 border border-green-500/50 text-green-200 text-xs rounded py-1.5 font-mono disabled:opacity-50"
          data-testid="button-encode"
        >
          ENCODE
        </button>
      </div>

      {error && (
        <div className="border border-red-500/40 bg-red-900/20 p-2 text-xs text-red-300 font-mono rounded">
          {error}
        </div>
      )}

      {encoded?.success && encoded.fragments && (
        <div className="space-y-2">
          <div className="text-[11px] text-green-300/70 flex items-center gap-2">
            <Network size={12} /> {encoded.fragments.length} FRAGMENTOS GENERADOS
            <ModeBadge mode={encoded.mode} />
          </div>
          <div className="grid grid-cols-5 gap-1" data-testid="grid-fragments">
            {encoded.fragments.map((f) => (
              <div
                key={f.index}
                className="border border-cyan-500/40 bg-black/40 p-1 rounded text-center"
                title={`share=${f.share}`}
              >
                <div className="text-[9px] text-cyan-300/60">F{f.index}</div>
                <div className="text-[9px] text-cyan-300 font-mono truncate">
                  {f.share.slice(0, 6)}…
                </div>
              </div>
            ))}
          </div>

          <div className="border border-purple-500/30 bg-black/40 p-2 rounded space-y-1.5">
            <div className="text-[11px] text-purple-300">
              SIMULACIÓN DE RECONSTRUCCIÓN
            </div>
            <div className="flex gap-1 flex-wrap">
              <button
                onClick={() => tryDecode(k - 1)}
                disabled={busy || k <= 1}
                className="text-[10px] px-2 py-0.5 border border-red-500/40 text-red-300 hover:bg-red-500/10 rounded font-mono disabled:opacity-30"
                data-testid="button-try-k-minus-1"
              >
                Probar k-1 ({k - 1}) → debe FALLAR
              </button>
              <button
                onClick={() => tryDecode(k)}
                disabled={busy}
                className="text-[10px] px-2 py-0.5 border border-green-500/40 text-green-300 hover:bg-green-500/10 rounded font-mono disabled:opacity-30"
                data-testid="button-try-k"
              >
                Probar k ({k}) → debe RECONSTRUIR
              </button>
              <button
                onClick={() => tryDecode(n)}
                disabled={busy}
                className="text-[10px] px-2 py-0.5 border border-cyan-500/40 text-cyan-300 hover:bg-cyan-500/10 rounded font-mono disabled:opacity-30"
                data-testid="button-try-n"
              >
                Probar n ({n}) → redundante
              </button>
              <button
                onClick={() => setDecodeAttempts([])}
                disabled={busy || decodeAttempts.length === 0}
                className="text-[10px] px-2 py-0.5 border border-zinc-500/40 text-zinc-400 hover:bg-zinc-500/10 rounded font-mono disabled:opacity-30"
                data-testid="button-clear-attempts"
              >
                Limpiar
              </button>
            </div>
            <div className="space-y-1">
              {decodeAttempts.map((a, i) => {
                const ok = a.result.success && a.result.value === secret;
                return (
                  <div
                    key={i}
                    className={`text-[10px] font-mono p-1 rounded border ${
                      ok
                        ? "border-green-500/40 bg-green-900/20 text-green-300"
                        : "border-red-500/40 bg-red-900/20 text-red-300"
                    }`}
                    data-testid={`attempt-${i}`}
                  >
                    <div className="flex items-center gap-1 flex-wrap">
                      <span>
                        {ok ? "✓" : "✗"} {a.howMany} frags →{" "}
                        {a.result.success
                          ? `value=${a.result.value} ${ok ? "(coincide)" : "(NO coincide con " + secret + ")"}`
                          : `${a.result.kind || "Error"}: ${a.result.error}`}
                      </span>
                      {a.result.mode && <ModeBadge mode={a.result.mode} />}
                    </div>
                    {a.result.warnings && a.result.warnings.length > 0 && (
                      <div className="text-yellow-300/80 text-[9px]">
                        ⚠ {a.result.warnings.join(" · ")}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {encoded.scheme && (
            <div className="text-[10px] text-green-500/50 italic">{encoded.scheme}</div>
          )}
        </div>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────
// Tab: Manifiesto
// ─────────────────────────────────────────────────────────────────────
function ManifestTab({
  onApiResult,
}: {
  onApiResult: (mode: Mode | string | undefined, warns: string[]) => void;
}) {
  const { data, isLoading, error } = useQuery<ManifestResponse>({
    queryKey: ["base-radikal-manifest"],
    queryFn: () => fetch("/api/base-radikal/manifest").then((r) => r.json()),
  });

  useEffect(() => {
    if (data?.success) onApiResult(data.mode, data.warnings || []);
  }, [data, onApiResult]);

  if (isLoading) {
    return (
      <div className="p-4 text-center text-green-300/60 text-xs flex items-center justify-center gap-2">
        <Loader2 className="animate-spin" size={14} /> Cargando manifiesto…
      </div>
    );
  }
  if (error || !data?.manifest) {
    return (
      <div className="p-4 text-red-300 text-xs font-mono">
        Error cargando /api/base-radikal/manifest
      </div>
    );
  }
  const m = data.manifest;
  return (
    <div className="p-3 space-y-3 text-xs font-mono" data-testid="tab-manifest">
      {m.axiom ? (
        <div className="text-purple-300 italic text-center text-sm">{m.axiom}</div>
      ) : (
        <div className="text-zinc-500 italic text-center text-[10px]">
          (manifiesto sin campo `axiom` — API no lo expuso)
        </div>
      )}
      {m.triada && (
        <section>
          <div className="text-green-300/70 mb-1">TRÍADA FUNDACIONAL (O, C, E)</div>
          <div className="grid grid-cols-3 gap-1">
            {Object.entries(m.triada).map(([k, v]: [string, any]) => (
              <div
                key={k}
                className="border border-green-500/30 bg-black/40 p-1.5 rounded"
              >
                <div className="text-yellow-300 text-[11px]">{k}</div>
                <div className="text-green-300/70 text-[10px]">
                  {typeof v === "string" ? v : JSON.stringify(v)}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
      {m.bases_primarias && (
        <section>
          <div className="text-green-300/70 mb-1">BASES PRIMARIAS</div>
          {Object.entries(m.bases_primarias).map(([k, v]: [string, any]) => (
            <div
              key={k}
              className="border border-cyan-500/30 bg-black/40 p-1.5 rounded mb-1"
            >
              <div className="text-cyan-300 text-[11px]">{k}</div>
              <pre className="text-green-300/70 text-[10px] whitespace-pre-wrap">
                {typeof v === "string" ? v : JSON.stringify(v, null, 2)}
              </pre>
            </div>
          ))}
        </section>
      )}
      <section
        className="border border-yellow-500/40 bg-yellow-900/10 p-2 rounded space-y-1"
        data-testid="note-2b3b-quarantine"
      >
        <div className="flex items-center gap-1 text-yellow-300 text-[11px]">
          <AlertTriangle size={12} /> NOTA FORENSE — operador "adaptive reversible 2b↔3b" (cuarentena)
        </div>
        <p className="text-yellow-200/80 text-[10px] leading-relaxed">
          Este lab implementa traductores REALES con código y tests:{" "}
          <strong>BR-3</strong> (ternario balanceado) y <strong>BR-φ</strong> (base áurea).
          El operador externo <strong>"adaptive reversible 2b↔3b"</strong> del "laboratorio
          hostil" (LLM) es OTRO linaje y <strong>NO existe aquí</strong>: sin código ni test
          en el repo, métricas autorreportadas sin benchmark reproducible.
        </p>
        <p className="text-yellow-200/60 text-[9px]">
          Estado: cuarentena forense. Detalle: docs/EXTERNAL_DOCS_RECONCILED.md §5
          (EXT-RECON-001). NOT CRYPTOGRAPHICALLY SECURE.
        </p>
      </section>
      <details className="text-[10px] text-green-300/60">
        <summary className="cursor-pointer">Manifiesto crudo (JSON)</summary>
        <pre className="whitespace-pre-wrap break-all max-h-60 overflow-y-auto bg-black/40 p-2 rounded mt-1">
          {JSON.stringify(m, null, 2)}
        </pre>
      </details>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────
// Main: Base Radikal Lab
// ─────────────────────────────────────────────────────────────────────
type TabId = "translator" | "examples" | "holography" | "manifest";

export default function BaseRadikalLab() {
  const [tab, setTab] = useState<TabId>("translator");
  const [apiOnline, setApiOnline] = useState(true);
  const [lastMode, setLastMode] = useState<Mode | string | undefined>();
  const [lastWarnings, setLastWarnings] = useState<string[]>([]);
  const [translatorPrefill, setTranslatorPrefill] = useState<{
    value: any;
    from: string;
    to: string;
    nonce: number;
  } | null>(null);

  // Health check ligero
  useEffect(() => {
    let alive = true;
    const ping = async () => {
      try {
        const r = await fetch("/api/base-radikal/manifest");
        if (alive) setApiOnline(r.ok);
      } catch {
        if (alive) setApiOnline(false);
      }
    };
    ping();
    const id = setInterval(ping, 15000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const onApiResult = (
    mode: Mode | string | undefined,
    warns: string[],
    _checksum?: string,
  ) => {
    setLastMode(mode);
    setLastWarnings(warns);
  };

  const tabs: { id: TabId; label: string; icon: any }[] = useMemo(
    () => [
      { id: "translator", label: "TRADUCTOR", icon: Atom },
      { id: "examples", label: "EJEMPLOS", icon: FlaskConical },
      { id: "holography", label: "HOLOGRAFÍA", icon: Network },
      { id: "manifest", label: "MANIFIESTO", icon: BookOpen },
    ],
    [],
  );

  return (
    <div
      className="h-full flex flex-col bg-black/80 text-green-300 font-mono"
      data-testid="window-base-radikal-lab"
    >
      <StatusBar
        apiOnline={apiOnline}
        lastMode={lastMode}
        lastWarnings={lastWarnings}
      />
      <div className="flex border-b border-green-500/30 bg-black/60">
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
              data-testid={`tab-${t.id}`}
            >
              <Icon size={12} /> {t.label}
            </button>
          );
        })}
      </div>
      <div className="flex-1 overflow-y-auto">
        {tab === "translator" && (
          <TranslatorTab
            onApiResult={onApiResult}
            prefill={translatorPrefill}
          />
        )}
        {tab === "examples" && (
          <ExamplesTab
            onApiResult={onApiResult}
            onRunTranslate={(value, from, to) => {
              setTranslatorPrefill({
                value,
                from,
                to,
                nonce: Date.now(),
              });
              setTab("translator");
            }}
          />
        )}
        {tab === "holography" && <HolographyTab onApiResult={onApiResult} />}
        {tab === "manifest" && <ManifestTab onApiResult={onApiResult} />}
      </div>
    </div>
  );
}
