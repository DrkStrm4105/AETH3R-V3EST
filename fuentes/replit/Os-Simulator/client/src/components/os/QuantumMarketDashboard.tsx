import { useState, useMemo } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Atom, FileSignature, Handshake, Repeat, History, AlertTriangle, CheckCircle2 } from "lucide-react";

interface QMAsset {
  id: string;
  name: string;
  category: string;
  description: string;
  future_description: string;
  market_value_usd: number;
  projected_value_usd: number;
  intrinsic_value_usd: number;
  development_pct: number | string;
  development_stage: string;
  registered_offices: string[];
  patent_status: string;
  licenses_sold: number;
  royalty_rate: number;
  hash_signature?: string;
  utility?: string;
  version?: string;
  complexity?: string;
}

interface CatalogResponse {
  success: boolean;
  assets: QMAsset[];
  total_assets: number;
  total_portfolio_value_usd: number;
  total_projected_value_usd: number;
  potential_growth: string;
}

interface SummaryResponse {
  success?: boolean;
  total_assets: number;
  total_portfolio_value_usd: number;
  total_projected_value_usd: number;
  potential_growth: string;
  average_development_stage: string;
  patent_offices_available: string[];
  top_5_by_projected_value?: Array<{
    name: string;
    current_usd: number;
    projected_usd: number;
    dev_stage: string;
  }>;
}

interface PatentRegistration {
  asset_id: string;
  office: string;
  application_number: string;
  registration_fee: number;
  annual_maintenance?: number;
  currency: string;
  status: string;
  timestamp: number;
}

interface LicenseRecord {
  asset_id: string;
  asset_name: string;
  buyer: string;
  license_id?: string;
  license_type: string;
  license_fee_usd: number;
  royalty_rate: number;
  rights_retained?: string;
  terms?: string;
  timestamp: number;
}

interface ExchangeRecord {
  our_asset_id: string;
  our_asset_name: string;
  their_technology: string;
  their_value_usd: number;
  our_value_usd: number;
  value_differential: number;
  counterparty: string;
  timestamp: number;
}

interface RegistrationsResponse {
  success: boolean;
  patent_registrations: PatentRegistration[];
  external_licenses: LicenseRecord[];
  technology_exchanges: ExchangeRecord[];
  total_patents_filed: number;
  total_licenses_sold: number;
  total_exchanges: number;
}

interface OfficeInfo {
  success: boolean;
  office: string;
  base_registration_fee: number;
  annual_maintenance_fee: number;
  estimated_10yr_cost: number;
  currency: string;
}

type DashTab = "catalog" | "register" | "license" | "exchange" | "history";

const PATENT_OFFICES = ["IPI", "USPTO", "EPO", "WIPO", "OEPM", "JPO", "CNIPA"];

const CATEGORY_COLORS: Record<string, string> = {
  ARTIFICIAL_INTELLIGENCE: "text-cyan-400",
  AUDIO_LINGUISTICS: "text-pink-400",
  AUDIO_SYNTHESIS: "text-pink-400",
  AUTONOMOUS_TRADING: "text-amber-400",
  BIOMETRIC_SECURITY: "text-red-400",
  CRYPTOGRAPHIC_LOGIC: "text-purple-400",
  DATA_SOVEREIGNTY: "text-green-400",
  DECENTRALIZED_FINANCE: "text-yellow-400",
  ETHICAL_AI: "text-emerald-400",
  FRACTAL_ECONOMY: "text-orange-400",
  HARDWARE_FAULT_TOLERANCE: "text-blue-400",
  HOLOGRAPHIC_STORAGE: "text-violet-400",
  ONTOLOGICAL_OS: "text-fuchsia-400",
  QUANTUM_COMPUTING: "text-cyan-400",
  SOVEREIGNTY_PROTOCOL: "text-green-400",
  TEMPORAL_SYNCHRONIZATION: "text-indigo-400",
  TERNARY_LOGIC: "text-purple-400",
};

function fmtUSD(n: number | undefined): string {
  if (n === undefined || n === null) return "$0";
  if (n >= 1e9) return `$${(n / 1e9).toFixed(2)}B`;
  if (n >= 1e6) return `$${(n / 1e6).toFixed(2)}M`;
  if (n >= 1e3) return `$${(n / 1e3).toFixed(1)}K`;
  return `$${n.toFixed(0)}`;
}

function devPctNumber(v: number | string): number {
  if (typeof v === "number") return v;
  const m = String(v).match(/[\d.]+/);
  return m ? parseFloat(m[0]) : 0;
}

export default function QuantumMarketDashboard() {
  const qc = useQueryClient();
  const [activeTab, setActiveTab] = useState<DashTab>("catalog");
  const [filterCategory, setFilterCategory] = useState<string>("ALL");
  const [filterOffice, setFilterOffice] = useState<string>("ALL");
  const [selectedAsset, setSelectedAsset] = useState<string>("");
  const [feedback, setFeedback] = useState<{ kind: "ok" | "err"; msg: string } | null>(null);

  const [regOffice, setRegOffice] = useState<string>("WIPO");
  const [licBuyer, setLicBuyer] = useState<string>("");
  const [licType, setLicType] = useState<"NONEXCLUSIVE" | "EXCLUSIVE">("NONEXCLUSIVE");
  const [exchName, setExchName] = useState<string>("");
  const [exchValue, setExchValue] = useState<string>("");
  const [exchCounterparty, setExchCounterparty] = useState<string>("");

  const { data: catalog, isLoading: catalogLoading } = useQuery<CatalogResponse>({
    queryKey: ["qm-dashboard-catalog"],
    queryFn: () => fetch("/api/quantum-market/catalog").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: summary } = useQuery<SummaryResponse>({
    queryKey: ["qm-dashboard-summary"],
    queryFn: () => fetch("/api/quantum-market/summary").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: registrations, refetch: refetchRegs } = useQuery<RegistrationsResponse>({
    queryKey: ["qm-dashboard-registrations"],
    queryFn: () => fetch("/api/quantum-market/registrations").then(r => r.json()),
    refetchInterval: 15000,
  });

  const { data: officeInfo } = useQuery<OfficeInfo>({
    queryKey: ["qm-office", regOffice],
    queryFn: () => fetch(`/api/quantum-market/patent-office/${regOffice}`).then(r => r.json()),
    enabled: !!regOffice,
  });

  const refreshAll = () => {
    qc.invalidateQueries({ queryKey: ["qm-dashboard-catalog"] });
    qc.invalidateQueries({ queryKey: ["qm-dashboard-summary"] });
    refetchRegs();
  };

  const showFeedback = (kind: "ok" | "err", msg: string) => {
    setFeedback({ kind, msg });
    setTimeout(() => setFeedback(null), 4500);
  };

  const registerMut = useMutation({
    mutationFn: async (payload: { asset_id: string; office: string }) => {
      const r = await fetch("/api/quantum-market/register-patent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await r.json();
      if (!r.ok || data.success === false) {
        throw new Error(data.error || `HTTP ${r.status}`);
      }
      return data;
    },
    onSuccess: (data) => {
      const appNum = data.registration?.application_number || data.application_number || "OK";
      showFeedback("ok", `Patente registrada: ${appNum}`);
      refreshAll();
    },
    onError: (e: Error) => showFeedback("err", e.message),
  });

  const licenseMut = useMutation({
    mutationFn: async (payload: { asset_id: string; buyer: string; license_type: string }) => {
      const r = await fetch("/api/quantum-market/sell-license", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await r.json();
      if (!r.ok || data.success === false) {
        throw new Error(data.error || `HTTP ${r.status}`);
      }
      return data;
    },
    onSuccess: (data) => {
      const lic = data.license || data;
      showFeedback("ok", `Licencia vendida: ${fmtUSD(lic.license_fee_usd)} a ${lic.buyer || "buyer"}`);
      setLicBuyer("");
      refreshAll();
    },
    onError: (e: Error) => showFeedback("err", e.message),
  });

  const exchangeMut = useMutation({
    mutationFn: async (payload: { our_asset_id: string; counterparty: string; their_tech: { name: string; estimated_value_usd: number } }) => {
      const r = await fetch("/api/quantum-market/exchange", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await r.json();
      if (!r.ok || data.success === false) {
        throw new Error(data.error || `HTTP ${r.status}`);
      }
      return data;
    },
    onSuccess: () => {
      showFeedback("ok", "Intercambio registrado");
      setExchName("");
      setExchValue("");
      setExchCounterparty("");
      refreshAll();
    },
    onError: (e: Error) => showFeedback("err", e.message),
  });

  const assets = catalog?.assets || [];
  const categories = useMemo(() => {
    const set = new Set<string>();
    assets.forEach(a => set.add(a.category));
    return Array.from(set).sort();
  }, [assets]);

  const filtered = useMemo(() => {
    return assets.filter(a => {
      if (filterCategory !== "ALL" && a.category !== filterCategory) return false;
      if (filterOffice === "NONE" && a.registered_offices.length > 0) return false;
      if (filterOffice !== "ALL" && filterOffice !== "NONE" && !a.registered_offices.includes(filterOffice)) return false;
      return true;
    });
  }, [assets, filterCategory, filterOffice]);

  const selected = assets.find(a => a.id === selectedAsset);

  const tabs: { id: DashTab; label: string; icon: React.ReactNode }[] = [
    { id: "catalog", label: "CATÁLOGO", icon: <Atom size={11} /> },
    { id: "register", label: "PATENTAR", icon: <FileSignature size={11} /> },
    { id: "license", label: "LICENCIAR", icon: <Handshake size={11} /> },
    { id: "exchange", label: "EXCHANGE", icon: <Repeat size={11} /> },
    { id: "history", label: "HISTORIAL", icon: <History size={11} /> },
  ];

  return (
    <div className="h-full flex flex-col bg-black/95 text-green-400 font-mono text-[11px] overflow-hidden" data-testid="quantum-market-dashboard">
      {/* Header */}
      <div className="flex items-center justify-between px-2 py-1 border-b border-green-700/40 bg-green-900/10">
        <div className="flex items-center gap-2">
          <Atom size={14} className="text-green-400 animate-pulse" />
          <span className="text-green-300 font-bold">QM·L4 DASHBOARD</span>
        </div>
        {summary && (
          <div className="flex items-center gap-3 text-[10px]">
            <span className="text-green-500">A:<span className="text-green-300" data-testid="text-total-assets">{summary.total_assets}</span></span>
            <span className="text-green-500">V:<span className="text-cyan-300" data-testid="text-total-value">{fmtUSD(summary.total_portfolio_value_usd)}</span></span>
            <span className="text-green-500">→<span className="text-amber-300" data-testid="text-projected-value">{fmtUSD(summary.total_projected_value_usd)}</span></span>
            <span className="text-purple-400" data-testid="text-growth">{summary.potential_growth}</span>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex border-b border-green-700/40 bg-black/50">
        {tabs.map(t => (
          <button
            key={t.id}
            onClick={() => setActiveTab(t.id)}
            data-testid={`tab-${t.id}`}
            className={`flex items-center gap-1 px-2 py-1.5 text-[10px] transition ${
              activeTab === t.id
                ? "bg-green-900/40 text-green-200 border-b-2 border-green-400"
                : "text-gray-500 hover:text-green-300 hover:bg-green-900/20"
            }`}
          >
            {t.icon}
            <span>{t.label}</span>
          </button>
        ))}
      </div>

      {/* Feedback strip */}
      {feedback && (
        <div
          data-testid="status-feedback"
          className={`flex items-center gap-2 px-2 py-1 text-[10px] border-b ${
            feedback.kind === "ok"
              ? "bg-green-900/30 text-green-200 border-green-500/40"
              : "bg-red-900/30 text-red-200 border-red-500/40"
          }`}
        >
          {feedback.kind === "ok" ? <CheckCircle2 size={11} /> : <AlertTriangle size={11} />}
          <span>{feedback.msg}</span>
        </div>
      )}

      {/* Content */}
      <div className="flex-1 overflow-auto p-2">
        {catalogLoading && <div className="text-green-600 italic">Cargando catálogo…</div>}

        {activeTab === "catalog" && !catalogLoading && (
          <div className="space-y-2">
            <div className="flex gap-2 items-center sticky top-0 bg-black/95 py-1 z-10">
              <select
                value={filterCategory}
                onChange={e => setFilterCategory(e.target.value)}
                data-testid="select-filter-category"
                className="bg-black border border-green-700/50 text-green-300 text-[10px] px-1 py-0.5 rounded"
              >
                <option value="ALL">Todas las categorías</option>
                {categories.map(c => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
              <select
                value={filterOffice}
                onChange={e => setFilterOffice(e.target.value)}
                data-testid="select-filter-office"
                className="bg-black border border-green-700/50 text-green-300 text-[10px] px-1 py-0.5 rounded"
              >
                <option value="ALL">Todas oficinas</option>
                <option value="NONE">Sin patentar</option>
                {PATENT_OFFICES.map(o => (
                  <option key={o} value={o}>{o}</option>
                ))}
              </select>
              <span className="text-green-600 text-[10px] ml-auto" data-testid="text-filter-count">
                {filtered.length}/{assets.length}
              </span>
            </div>

            <div className="space-y-1">
              {filtered.map(a => {
                const dev = devPctNumber(a.development_pct);
                const isSelected = selectedAsset === a.id;
                const catColor = CATEGORY_COLORS[a.category] || "text-gray-400";
                return (
                  <div
                    key={a.id}
                    onClick={() => setSelectedAsset(isSelected ? "" : a.id)}
                    data-testid={`row-asset-${a.id}`}
                    className={`p-1.5 border rounded cursor-pointer transition ${
                      isSelected
                        ? "border-green-400 bg-green-900/30"
                        : "border-green-700/30 bg-black/40 hover:border-green-500/60 hover:bg-green-900/10"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2 min-w-0">
                        <span className={`font-bold ${catColor}`} data-testid={`text-asset-name-${a.id}`}>{a.name}</span>
                        <span className="text-gray-500 text-[9px]">{a.category}</span>
                      </div>
                      <div className="flex items-center gap-2 text-[10px]">
                        <span className="text-cyan-400">{fmtUSD(a.market_value_usd)}</span>
                        <span className="text-gray-500">→</span>
                        <span className="text-amber-300">{fmtUSD(a.projected_value_usd)}</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 mt-1">
                      <div className="flex-1 h-1 bg-black border border-green-900/50 rounded overflow-hidden">
                        <div
                          className="h-full bg-green-500 transition-all"
                          style={{ width: `${Math.min(dev, 100)}%` }}
                        />
                      </div>
                      <span className="text-green-500 text-[9px] w-10 text-right" data-testid={`text-dev-${a.id}`}>{dev.toFixed(0)}%</span>
                      <span className="text-purple-400 text-[9px]">{a.patent_status}</span>
                    </div>
                    {a.registered_offices.length > 0 && (
                      <div className="flex gap-1 mt-1">
                        {a.registered_offices.map(o => (
                          <span key={o} className="px-1 py-0.5 bg-green-900/40 border border-green-500/40 text-green-300 text-[9px] rounded">
                            {o}
                          </span>
                        ))}
                      </div>
                    )}
                    {isSelected && (
                      <div className="mt-2 pt-2 border-t border-green-700/30 space-y-1">
                        <div className="text-green-300 text-[10px]">{a.description}</div>
                        {a.future_description && (
                          <div className="text-amber-400/70 text-[10px] italic">→ {a.future_description}</div>
                        )}
                        <div className="grid grid-cols-3 gap-2 text-[9px] mt-1">
                          <span className="text-gray-500">Royalty: <span className="text-green-300">{(a.royalty_rate * 100).toFixed(1)}%</span></span>
                          <span className="text-gray-500">Licencias: <span className="text-cyan-300">{a.licenses_sold}</span></span>
                          <span className="text-gray-500">Stage: <span className="text-purple-300">{a.development_stage}</span></span>
                        </div>
                        <div className="flex gap-1 mt-2">
                          <button
                            onClick={(e) => { e.stopPropagation(); setActiveTab("register"); }}
                            data-testid={`button-goto-register-${a.id}`}
                            className="px-2 py-0.5 bg-green-900/40 border border-green-500/40 text-green-200 text-[9px] rounded hover:bg-green-900/60"
                          >
                            Patentar
                          </button>
                          <button
                            onClick={(e) => { e.stopPropagation(); setActiveTab("license"); }}
                            data-testid={`button-goto-license-${a.id}`}
                            className="px-2 py-0.5 bg-cyan-900/40 border border-cyan-500/40 text-cyan-200 text-[9px] rounded hover:bg-cyan-900/60"
                          >
                            Licenciar
                          </button>
                          <button
                            onClick={(e) => { e.stopPropagation(); setActiveTab("exchange"); }}
                            data-testid={`button-goto-exchange-${a.id}`}
                            className="px-2 py-0.5 bg-purple-900/40 border border-purple-500/40 text-purple-200 text-[9px] rounded hover:bg-purple-900/60"
                          >
                            Exchange
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
              {filtered.length === 0 && (
                <div className="text-gray-500 italic text-center py-4">
                  No hay activos con esos filtros
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "register" && (
          <div className="space-y-3 max-w-md">
            <div className="text-green-300">Registrar patente en oficina internacional</div>
            <div>
              <label className="text-green-500 text-[10px]">Activo</label>
              <select
                value={selectedAsset}
                onChange={e => setSelectedAsset(e.target.value)}
                data-testid="select-asset-register"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              >
                <option value="">— Selecciona activo —</option>
                {assets.map(a => (
                  <option key={a.id} value={a.id}>
                    {a.name} ({devPctNumber(a.development_pct).toFixed(0)}% · {a.registered_offices.length} oficinas)
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Oficina de patentes</label>
              <select
                value={regOffice}
                onChange={e => setRegOffice(e.target.value)}
                data-testid="select-office-register"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              >
                {PATENT_OFFICES.map(o => (
                  <option key={o} value={o}>{o}</option>
                ))}
              </select>
            </div>
            {officeInfo && officeInfo.success && (
              <div className="p-2 bg-green-900/20 border border-green-700/40 rounded text-[10px] space-y-1">
                <div className="flex justify-between">
                  <span className="text-green-500">Costo registro:</span>
                  <span className="text-green-200" data-testid="text-office-fee">{officeInfo.base_registration_fee} {officeInfo.currency}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-green-500">Mantenimiento anual:</span>
                  <span className="text-green-200">{officeInfo.annual_maintenance_fee} {officeInfo.currency}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-green-500">Costo 10 años:</span>
                  <span className="text-amber-300">{officeInfo.estimated_10yr_cost} {officeInfo.currency}</span>
                </div>
              </div>
            )}
            {selected && selected.registered_offices.includes(regOffice) && (
              <div className="text-amber-400 text-[10px] flex items-center gap-1">
                <AlertTriangle size={10} /> Este activo ya está registrado en {regOffice}
              </div>
            )}
            <button
              onClick={() => registerMut.mutate({ asset_id: selectedAsset, office: regOffice })}
              disabled={!selectedAsset || registerMut.isPending}
              data-testid="button-register-patent"
              className="w-full px-3 py-1.5 bg-green-700/40 border border-green-400 text-green-100 text-[11px] rounded hover:bg-green-700/60 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {registerMut.isPending ? "Registrando…" : "Registrar patente"}
            </button>
          </div>
        )}

        {activeTab === "license" && (
          <div className="space-y-3 max-w-md">
            <div className="text-green-300">Vender licencia a usuario externo</div>
            <div>
              <label className="text-green-500 text-[10px]">Activo</label>
              <select
                value={selectedAsset}
                onChange={e => setSelectedAsset(e.target.value)}
                data-testid="select-asset-license"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              >
                <option value="">— Selecciona activo —</option>
                {assets.map(a => (
                  <option key={a.id} value={a.id}>
                    {a.name} · {fmtUSD(a.market_value_usd)} · {a.licenses_sold} vendidas
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Comprador</label>
              <input
                type="text"
                value={licBuyer}
                onChange={e => setLicBuyer(e.target.value)}
                placeholder="Nombre del licenciatario"
                data-testid="input-license-buyer"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              />
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Tipo de licencia</label>
              <div className="flex gap-2 mt-1">
                {(["NONEXCLUSIVE", "EXCLUSIVE"] as const).map(t => (
                  <button
                    key={t}
                    onClick={() => setLicType(t)}
                    data-testid={`button-license-type-${t}`}
                    className={`flex-1 px-2 py-1 border rounded text-[10px] ${
                      licType === t
                        ? "border-cyan-400 bg-cyan-900/40 text-cyan-200"
                        : "border-green-700/40 text-green-500 hover:border-green-500"
                    }`}
                  >
                    {t}
                  </button>
                ))}
              </div>
            </div>
            {selected && (
              <div className="p-2 bg-cyan-900/20 border border-cyan-700/40 rounded text-[10px]">
                <div className="flex justify-between">
                  <span className="text-cyan-500">Precio estimado:</span>
                  <span className="text-cyan-200" data-testid="text-license-price-estimate">
                    {licType === "EXCLUSIVE"
                      ? fmtUSD(selected.market_value_usd * 0.5)
                      : fmtUSD(selected.market_value_usd * 0.1)}
                  </span>
                </div>
                <div className="text-cyan-600 mt-1 text-[9px]">
                  {licType === "EXCLUSIVE" ? "50% del valor de mercado" : "10% del valor de mercado"} + royalty {(selected.royalty_rate * 100).toFixed(1)}%
                </div>
              </div>
            )}
            <button
              onClick={() => licenseMut.mutate({ asset_id: selectedAsset, buyer: licBuyer, license_type: licType })}
              disabled={!selectedAsset || !licBuyer.trim() || licenseMut.isPending}
              data-testid="button-sell-license"
              className="w-full px-3 py-1.5 bg-cyan-700/40 border border-cyan-400 text-cyan-100 text-[11px] rounded hover:bg-cyan-700/60 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {licenseMut.isPending ? "Vendiendo…" : "Vender licencia"}
            </button>
          </div>
        )}

        {activeTab === "exchange" && (
          <div className="space-y-3 max-w-md">
            <div className="text-green-300">Intercambiar tecnología con tercero</div>
            <div>
              <label className="text-green-500 text-[10px]">Nuestra tecnología</label>
              <select
                value={selectedAsset}
                onChange={e => setSelectedAsset(e.target.value)}
                data-testid="select-asset-exchange"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              >
                <option value="">— Selecciona activo —</option>
                {assets.map(a => (
                  <option key={a.id} value={a.id}>{a.name} · {fmtUSD(a.market_value_usd)}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Contraparte</label>
              <input
                type="text"
                value={exchCounterparty}
                onChange={e => setExchCounterparty(e.target.value)}
                placeholder="Nombre de la organización/peer"
                data-testid="input-exchange-counterparty"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              />
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Nombre tecnología externa</label>
              <input
                type="text"
                value={exchName}
                onChange={e => setExchName(e.target.value)}
                placeholder="Ej. Quantum_RNG_v2"
                data-testid="input-exchange-name"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              />
            </div>
            <div>
              <label className="text-green-500 text-[10px]">Valor estimado USD</label>
              <input
                type="number"
                value={exchValue}
                onChange={e => setExchValue(e.target.value)}
                placeholder="100000"
                min="0"
                data-testid="input-exchange-value"
                className="w-full bg-black border border-green-700/50 text-green-200 text-[11px] px-2 py-1 rounded mt-1"
              />
            </div>
            {selected && exchValue && parseFloat(exchValue) > 0 && (
              <div className="p-2 bg-purple-900/20 border border-purple-700/40 rounded text-[10px]">
                <div className="flex justify-between">
                  <span className="text-purple-500">Ratio (nuestro/suyo):</span>
                  <span className="text-purple-200" data-testid="text-exchange-ratio">
                    {(selected.market_value_usd / parseFloat(exchValue)).toFixed(2)}x
                  </span>
                </div>
                <div className="flex justify-between mt-1">
                  <span className="text-purple-500">Diferencial:</span>
                  <span className="text-purple-200">{fmtUSD(selected.market_value_usd - parseFloat(exchValue))}</span>
                </div>
              </div>
            )}
            <button
              onClick={() =>
                exchangeMut.mutate({
                  our_asset_id: selectedAsset,
                  counterparty: exchCounterparty.trim(),
                  their_tech: { name: exchName, estimated_value_usd: parseFloat(exchValue) || 0 },
                })
              }
              disabled={!selectedAsset || !exchName.trim() || !exchCounterparty.trim() || !exchValue || parseFloat(exchValue) <= 0 || exchangeMut.isPending}
              data-testid="button-exchange-tech"
              className="w-full px-3 py-1.5 bg-purple-700/40 border border-purple-400 text-purple-100 text-[11px] rounded hover:bg-purple-700/60 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {exchangeMut.isPending ? "Intercambiando…" : "Registrar intercambio"}
            </button>
          </div>
        )}

        {activeTab === "history" && (
          <div className="space-y-3">
            <div className="grid grid-cols-3 gap-2 text-center text-[10px]">
              <div className="p-2 bg-green-900/20 border border-green-700/40 rounded">
                <div className="text-green-500">Patentes</div>
                <div className="text-green-200 text-base font-bold" data-testid="text-total-patents">{registrations?.total_patents_filed || 0}</div>
              </div>
              <div className="p-2 bg-cyan-900/20 border border-cyan-700/40 rounded">
                <div className="text-cyan-500">Licencias</div>
                <div className="text-cyan-200 text-base font-bold" data-testid="text-total-licenses">{registrations?.total_licenses_sold || 0}</div>
              </div>
              <div className="p-2 bg-purple-900/20 border border-purple-700/40 rounded">
                <div className="text-purple-500">Exchanges</div>
                <div className="text-purple-200 text-base font-bold" data-testid="text-total-exchanges">{registrations?.total_exchanges || 0}</div>
              </div>
            </div>

            <div>
              <div className="text-green-300 text-[10px] mb-1">Patentes registradas</div>
              <div className="space-y-1 max-h-40 overflow-auto">
                {(registrations?.patent_registrations || []).map((p, i) => {
                  const assetName = assets.find(a => a.id === p.asset_id)?.name || p.asset_id;
                  return (
                    <div key={i} data-testid={`row-patent-${i}`} className="p-1.5 bg-black/40 border border-green-700/30 rounded text-[10px]">
                      <div className="flex justify-between">
                        <span className="text-green-200">{assetName}</span>
                        <span className="text-green-400">{p.office} · {p.status}</span>
                      </div>
                      <div className="flex justify-between text-[9px] text-green-600">
                        <span className="font-mono">{p.application_number}</span>
                        <span>{p.registration_fee} {p.currency}</span>
                      </div>
                    </div>
                  );
                })}
                {(!registrations || registrations.patent_registrations.length === 0) && (
                  <div className="text-gray-500 italic text-[10px]">Sin patentes aún</div>
                )}
              </div>
            </div>

            <div>
              <div className="text-cyan-300 text-[10px] mb-1">Licencias vendidas</div>
              <div className="space-y-1 max-h-40 overflow-auto">
                {(registrations?.external_licenses || []).map((l, i) => (
                  <div key={i} data-testid={`row-license-${i}`} className="p-1.5 bg-black/40 border border-cyan-700/30 rounded text-[10px]">
                    <div className="flex justify-between">
                      <span className="text-cyan-200">{l.asset_name}</span>
                      <span className="text-cyan-400">{fmtUSD(l.license_fee_usd)}</span>
                    </div>
                    <div className="flex justify-between text-[9px] text-cyan-600">
                      <span>{l.buyer} · {l.license_type}</span>
                      <span>{(l.royalty_rate * 100).toFixed(1)}% royalty</span>
                    </div>
                  </div>
                ))}
                {(!registrations || registrations.external_licenses.length === 0) && (
                  <div className="text-gray-500 italic text-[10px]">Sin licencias aún</div>
                )}
              </div>
            </div>

            <div>
              <div className="text-purple-300 text-[10px] mb-1">Intercambios</div>
              <div className="space-y-1 max-h-40 overflow-auto">
                {(registrations?.technology_exchanges || []).map((x, i) => {
                  const ratio = x.their_value_usd > 0 ? (x.our_value_usd / x.their_value_usd) : 0;
                  return (
                    <div key={i} data-testid={`row-exchange-${i}`} className="p-1.5 bg-black/40 border border-purple-700/30 rounded text-[10px]">
                      <div className="flex justify-between">
                        <span className="text-purple-200">{x.our_asset_name} ⇄ {x.their_technology}</span>
                        <span className="text-purple-400">{ratio.toFixed(2)}x</span>
                      </div>
                      <div className="flex justify-between text-[9px] text-purple-600">
                        <span>↔ {x.counterparty}</span>
                        <span>Δ {fmtUSD(x.value_differential)}</span>
                      </div>
                    </div>
                  );
                })}
                {(!registrations || registrations.technology_exchanges.length === 0) && (
                  <div className="text-gray-500 italic text-[10px]">Sin intercambios aún</div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="border-t border-green-700/40 px-2 py-1 bg-black/60 text-[9px] text-green-600 flex justify-between">
        <span>Vortex auto-filing: cada 41 ticks ORDEN → WIPO</span>
        <span>QM·L4 · 7 oficinas · thread-safe</span>
      </div>
    </div>
  );
}
