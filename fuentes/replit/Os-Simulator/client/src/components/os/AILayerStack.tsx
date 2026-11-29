import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Brain, Zap, ChevronRight, Activity, Play, RotateCcw } from "lucide-react";

interface AILevelInfo {
  level: number;
  name: string;
  description: string;
  color: string;
  icon: string;
  capabilities: string[];
  quadrant: string | null;
  model_id: string | null;
}

interface LayerActivity {
  active: boolean;
  last_invoke: number;
  invoke_count: number;
  last_response: string;
}

interface LayerData {
  layer_id: number;
  layer_name: string;
  layer_role: string;
  ai_level: number;
  quadrant_color: string;
  ternary_polarity: number;
  active: boolean;
  agent_name: string;
  ai: AILevelInfo;
  activity: LayerActivity;
}

interface LayerMap {
  [key: string]: LayerData;
}

interface SystemStatus {
  layer_map: LayerMap;
  consciousness_score: number;
  active_layers: string[];
  total_invocations: number;
  principle: string;
}

const LAYER_ORDER = ["L7", "L6", "L5", "L4", "L3", "L2", "L1", "L0"];

const POLARITY_SYMBOL: Record<number, string> = {
  [-1]: "-1",
  [0]: "0",
  [1]: "+1",
};

export default function AILayerStack() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [selectedLayer, setSelectedLayer] = useState<string | null>(null);
  const [invokePrompt, setInvokePrompt] = useState("");
  const [invokeResult, setInvokeResult] = useState<any>(null);
  const [invoking, setInvoking] = useState(false);
  const [cascading, setCascading] = useState(false);
  const [cascadeResult, setCascadeResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [pulsingLayers, setPulsingLayers] = useState<Set<string>>(new Set());

  const fetchStatus = useCallback(async () => {
    try {
      const r = await fetch("/api/ai-layers/status");
      const d = await r.json();
      if (d.success) setStatus(d);
    } catch (e) {
      setError("Backend no disponible");
    }
  }, []);

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 3000);
    return () => clearInterval(interval);
  }, [fetchStatus]);

  const invokeLayer = async (layerKey: string) => {
    if (!invokePrompt.trim() && !layerKey) return;
    setInvoking(true);
    setInvokeResult(null);
    setPulsingLayers(prev => new Set([...prev, layerKey]));
    try {
      const r = await fetch(`/api/ai-layers/${layerKey}/invoke`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt: invokePrompt || `Estado actual de ${layerKey}`, context: {} }),
      });
      const d = await r.json();
      setInvokeResult(d);
      setTimeout(() => {
        setPulsingLayers(prev => { const s = new Set(prev); s.delete(layerKey); return s; });
        fetchStatus();
      }, 2000);
    } catch (e) {
      setError("Error al invocar agente");
    } finally {
      setInvoking(false);
    }
  };

  const runCascade = async () => {
    setCascading(true);
    setCascadeResult(null);
    setInvokeResult(null);
    try {
      const r = await fetch("/api/ai-layers/cascade", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: invokePrompt || "¿Cuál es el estado actual del metakernel?",
          layers: ["L1", "L3", "L4", "L7"],
        }),
      });
      const d = await r.json();
      setCascadeResult(d);
      fetchStatus();
    } catch (e) {
      setError("Error en cascada");
    } finally {
      setCascading(false);
    }
  };

  const resetActivity = async () => {
    await fetch("/api/ai-layers/reset-activity", { method: "POST" });
    fetchStatus();
    setInvokeResult(null);
    setCascadeResult(null);
  };

  if (!status) {
    return (
      <div className="h-full flex items-center justify-center bg-black">
        <div className="text-green-400 font-mono text-sm animate-pulse">
          [AI-LAYER-REGISTRY] Inicializando binding L0-L7...
        </div>
      </div>
    );
  }

  const consciousnessColor =
    status.consciousness_score > 0.7 ? "#00ff88" :
    status.consciousness_score > 0.4 ? "#f59e0b" : "#6b7280";

  return (
    <div className="h-full flex flex-col bg-black text-green-400 font-mono overflow-hidden select-none">
      {/* Header */}
      <div className="px-3 py-2 border-b border-green-900/40 flex items-center justify-between flex-shrink-0">
        <div className="flex items-center gap-2">
          <Brain size={14} className="text-green-400" />
          <span className="text-[11px] text-green-300 font-bold tracking-widest">
            AI·LAYER·BINDING v1.0
          </span>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-[10px]" style={{ color: consciousnessColor }}>
            Ψ {(status.consciousness_score * 100).toFixed(0)}%
          </span>
          <span className="text-zinc-600 text-[9px]">
            {status.total_invocations} inv
          </span>
          <button onClick={resetActivity} className="text-zinc-600 hover:text-zinc-400 transition-colors">
            <RotateCcw size={11} />
          </button>
        </div>
      </div>

      {/* Consciousness bar */}
      <div className="px-3 pt-2 pb-1 flex-shrink-0">
        <div className="flex items-center gap-2 mb-1">
          <span className="text-[9px] text-zinc-500">CONSCIENCIA SISTÉMICA</span>
          <span className="text-[9px]" style={{ color: consciousnessColor }}>
            {status.principle}
          </span>
        </div>
        <div className="w-full h-1 bg-zinc-900 rounded-full overflow-hidden">
          <motion.div
            className="h-full rounded-full"
            style={{ backgroundColor: consciousnessColor }}
            animate={{ width: `${status.consciousness_score * 100}%` }}
            transition={{ duration: 0.8 }}
          />
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden gap-2 px-2 pb-2 pt-1">
        {/* Stack de capas */}
        <div className="flex flex-col gap-1 flex-shrink-0 w-52 overflow-y-auto">
          {LAYER_ORDER.map((lk) => {
            const layer = status.layer_map[lk];
            if (!layer) return null;
            const isSelected = selectedLayer === lk;
            const isPulsing = pulsingLayers.has(lk);
            const isActive = layer.activity.active;

            return (
              <motion.button
                key={lk}
                onClick={() => setSelectedLayer(isSelected ? null : lk)}
                className={`text-left px-2 py-1.5 rounded border transition-all ${
                  isSelected
                    ? "border-green-400/60 bg-green-900/10"
                    : "border-zinc-800 hover:border-zinc-600 bg-black"
                }`}
                animate={isPulsing ? { opacity: [1, 0.4, 1] } : {}}
                transition={{ duration: 0.4, repeat: isPulsing ? Infinity : 0 }}
              >
                <div className="flex items-center gap-1.5 mb-0.5">
                  {/* Layer ID badge */}
                  <span
                    className="text-[9px] font-bold px-1 rounded"
                    style={{ backgroundColor: layer.ai.color + "22", color: layer.ai.color }}
                  >
                    {lk}
                  </span>
                  <span className="text-[9px] text-zinc-300 font-bold">{layer.layer_name}</span>
                  <span className="ml-auto text-[11px]">{layer.ai.icon}</span>
                </div>
                <div className="flex items-center justify-between gap-1">
                  <span
                    className="text-[8px] px-1 rounded-sm font-medium"
                    style={{ color: layer.ai.color, borderColor: layer.ai.color + "44", border: "1px solid" }}
                  >
                    L{layer.ai.level}·{layer.ai.name}
                  </span>
                  <div className="flex items-center gap-1">
                    {isActive && (
                      <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
                    )}
                    <span className="text-[8px] text-zinc-600">
                      {POLARITY_SYMBOL[layer.ternary_polarity] ?? "0"}
                    </span>
                    {layer.activity.invoke_count > 0 && (
                      <span className="text-[8px] text-zinc-500">
                        ×{layer.activity.invoke_count}
                      </span>
                    )}
                  </div>
                </div>
              </motion.button>
            );
          })}
        </div>

        {/* Panel derecho */}
        <div className="flex-1 flex flex-col gap-2 overflow-hidden min-w-0">
          {/* Prompt input */}
          <div className="flex-shrink-0">
            <textarea
              value={invokePrompt}
              onChange={e => setInvokePrompt(e.target.value)}
              placeholder="Prompt para invocar el agente de la capa..."
              className="w-full bg-zinc-950 border border-zinc-800 text-green-300 text-[10px] rounded px-2 py-1.5 resize-none outline-none focus:border-green-700 placeholder-zinc-700 font-mono"
              rows={2}
              data-testid="input-layer-prompt"
            />
            <div className="flex gap-1 mt-1">
              {selectedLayer && (
                <button
                  onClick={() => invokeLayer(selectedLayer)}
                  disabled={invoking}
                  className="flex items-center gap-1 px-2 py-1 bg-green-900/30 hover:bg-green-900/60 border border-green-700/50 rounded text-[10px] text-green-300 transition-all disabled:opacity-40"
                  data-testid="button-invoke-layer"
                >
                  <Play size={9} />
                  Invocar {selectedLayer}
                  {invoking && <span className="animate-spin">◌</span>}
                </button>
              )}
              <button
                onClick={runCascade}
                disabled={cascading}
                className="flex items-center gap-1 px-2 py-1 bg-purple-900/30 hover:bg-purple-900/60 border border-purple-700/50 rounded text-[10px] text-purple-300 transition-all disabled:opacity-40"
                data-testid="button-cascade"
              >
                <Zap size={9} />
                Cascada L1→L7
                {cascading && <span className="animate-spin">◌</span>}
              </button>
            </div>
          </div>

          {/* Detalle de capa seleccionada */}
          <AnimatePresence mode="wait">
            {selectedLayer && status.layer_map[selectedLayer] && (
              <motion.div
                key={selectedLayer}
                initial={{ opacity: 0, y: -8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                className="flex-shrink-0 border border-zinc-800 rounded p-2 bg-zinc-950"
              >
                {(() => {
                  const layer = status.layer_map[selectedLayer];
                  return (
                    <>
                      <div className="flex items-center gap-2 mb-1.5">
                        <span className="text-base">{layer.ai.icon}</span>
                        <div>
                          <div className="text-[11px] font-bold" style={{ color: layer.ai.color }}>
                            {selectedLayer}:{layer.layer_name} — {layer.agent_name}
                          </div>
                          <div className="text-[9px] text-zinc-500">{layer.layer_role}</div>
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-x-3 gap-y-0.5 mb-1.5">
                        <div className="text-[9px] text-zinc-500">Nivel IA</div>
                        <div className="text-[9px]" style={{ color: layer.ai.color }}>
                          {layer.ai.level} · {layer.ai.name}
                        </div>
                        <div className="text-[9px] text-zinc-500">Cuadrante</div>
                        <div className="text-[9px] text-zinc-300">{layer.ai.quadrant ?? "—"}</div>
                        <div className="text-[9px] text-zinc-500">Modelo</div>
                        <div className="text-[9px] text-zinc-300">{layer.ai.model_id ?? "ninguno"}</div>
                        <div className="text-[9px] text-zinc-500">Polaridad</div>
                        <div className="text-[9px] text-zinc-300">
                          {POLARITY_SYMBOL[layer.ternary_polarity]}
                        </div>
                      </div>
                      <div className="flex flex-wrap gap-1">
                        {layer.ai.capabilities.map(cap => (
                          <span
                            key={cap}
                            className="text-[8px] px-1 py-0.5 rounded-sm"
                            style={{ backgroundColor: layer.ai.color + "18", color: layer.ai.color }}
                          >
                            {cap}
                          </span>
                        ))}
                      </div>
                      {layer.activity.last_response && (
                        <div className="mt-1.5 text-[8px] text-zinc-500 border-t border-zinc-800 pt-1 line-clamp-2">
                          "{layer.activity.last_response}"
                        </div>
                      )}
                    </>
                  );
                })()}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Resultado de invocación */}
          <AnimatePresence>
            {invokeResult && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex-1 overflow-y-auto border border-zinc-800 rounded p-2 bg-zinc-950 min-h-0"
                data-testid="text-invoke-result"
              >
                <div className="flex items-center gap-2 mb-1">
                  <Activity size={10} className="text-green-400" />
                  <span className="text-[9px] text-green-400 font-bold">RESPUESTA DEL AGENTE</span>
                  <span className="text-[9px] text-zinc-600 ml-auto">{invokeResult.latency_ms}ms</span>
                </div>
                <div
                  className="text-[9px] rounded p-1.5 mb-1"
                  style={{
                    backgroundColor: (invokeResult.ai_level !== undefined
                      ? status.layer_map[invokeResult.layer]?.ai.color : "#00ff88") + "12"
                  }}
                >
                  <span className="font-bold" style={{
                    color: status.layer_map[invokeResult.layer]?.ai.color ?? "#00ff88"
                  }}>
                    [{invokeResult.layer}·{invokeResult.agent_name}]
                  </span>
                  <span className="text-zinc-300 ml-1 break-words whitespace-pre-wrap">
                    {invokeResult.response}
                  </span>
                </div>
              </motion.div>
            )}

            {cascadeResult && !invokeResult && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex-1 overflow-y-auto border border-purple-900/40 rounded p-2 bg-zinc-950 min-h-0"
                data-testid="text-cascade-result"
              >
                <div className="flex items-center gap-2 mb-1.5">
                  <Zap size={10} className="text-purple-400" />
                  <span className="text-[9px] text-purple-400 font-bold">CASCADA ONTOLÓGICA</span>
                  <span className="text-[9px] text-zinc-600 ml-auto">
                    {cascadeResult.layers_processed} capas
                  </span>
                </div>
                <div className="flex flex-col gap-1">
                  {cascadeResult.cascade_results?.map((r: any, i: number) => (
                    <div key={i} className="flex gap-1.5 items-start">
                      <ChevronRight size={8} className="text-purple-600 mt-0.5 flex-shrink-0" />
                      <div>
                        <span className="text-[8px] font-bold text-purple-300">
                          {r.layer}·{r.ai_name}
                        </span>
                        <span className="text-[8px] text-zinc-500 ml-1 break-words">
                          {r.response}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {error && (
            <div className="text-[9px] text-red-400 border border-red-900/40 rounded px-2 py-1">
              {error}
            </div>
          )}

          {/* Footer stats */}
          <div className="flex-shrink-0 border-t border-zinc-900 pt-1 flex gap-3 flex-wrap">
            {LAYER_ORDER.slice(0, 4).map(lk => {
              const layer = status.layer_map[lk];
              if (!layer) return null;
              return (
                <div key={lk} className="flex items-center gap-1">
                  <span
                    className="w-1.5 h-1.5 rounded-full"
                    style={{ backgroundColor: layer.ai.color, opacity: layer.activity.active ? 1 : 0.3 }}
                  />
                  <span className="text-[8px] text-zinc-600">{lk}</span>
                </div>
              );
            })}
            <span className="text-[8px] text-zinc-700 ml-auto">binding·L0→L7·AI</span>
          </div>
        </div>
      </div>
    </div>
  );
}
