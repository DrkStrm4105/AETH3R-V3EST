import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts';
import { Activity, TrendingUp, Zap, Globe } from 'lucide-react';

interface EconomyData {
  total_air: number;
  max_air: number;
  air_utilization: number;
  fondo_comun: number;
  active_accounts: number;
  live_transactions: number;
  fractal: {
    doe: number;
    nx_factor: number;
    clock_phase: number;
    resonance: number;
    metrics?: {
      volatilidad: number;
      resonancia: number;
      disposicion_milagro: number;
    };
  };
  regions?: Record<string, { adoption: number; growth: number; resistance: number }>;
}

interface HistoryPoint {
  time: string;
  air: number;
  resonance: number;
  nx: number;
  doe: number;
}

const REGION_COLORS: Record<string, string> = {
  USA: '#60A5FA', CHN: '#F87171', EU: '#FBBF24',
  LAT: '#34D399', AFR: '#FB923C', RUS: '#A78BFA',
  ARA: '#F59E0B', IND: '#2DD4BF'
};

export function EconomyVisualizations() {
  const [economy, setEconomy] = useState<EconomyData | null>(null);
  const [history, setHistory] = useState<HistoryPoint[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const response = await fetch('/api/economy/status');
      const data = await response.json();
      if (data.economy) {
        setEconomy(data.economy);
        const now = new Date();
        const timeStr = `${now.getHours()}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`;
        
        setHistory(prev => {
          const newPoint: HistoryPoint = {
            time: timeStr,
            air: data.economy.total_air || 0,
            resonance: data.economy.fractal?.resonance || 0,
            nx: data.economy.fractal?.nx_factor || 0,
            doe: data.economy.fractal?.doe || 1
          };
          const updated = [...prev, newPoint];
          return updated.slice(-20);
        });
      }
    } catch (err) {
      console.error('Error fetching economy:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  if (loading || !economy) {
    return (
      <div className="flex items-center justify-center h-64">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
        >
          <Activity className="w-8 h-8 text-cyan-400" />
        </motion.div>
      </div>
    );
  }

  const fractalMetrics = economy.fractal.metrics || { volatilidad: 0, resonancia: 0, disposicion_milagro: 0 };
  
  const radarData = [
    { metric: 'DOE', value: Math.min(economy.fractal.doe, 2), fullMark: 2 },
    { metric: 'NX', value: Math.abs(economy.fractal.nx_factor) * 10, fullMark: 1 },
    { metric: 'Fase', value: economy.fractal.clock_phase, fullMark: 1 },
    { metric: 'Resonancia', value: fractalMetrics.resonancia * 10, fullMark: 1 },
    { metric: 'Volatilidad', value: fractalMetrics.volatilidad, fullMark: 1 },
    { metric: 'Milagro', value: fractalMetrics.disposicion_milagro, fullMark: 1 }
  ];

  const regionData = economy.regions 
    ? Object.entries(economy.regions).map(([region, data]) => ({
        region,
        adoption: (data.adoption || 0) * 100,
        growth: ((data.growth || 1) - 1) * 100,
        resistance: (data.resistance || 0) * 100
      }))
    : [];

  const airGaugePercent = economy.air_utilization * 100;

  return (
    <div className="space-y-4 p-2" data-testid="economy-visualizations">
      <div className="flex items-center gap-2 border-b border-cyan-500/30 pb-2">
        <TrendingUp className="w-5 h-5 text-cyan-400" />
        <span className="text-sm font-bold text-cyan-400">VISUALIZACIONES FRACTALES</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-black/40 rounded-lg p-3 border border-cyan-500/30">
          <div className="flex items-center gap-2 mb-2 text-yellow-400">
            <Zap className="w-4 h-4" />
            <span className="text-xs font-bold">HISTORIAL AIR / RESONANCIA</span>
          </div>
          <ResponsiveContainer width="100%" height={150}>
            <AreaChart data={history}>
              <defs>
                <linearGradient id="airGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#FBBF24" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#FBBF24" stopOpacity={0.1}/>
                </linearGradient>
                <linearGradient id="resGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#A78BFA" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#A78BFA" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" />
              <XAxis dataKey="time" tick={{ fontSize: 8, fill: '#888' }} />
              <YAxis tick={{ fontSize: 8, fill: '#888' }} />
              <Tooltip 
                contentStyle={{ background: '#111', border: '1px solid #0ff', fontSize: 10 }}
                labelStyle={{ color: '#0ff' }}
              />
              <Area type="monotone" dataKey="air" stroke="#FBBF24" fill="url(#airGrad)" name="AIR" dot={false} activeDot={{ r: 4 }} />
              <Area type="monotone" dataKey="resonance" stroke="#A78BFA" fill="url(#resGrad)" name="Resonancia" dot={false} activeDot={{ r: 4 }} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-black/40 rounded-lg p-3 border border-purple-500/30">
          <div className="flex items-center gap-2 mb-2 text-purple-400">
            <Activity className="w-4 h-4" />
            <span className="text-xs font-bold">RADAR FRACTAL</span>
          </div>
          <ResponsiveContainer width="100%" height={150}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="#444" />
              <PolarAngleAxis dataKey="metric" tick={{ fontSize: 8, fill: '#A78BFA' }} />
              <PolarRadiusAxis tick={{ fontSize: 6, fill: '#666' }} domain={[0, 2]} />
              <Radar
                name="Métricas"
                dataKey="value"
                stroke="#A78BFA"
                fill="#A78BFA"
                fillOpacity={0.4}
              />
              <Tooltip 
                contentStyle={{ background: '#111', border: '1px solid #a78bfa', fontSize: 10 }}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-black/40 rounded-lg p-3 border border-green-500/30">
          <div className="flex items-center gap-2 mb-2 text-green-400">
            <Globe className="w-4 h-4" />
            <span className="text-xs font-bold">ADOPCIÓN REGIONAL</span>
          </div>
          {regionData.length > 0 ? (
            <ResponsiveContainer width="100%" height={150}>
              <BarChart data={regionData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis type="number" tick={{ fontSize: 8, fill: '#888' }} domain={[0, 100]} />
                <YAxis dataKey="region" type="category" tick={{ fontSize: 8, fill: '#888' }} width={30} />
                <Tooltip 
                  contentStyle={{ background: '#111', border: '1px solid #34d399', fontSize: 10 }}
                  formatter={(value: number) => `${value.toFixed(1)}%`}
                />
                <Bar dataKey="adoption" name="Adopción %">
                  {regionData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={REGION_COLORS[entry.region] || '#888'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-gray-500 text-xs text-center py-8">Sin datos regionales</div>
          )}
        </div>

        <div className="bg-black/40 rounded-lg p-3 border border-amber-500/30">
          <div className="flex items-center gap-2 mb-2 text-amber-400">
            <TrendingUp className="w-4 h-4" />
            <span className="text-xs font-bold">DOE / NX EVOLUCIÓN</span>
          </div>
          <ResponsiveContainer width="100%" height={150}>
            <LineChart data={history}>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" />
              <XAxis dataKey="time" tick={{ fontSize: 8, fill: '#888' }} />
              <YAxis tick={{ fontSize: 8, fill: '#888' }} domain={['auto', 'auto']} />
              <Tooltip 
                contentStyle={{ background: '#111', border: '1px solid #f59e0b', fontSize: 10 }}
              />
              <Line type="monotone" dataKey="doe" stroke="#34D399" strokeWidth={2} dot={false} name="DOE" />
              <Line type="monotone" dataKey="nx" stroke="#F87171" strokeWidth={2} dot={false} name="NX Factor" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-black/40 rounded-lg p-3 border border-yellow-500/30">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-bold text-yellow-400">UTILIZACIÓN AIR</span>
          <span className="text-xs text-yellow-400">{airGaugePercent.toFixed(1)}%</span>
        </div>
        <div className="h-4 bg-black/60 rounded-full overflow-hidden">
          <motion.div
            className="h-full rounded-full"
            style={{
              background: airGaugePercent > 80 
                ? 'linear-gradient(90deg, #F87171, #DC2626)' 
                : airGaugePercent > 50 
                  ? 'linear-gradient(90deg, #FBBF24, #F59E0B)'
                  : 'linear-gradient(90deg, #34D399, #10B981)'
            }}
            initial={{ width: 0 }}
            animate={{ width: `${airGaugePercent}%` }}
            transition={{ duration: 1, ease: "easeOut" }}
          />
        </div>
        <div className="flex justify-between text-[10px] text-gray-500 mt-1">
          <span>0</span>
          <span>MAX: {economy.max_air}</span>
        </div>
      </div>
    </div>
  );
}
