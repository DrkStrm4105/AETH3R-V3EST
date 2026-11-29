import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Package, Plus, Sparkles, AlertTriangle, CheckCircle2, Gem } from "lucide-react";
import { tokensFor, OS_ICON_SIZE, OS_TEXT_SIZE } from "@/lib/os-tokens";

// FractalInventory representa MEMORIA / IDENTIDAD AKÁSHICA del wallet → cuadrante BIOETIKO.
// La paleta interna del listado mantiene su carácter ámbar (intencional: items vivos),
// pero el chrome de la ventana (header/footer) se alinea al token bioetiko (purple).
const T = tokensFor("bioetiko");

interface InventoryItem {
  item_id: string;
  name: string;
  category: string;
  value_air?: number;
  frequencies?: number[];
  metadata?: Record<string, any>;
  crystallized?: boolean;
  mantra?: string;
  akashic_hash?: string;
  created_at?: string;
}

interface InventoryResponse {
  success: boolean;
  items: InventoryItem[];
  count: number;
}

const CATEGORY_PRESETS = [
  "general",
  "knowledge",
  "memory",
  "tool",
  "instrument",
  "patent",
  "ritual",
  "covenant",
];

const FREQ_PRESETS: { label: string; freqs: number[] }[] = [
  { label: "432 + 528", freqs: [432.0, 528.0] },
  { label: "Solfeggio", freqs: [396.0, 528.0, 741.0] },
  { label: "Schumann", freqs: [7.83, 14.3, 20.8] },
  { label: "Custom (440)", freqs: [440.0] },
];

export default function FractalInventory() {
  const qc = useQueryClient();
  const [selectedItem, setSelectedItem] = useState<string>("");
  const [showAdd, setShowAdd] = useState(false);
  const [feedback, setFeedback] = useState<{ kind: "ok" | "err"; msg: string } | null>(null);

  const [newName, setNewName] = useState("");
  const [newCategory, setNewCategory] = useState("general");
  const [newValue, setNewValue] = useState("1");
  const [newFreqLabel, setNewFreqLabel] = useState(FREQ_PRESETS[0].label);

  const { data: inv, isLoading } = useQuery<InventoryResponse>({
    queryKey: ["wallet-inventory"],
    queryFn: () => fetch("/api/wallet/inventory").then(r => r.json()),
    refetchInterval: 10000,
  });

  const showFeedback = (kind: "ok" | "err", msg: string) => {
    setFeedback({ kind, msg });
    setTimeout(() => setFeedback(null), 4500);
  };

  const addMut = useMutation({
    mutationFn: async (payload: { name: string; category: string; value: number; frequencies: number[] }) => {
      const r = await fetch("/api/wallet/inventory/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: payload.name,
          category: payload.category,
          value_air: payload.value,
          frequencies: payload.frequencies,
          metadata: {},
        }),
      });
      const data = await r.json();
      if (!r.ok || data.success === false) {
        throw new Error(data.error || `HTTP ${r.status}`);
      }
      return data;
    },
    onSuccess: () => {
      showFeedback("ok", `Item añadido: ${newName}`);
      setNewName("");
      setNewValue("1");
      setShowAdd(false);
      qc.invalidateQueries({ queryKey: ["wallet-inventory"] });
    },
    onError: (e: Error) => showFeedback("err", e.message),
  });

  const crystMut = useMutation({
    mutationFn: async (item_id: string) => {
      const r = await fetch("/api/wallet/inventory/crystallize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id }),
      });
      const data = await r.json();
      if (!r.ok || data.success === false) {
        throw new Error(data.error || `HTTP ${r.status}`);
      }
      return data;
    },
    onSuccess: () => {
      showFeedback("ok", "Item cristalizado en memoria Akáshica");
      qc.invalidateQueries({ queryKey: ["wallet-inventory"] });
    },
    onError: (e: Error) => showFeedback("err", e.message),
  });

  const items = inv?.items || [];
  const totalValue = items.reduce((sum, i) => sum + (i.value_air || 0), 0);
  const crystCount = items.filter(i => i.crystallized).length;

  const submitAdd = () => {
    const preset = FREQ_PRESETS.find(p => p.label === newFreqLabel) || FREQ_PRESETS[0];
    const v = parseFloat(newValue);
    if (!newName.trim()) {
      showFeedback("err", "Nombre requerido");
      return;
    }
    if (isNaN(v) || v < 0) {
      showFeedback("err", "Valor numérico requerido");
      return;
    }
    addMut.mutate({
      name: newName.trim(),
      category: newCategory,
      value: v,
      frequencies: preset.freqs,
    });
  };

  return (
    <div className="h-full flex flex-col bg-black/95 text-yellow-200 font-mono text-[11px] overflow-hidden" data-testid="fractal-inventory">
      {/* Header — chrome bioetiko (purple), contenido interno mantiene ámbar */}
      <div className={`flex items-center justify-between px-2 py-1 border-b ${T.borderAccent} ${T.bgSubtle}`}>
        <div className="flex items-center gap-2">
          <Package size={OS_ICON_SIZE.title} className={T.iconClass} />
          <span className={`${T.textAccent} font-bold`}>FRACTAL·INVENTORY</span>
          <span className={`${OS_TEXT_SIZE.data} text-zinc-500`}>{T.label} · L6</span>
        </div>
        <div className="flex gap-3 text-[10px]">
          <span className="text-yellow-500">N:<span className="text-yellow-200" data-testid="text-inventory-count">{inv?.count || 0}</span></span>
          <span className="text-yellow-500">Æ:<span className="text-amber-300" data-testid="text-inventory-value">{totalValue.toFixed(2)}</span></span>
          <span className="text-yellow-500">◇:<span className="text-cyan-300" data-testid="text-inventory-cryst">{crystCount}</span></span>
        </div>
      </div>

      {/* Toolbar */}
      <div className="flex items-center gap-2 px-2 py-1 border-b border-yellow-700/30 bg-black/50">
        <button
          onClick={() => setShowAdd(!showAdd)}
          data-testid="button-toggle-add"
          className={`flex items-center gap-1 px-2 py-1 text-[10px] rounded border ${
            showAdd
              ? "bg-yellow-900/40 border-yellow-400 text-yellow-100"
              : "bg-black border-yellow-700/50 text-yellow-300 hover:bg-yellow-900/20"
          }`}
        >
          <Plus size={11} />
          {showAdd ? "Cerrar" : "Añadir item"}
        </button>
        <div className="flex-1" />
        <span className="text-yellow-600 text-[9px]">Phonemic indexing · Akashic crystals</span>
      </div>

      {/* Feedback */}
      {feedback && (
        <div
          data-testid="status-feedback"
          className={`flex items-center gap-2 px-2 py-1 text-[10px] border-b ${
            feedback.kind === "ok"
              ? "bg-yellow-900/30 text-yellow-200 border-yellow-500/40"
              : "bg-red-900/30 text-red-200 border-red-500/40"
          }`}
        >
          {feedback.kind === "ok" ? <CheckCircle2 size={11} /> : <AlertTriangle size={11} />}
          <span>{feedback.msg}</span>
        </div>
      )}

      {/* Add form */}
      {showAdd && (
        <div className="p-2 border-b border-yellow-700/30 bg-yellow-900/5 space-y-2">
          <div>
            <label className="text-yellow-500 text-[9px]">Nombre</label>
            <input
              type="text"
              value={newName}
              onChange={e => setNewName(e.target.value)}
              placeholder="Ej. Cristal de memoria θ-7"
              data-testid="input-new-name"
              className="w-full bg-black border border-yellow-700/50 text-yellow-200 text-[11px] px-2 py-1 rounded mt-0.5"
            />
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="text-yellow-500 text-[9px]">Categoría</label>
              <select
                value={newCategory}
                onChange={e => setNewCategory(e.target.value)}
                data-testid="select-new-category"
                className="w-full bg-black border border-yellow-700/50 text-yellow-200 text-[11px] px-2 py-1 rounded mt-0.5"
              >
                {CATEGORY_PRESETS.map(c => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-yellow-500 text-[9px]">Valor Æ</label>
              <input
                type="number"
                value={newValue}
                onChange={e => setNewValue(e.target.value)}
                min="0"
                step="0.1"
                data-testid="input-new-value"
                className="w-full bg-black border border-yellow-700/50 text-yellow-200 text-[11px] px-2 py-1 rounded mt-0.5"
              />
            </div>
          </div>
          <div>
            <label className="text-yellow-500 text-[9px]">Frecuencias resonantes</label>
            <div className="flex gap-1 mt-0.5 flex-wrap">
              {FREQ_PRESETS.map(p => (
                <button
                  key={p.label}
                  onClick={() => setNewFreqLabel(p.label)}
                  data-testid={`button-freq-${p.label}`}
                  className={`px-2 py-0.5 text-[9px] border rounded ${
                    newFreqLabel === p.label
                      ? "bg-yellow-900/40 border-yellow-400 text-yellow-100"
                      : "bg-black border-yellow-700/40 text-yellow-500 hover:border-yellow-500"
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>
          <button
            onClick={submitAdd}
            disabled={addMut.isPending}
            data-testid="button-submit-add"
            className="w-full px-3 py-1.5 bg-yellow-700/40 border border-yellow-400 text-yellow-100 text-[11px] rounded hover:bg-yellow-700/60 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {addMut.isPending ? "Añadiendo…" : "Añadir al inventario"}
          </button>
        </div>
      )}

      {/* Items list */}
      <div className="flex-1 overflow-auto p-2 space-y-1">
        {isLoading && <div className="text-yellow-600 italic">Cargando…</div>}

        {!isLoading && items.length === 0 && (
          <div className="text-center text-gray-500 italic py-8">
            Inventario vacío. Pulsa "Añadir item" para crear el primero.
          </div>
        )}

        {items.map(item => {
          const isSelected = selectedItem === item.item_id;
          return (
            <div
              key={item.item_id}
              onClick={() => setSelectedItem(isSelected ? "" : item.item_id)}
              data-testid={`row-item-${item.item_id}`}
              className={`p-1.5 border rounded cursor-pointer transition ${
                isSelected
                  ? "border-yellow-400 bg-yellow-900/30"
                  : item.crystallized
                  ? "border-cyan-700/50 bg-cyan-900/10 hover:bg-cyan-900/20"
                  : "border-yellow-700/30 bg-black/40 hover:border-yellow-500/60 hover:bg-yellow-900/10"
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 min-w-0">
                  {item.crystallized && <Gem size={10} className="text-cyan-400" />}
                  <span className="font-bold text-yellow-200" data-testid={`text-item-name-${item.item_id}`}>{item.name}</span>
                  <span className="text-yellow-600 text-[9px]">{item.category}</span>
                </div>
                <div className="flex items-center gap-2 text-[10px]">
                  <span className="text-amber-300">Æ{(item.value_air || 0).toFixed(2)}</span>
                </div>
              </div>
              {isSelected && (
                <div className="mt-2 pt-2 border-t border-yellow-700/30 space-y-1 text-[9px]">
                  <div className="text-yellow-500">ID: <span className="text-yellow-200 font-mono">{item.item_id}</span></div>
                  {item.mantra && (
                    <div className="text-yellow-500">Mantra: <span className="text-yellow-200 font-mono">{item.mantra}</span></div>
                  )}
                  {item.frequencies && item.frequencies.length > 0 && (
                    <div className="text-yellow-500">Freq: <span className="text-pink-300">{item.frequencies.map(f => f.toFixed(1)).join(" · ")} Hz</span></div>
                  )}
                  {item.akashic_hash && (
                    <div className="text-yellow-500">Akashic: <span className="text-cyan-300 font-mono break-all">{item.akashic_hash.slice(0, 24)}…</span></div>
                  )}
                  {item.crystallized ? (
                    <div className="text-cyan-400 flex items-center gap-1 mt-1">
                      <Gem size={10} /> Cristalizado en memoria Akáshica
                    </div>
                  ) : (
                    <button
                      onClick={(e) => { e.stopPropagation(); crystMut.mutate(item.item_id); }}
                      disabled={crystMut.isPending}
                      data-testid={`button-crystallize-${item.item_id}`}
                      className="mt-1 px-2 py-0.5 bg-cyan-900/40 border border-cyan-500/40 text-cyan-200 text-[9px] rounded hover:bg-cyan-900/60 disabled:opacity-40 flex items-center gap-1"
                    >
                      <Sparkles size={9} />
                      {crystMut.isPending ? "Cristalizando…" : "Cristalizar"}
                    </button>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Footer — chrome bioetiko */}
      <div className={`border-t ${T.borderSubtle} px-2 py-1 bg-black/60 text-[9px] ${T.textAccent} flex justify-between opacity-80`}>
        <span>FractalWallet · HLC v0.4</span>
        <span>{items.length} items · {crystCount} cristalizados</span>
      </div>
    </div>
  );
}
