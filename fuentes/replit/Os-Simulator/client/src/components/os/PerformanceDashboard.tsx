import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Activity, Cpu, MemoryStick, Zap, TrendingUp, TrendingDown } from 'lucide-react';

interface PerformanceMetrics {
  cpuUsage: number;
  memoryUsage: number;
  processCount: number;
  tickRate: number;
  entropy: number;
  health: number;
  resonanceAvg: number;
}

interface PerformanceDashboardProps {
  processCount: number;
  memoryUsage: number;
  entropy: number;
  health: number;
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number };
  tick: number;
}

export function PerformanceDashboard({
  processCount,
  memoryUsage,
  entropy,
  health,
  resonance,
  tick
}: PerformanceDashboardProps) {
  const [metrics, setMetrics] = useState<PerformanceMetrics[]>([]);
  const [tickRate, setTickRate] = useState(0);
  const [lastTick, setLastTick] = useState(tick);
  const [lastTime, setLastTime] = useState(Date.now());

  const resonanceAvg = (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4;
  const cpuUsage = Math.min(100, processCount * 8 + entropy * 30);

  useEffect(() => {
    const now = Date.now();
    const deltaTime = (now - lastTime) / 1000;
    const deltaTicks = tick - lastTick;
    
    if (deltaTime > 0) {
      setTickRate(deltaTicks / deltaTime);
    }
    
    setLastTick(tick);
    setLastTime(now);
    
    const newMetric: PerformanceMetrics = {
      cpuUsage,
      memoryUsage,
      processCount,
      tickRate: deltaTicks / Math.max(0.1, deltaTime),
      entropy,
      health,
      resonanceAvg
    };
    
    setMetrics(prev => [...prev.slice(-29), newMetric]);
  }, [tick]);

  const getHealthColor = (val: number) => {
    if (val >= 80) return 'text-green-400';
    if (val >= 50) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getTrend = (current: number, history: number[]) => {
    if (history.length < 2) return null;
    const avg = history.slice(-5).reduce((a, b) => a + b, 0) / Math.min(5, history.length);
    if (current > avg * 1.1) return <TrendingUp className="w-3 h-3 text-green-400" />;
    if (current < avg * 0.9) return <TrendingDown className="w-3 h-3 text-red-400" />;
    return null;
  };

  return (
    <Card className="h-full bg-card/50 backdrop-blur-sm flex flex-col" data-testid="performance-dashboard">
      <CardHeader className="py-2 px-3 border-b border-border">
        <CardTitle className="text-xs font-mono uppercase tracking-wider flex items-center gap-2">
          <Activity className="w-3 h-3 text-primary" />
          PERFORMANCE
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-2 overflow-hidden">
        <div className="grid grid-cols-2 gap-2 text-[10px] font-mono">
          <div className="bg-background/50 rounded p-2">
            <div className="flex items-center gap-1 text-muted-foreground mb-1">
              <Cpu className="w-3 h-3" /> CPU
            </div>
            <div className={`text-lg font-bold ${getHealthColor(100 - cpuUsage)}`}>
              {cpuUsage.toFixed(0)}%
            </div>
          </div>
          
          <div className="bg-background/50 rounded p-2">
            <div className="flex items-center gap-1 text-muted-foreground mb-1">
              <MemoryStick className="w-3 h-3" /> MEM
            </div>
            <div className={`text-lg font-bold ${getHealthColor(100 - memoryUsage)}`}>
              {memoryUsage.toFixed(0)}%
            </div>
          </div>
          
          <div className="bg-background/50 rounded p-2">
            <div className="flex items-center gap-1 text-muted-foreground mb-1">
              <Zap className="w-3 h-3" /> TICK/s
            </div>
            <div className="text-lg font-bold text-cyan-400">
              {tickRate.toFixed(1)}
            </div>
          </div>
          
          <div className="bg-background/50 rounded p-2">
            <div className="flex items-center gap-1 text-muted-foreground mb-1">
              <Activity className="w-3 h-3" /> HEALTH
            </div>
            <div className={`text-lg font-bold ${getHealthColor(health * 100)}`}>
              {(health * 100).toFixed(0)}%
            </div>
          </div>
        </div>
        
        <div className="mt-2 h-16 relative bg-background/30 rounded overflow-hidden">
          <svg className="w-full h-full" preserveAspectRatio="none">
            {metrics.length > 1 && (
              <>
                <polyline
                  fill="none"
                  stroke="rgba(34, 197, 94, 0.5)"
                  strokeWidth="1"
                  points={metrics.map((m, i) => 
                    `${(i / 29) * 100}%,${100 - m.health * 100}%`
                  ).join(' ')}
                />
                <polyline
                  fill="none"
                  stroke="rgba(168, 85, 247, 0.5)"
                  strokeWidth="1"
                  points={metrics.map((m, i) => 
                    `${(i / 29) * 100}%,${m.entropy * 100}%`
                  ).join(' ')}
                />
              </>
            )}
          </svg>
          <div className="absolute bottom-0 left-0 text-[8px] text-green-400/60">health</div>
          <div className="absolute top-0 right-0 text-[8px] text-purple-400/60">entropy</div>
        </div>
        
        <div className="mt-2 grid grid-cols-4 gap-1 text-[9px]">
          <div className="text-center">
            <div className="text-muted-foreground">PROC</div>
            <div className="text-primary font-bold">{processCount}</div>
          </div>
          <div className="text-center">
            <div className="text-muted-foreground">ENT</div>
            <div className="text-purple-400 font-bold">{(entropy * 100).toFixed(0)}%</div>
          </div>
          <div className="text-center">
            <div className="text-muted-foreground">RES</div>
            <div className="text-cyan-400 font-bold">{resonanceAvg.toFixed(0)}</div>
          </div>
          <div className="text-center">
            <div className="text-muted-foreground">TICK</div>
            <div className="text-yellow-400 font-bold">{tick}</div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
