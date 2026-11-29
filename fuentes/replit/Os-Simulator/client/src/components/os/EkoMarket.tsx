import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { TrendingUp, TrendingDown, DollarSign, Coins, BarChart3, ArrowUpDown, RefreshCw, Briefcase, Target } from 'lucide-react';

interface ForexRateInfo {
  rate: number;
  change_24h: number;
}

interface ForexData {
  success: boolean;
  rates: Record<string, ForexRateInfo>;
  by_category: {
    internal: Record<string, ForexRateInfo>;
    forex: Record<string, ForexRateInfo>;
    crypto: Record<string, ForexRateInfo>;
    commodities: Record<string, ForexRateInfo>;
  };
  status: {
    temporal_factor: number;
    air_usd_rate: number;
  };
}

interface QuantumAsset {
  id: string;
  name: string;
  category: string;
  current_value: number;
  projected_value: number;
  development_pct: number;
  status: string;
  growth_rate: number;
}

interface QuantumMarketData {
  success: boolean;
  assets: QuantumAsset[];
  total_value: number;
  projected_value: number;
}

type MarketTab = 'internal' | 'forex' | 'crypto' | 'portfolio' | 'quests';

export function EkoMarket() {
  const [activeTab, setActiveTab] = useState<MarketTab>('internal');

  const { data: forexData, isLoading: forexLoading, refetch: refetchForex } = useQuery<ForexData>({
    queryKey: ['forex-rates'],
    queryFn: () => fetch('/api/forex/rates').then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: portfolioData, isLoading: portfolioLoading, refetch: refetchPortfolio } = useQuery<QuantumMarketData>({
    queryKey: ['quantum-market-assets'],
    queryFn: () => fetch('/api/quantum-market/assets').then(r => r.json()),
    refetchInterval: 60000,
  });

  const { data: questsData, isLoading: questsLoading, refetch: refetchQuests } = useQuery({
    queryKey: ['quest-engine-list'],
    queryFn: () => fetch('/api/quest-engine/list').then(r => r.json()),
    refetchInterval: 60000,
  });

  const isLoading = forexLoading || portfolioLoading || questsLoading;

  const tabs: { id: MarketTab; label: string; icon: React.ReactNode }[] = [
    { id: 'internal', label: 'ÆTHER', icon: <Coins size={12} /> },
    { id: 'forex', label: 'FOREX', icon: <DollarSign size={12} /> },
    { id: 'crypto', label: 'CRYPTO', icon: <BarChart3 size={12} /> },
    { id: 'portfolio', label: 'IP', icon: <Briefcase size={12} /> },
    { id: 'quests', label: 'QUESTS', icon: <Target size={12} /> },
  ];

  const handleRefresh = () => {
    refetchForex();
    refetchPortfolio();
    refetchQuests();
  };

  const renderRatesData = (data: Record<string, ForexRateInfo> | undefined) => {
    if (!data || Object.keys(data).length === 0) {
      return (
        <div className="flex items-center justify-center h-full text-gray-500 text-xs">
          No hay datos disponibles
        </div>
      );
    }

    return (
      <div className="space-y-1">
        {Object.entries(data).map(([symbol, info]) => {
          const isPositive = info.change_24h >= 0;
          return (
            <div
              key={symbol}
              data-testid={`market-pair-${symbol}`}
              className="flex items-center justify-between p-1.5 rounded bg-black/30 border border-emerald-500/10 hover:border-emerald-500/30 transition-colors"
            >
              <div className="flex items-center gap-2">
                <div className={`w-1.5 h-1.5 rounded-full ${isPositive ? 'bg-green-400' : 'bg-red-400'} animate-pulse`} />
                <span className="text-emerald-300 font-mono text-[11px]">{symbol}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-white font-mono text-[11px]">
                  {typeof info.rate === 'number' ? info.rate.toFixed(activeTab === 'crypto' ? 6 : 2) : '-'}
                </span>
                <div className={`flex items-center gap-0.5 text-[10px] ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
                  {isPositive ? <TrendingUp size={10} /> : <TrendingDown size={10} />}
                  <span>{isPositive ? '+' : ''}{(info.change_24h || 0).toFixed(2)}%</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  const renderPortfolio = () => {
    if (!portfolioData?.assets || portfolioData.assets.length === 0) {
      return (
        <div className="flex items-center justify-center h-full text-gray-500 text-xs">
          Portfolio vacío
        </div>
      );
    }

    const formatValue = (val: number) => {
      if (val >= 1000000) return `$${(val / 1000000).toFixed(2)}M`;
      if (val >= 1000) return `$${(val / 1000).toFixed(1)}K`;
      return `$${val.toFixed(0)}`;
    };

    return (
      <div className="space-y-1">
        {portfolioData.assets.slice(0, 8).map((asset) => {
          const isGrowth = asset.growth_rate > 0;
          const statusColors: Record<string, string> = {
            concept: 'text-gray-400',
            development: 'text-amber-400',
            beta: 'text-cyan-400',
            production: 'text-green-400',
            licensed: 'text-purple-400'
          };
          const licenseTypes = ['Standard', 'Enterprise', 'Exclusive'];
          return (
            <div
              key={asset.id}
              data-testid={`portfolio-asset-${asset.id}`}
              className="p-1.5 rounded bg-black/30 border border-emerald-500/10 hover:border-emerald-500/30 transition-colors group"
            >
              <div className="flex items-center justify-between">
                <span className="text-emerald-300 font-mono text-[10px] truncate max-w-[120px]">{asset.name}</span>
                <div className="flex items-center gap-1">
                  <span className={`text-[9px] ${statusColors[asset.status] || 'text-gray-400'}`}>
                    {asset.status.toUpperCase()}
                  </span>
                  {asset.status !== 'concept' && (
                    <button
                      className="opacity-0 group-hover:opacity-100 px-1 py-0.5 text-[8px] bg-purple-600/50 text-purple-200 rounded hover:bg-purple-500/50 transition-all"
                      data-testid={`license-btn-${asset.id}`}
                    >
                      LICENSE
                    </button>
                  )}
                </div>
              </div>
              <div className="flex items-center justify-between mt-0.5">
                <span className="text-white font-mono text-[11px]">{formatValue(asset.current_value)}</span>
                <div className="flex items-center gap-1">
                  <div className="w-14 h-1 bg-gray-700 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-emerald-400" 
                      style={{ width: `${Math.min(100, asset.development_pct)}%` }}
                    />
                  </div>
                  <span className="text-[9px] text-emerald-400">{asset.development_pct.toFixed(0)}%</span>
                </div>
              </div>
              <div className="flex items-center justify-between mt-0.5 text-[9px]">
                <span className="text-gray-500">{asset.category}</span>
                <div className="flex items-center gap-1">
                  <span className="text-purple-400/60">{formatValue(asset.projected_value)}</span>
                  <div className={`flex items-center gap-0.5 ${isGrowth ? 'text-green-400' : 'text-red-400'}`}>
                    {isGrowth ? <TrendingUp size={9} /> : <TrendingDown size={9} />}
                    <span>{isGrowth ? '+' : ''}{(asset.growth_rate * 100).toFixed(0)}%</span>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  const renderQuests = () => {
    if (!questsData?.quests || questsData.quests.length === 0) {
      return (
        <div className="flex items-center justify-center h-full text-gray-500 text-xs">
          No hay misiones disponibles
        </div>
      );
    }

    const typeColors: Record<string, string> = {
      sovereignty: 'border-cyan-500/30 bg-cyan-900/20',
      creativity: 'border-purple-500/30 bg-purple-900/20',
      knowledge: 'border-amber-500/30 bg-amber-900/20',
      trading: 'border-emerald-500/30 bg-emerald-900/20',
      development: 'border-blue-500/30 bg-blue-900/20'
    };

    return (
      <div className="space-y-1">
        {questsData.quests.slice(0, 6).map((quest: { id: string; title: string; type: string; difficulty: number; rewards: { air?: number } }) => (
          <div
            key={quest.id}
            data-testid={`quest-${quest.id}`}
            className={`p-1.5 rounded border ${typeColors[quest.type] || 'border-gray-500/30 bg-gray-900/20'} transition-colors hover:brightness-110`}
          >
            <div className="flex items-center justify-between">
              <span className="text-white font-mono text-[10px] truncate max-w-[160px]">{quest.title}</span>
              <div className="flex items-center gap-1">
                {Array.from({ length: quest.difficulty }).map((_, i) => (
                  <div key={i} className="w-1 h-1 rounded-full bg-amber-400" />
                ))}
              </div>
            </div>
            <div className="flex items-center justify-between mt-1">
              <span className="text-[9px] text-gray-400 uppercase">{quest.type}</span>
              <span className="text-[10px] text-emerald-400">+{quest.rewards?.air?.toFixed(1) || '0'} AIR</span>
            </div>
          </div>
        ))}
      </div>
    );
  };

  const getCurrentData = () => {
    if (!forexData?.by_category) return undefined;
    switch (activeTab) {
      case 'internal': return forexData.by_category.internal;
      case 'forex': return forexData.by_category.forex;
      case 'crypto': return forexData.by_category.crypto;
      default: return undefined;
    }
  };

  const renderContent = () => {
    if (activeTab === 'portfolio') return renderPortfolio();
    if (activeTab === 'quests') return renderQuests();
    return renderRatesData(getCurrentData());
  };

  const totalPortfolioValue = portfolioData?.total_value || 0;
  const totalProjectedValue = portfolioData?.projected_value || 0;

  return (
    <div className="h-full flex flex-col gap-2 p-2 text-xs font-mono">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <ArrowUpDown size={14} className="text-emerald-400" />
          <span className="text-emerald-300 uppercase text-[10px]">EK0-MRKT Live</span>
          {forexData?.status?.temporal_factor && (
            <span className="text-[9px] text-purple-400">τ={forexData.status.temporal_factor.toFixed(2)}</span>
          )}
        </div>
        <button
          data-testid="button-refresh-markets"
          onClick={handleRefresh}
          className="p-1 rounded hover:bg-emerald-500/20 transition-colors"
          disabled={isLoading}
        >
          <RefreshCw size={12} className={`text-emerald-400 ${isLoading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <div className="flex gap-0.5">
        {tabs.map(tab => (
          <button
            key={tab.id}
            data-testid={`tab-market-${tab.id}`}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 flex items-center justify-center gap-0.5 py-1 rounded text-[9px] transition-all
              ${activeTab === tab.id
                ? 'bg-emerald-500/30 border border-emerald-400/50 text-emerald-300'
                : 'bg-black/20 border border-emerald-500/10 text-emerald-500 hover:border-emerald-500/30'
              }`}
          >
            {tab.icon}
            <span className="hidden sm:inline">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto scrollbar-thin scrollbar-thumb-emerald-500/30 scrollbar-track-transparent">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <div className="flex items-center gap-2 text-emerald-400">
              <RefreshCw size={14} className="animate-spin" />
              <span>Sincronizando...</span>
            </div>
          </div>
        ) : (
          renderContent()
        )}
      </div>

      <div className="grid grid-cols-4 gap-1 text-[8px] text-center">
        <div className="p-1 rounded bg-emerald-900/20 border border-emerald-500/10">
          <div className="text-emerald-500">AIR/USD</div>
          <div className="text-white">${forexData?.status?.air_usd_rate?.toFixed(2) || '9.60'}</div>
        </div>
        <div className="p-1 rounded bg-emerald-900/20 border border-emerald-500/10">
          <div className="text-emerald-500">IP VALUE</div>
          <div className="text-white">${(totalPortfolioValue / 1000000).toFixed(1)}M</div>
        </div>
        <div className="p-1 rounded bg-emerald-900/20 border border-emerald-500/10">
          <div className="text-emerald-500">PROJECTED</div>
          <div className="text-white">${(totalProjectedValue / 1000000).toFixed(0)}M</div>
        </div>
        <div className="p-1 rounded bg-emerald-900/20 border border-emerald-500/10">
          <div className="text-emerald-500">QUESTS</div>
          <div className="text-white">{questsData?.quests?.length || 0}</div>
        </div>
      </div>
    </div>
  );
}
