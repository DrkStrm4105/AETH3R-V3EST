import { motion } from 'framer-motion';
import { Coins, Flame, TrendingUp, Cog, Zap } from 'lucide-react';

interface Gear {
  name: string;
  value: number;
  ratio: number;
}

interface WalletProps {
  aenergy: number;
  stress: number;
  status: string;
  totalMined?: number;
  totalBurned?: number;
  gears?: Record<string, Gear>;
  tick?: number;
  base?: number;
}

export function WalletWindow({
  aenergy = 0,
  stress = 0,
  status = 'IDLE',
  totalMined = 0,
  totalBurned = 0,
  gears = {},
  tick = 0,
  base = 17
}: WalletProps) {
  const isMining = status === 'MINING' || status === 'RESONANT';
  const isStressed = stress > 5;
  
  const statusColor = {
    'MINING': 'text-yellow-400',
    'RESONANT': 'text-cyan-400',
    'IDLE': 'text-green-400',
    'STRESSED': 'text-red-400',
    'BURNING': 'text-orange-500'
  }[status] || 'text-gray-400';

  const gearEntries = Object.entries(gears);

  return (
    <div className="font-mono text-xs space-y-3 p-2" data-testid="wallet-window">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <motion.div
            animate={isMining ? { rotate: 360 } : {}}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            <Coins className="w-5 h-5 text-yellow-400" />
          </motion.div>
          <span className="text-lg font-bold text-yellow-400" data-testid="text-aenergy-balance">
            Æ{aenergy.toFixed(4)}
          </span>
        </div>
        <span className={`px-2 py-0.5 rounded text-[10px] uppercase ${statusColor} bg-black/50 border border-current`} data-testid="status-wallet">
          {status}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2 text-green-300/80">
        <div className="flex items-center gap-1">
          <TrendingUp className="w-3 h-3 text-green-400" />
          <span data-testid="text-total-mined">Minado: Æ{totalMined.toFixed(2)}</span>
        </div>
        <div className="flex items-center gap-1">
          <Flame className="w-3 h-3 text-orange-400" />
          <span data-testid="text-total-burned">Quemado: Æ{totalBurned.toFixed(2)}</span>
        </div>
      </div>

      <div className={`flex items-center gap-2 ${isStressed ? 'text-red-400 animate-pulse' : 'text-green-300/60'}`}>
        <Zap className="w-3 h-3" />
        <span data-testid="text-stress-level">Estrés: {stress.toFixed(1)}</span>
        <div className="flex-1 h-1 bg-black/50 rounded overflow-hidden">
          <motion.div 
            className={`h-full ${isStressed ? 'bg-red-500' : 'bg-green-500'}`}
            initial={{ width: 0 }}
            animate={{ width: `${Math.min(stress * 10, 100)}%` }}
          />
        </div>
      </div>

      <div className="border-t border-green-500/20 pt-2">
        <div className="flex items-center gap-2 mb-2 text-cyan-400">
          <Cog className="w-4 h-4" />
          <span>ENGRANAJES CHRONOS</span>
          <span className="ml-auto text-green-300/60" data-testid="text-base">Base: {base}</span>
        </div>
        
        {gearEntries.length > 0 ? (
          <div className="grid grid-cols-3 gap-1">
            {gearEntries.map(([name, gear]) => (
              <motion.div
                key={name}
                className="flex flex-col items-center p-1 bg-black/30 rounded border border-green-500/20"
                animate={{ rotate: tick % 60 === 0 ? [0, 10, 0] : 0 }}
              >
                <motion.div
                  animate={{ rotate: gear.value * 30 }}
                  transition={{ duration: 0.3 }}
                >
                  <Cog className="w-4 h-4 text-cyan-400/70" />
                </motion.div>
                <span className="text-[8px] text-green-300/60 uppercase">{name}</span>
                <span className="text-[10px] text-cyan-300">{gear.value}</span>
              </motion.div>
            ))}
          </div>
        ) : (
          <div className="text-center text-green-300/40 py-2">
            <div className="flex justify-center gap-2">
              {['SEC', 'MIN', 'HOUR'].map((g, i) => (
                <motion.div
                  key={g}
                  className="flex flex-col items-center"
                  animate={{ rotate: [0, 360] }}
                  transition={{ duration: 3 + i, repeat: Infinity, ease: "linear" }}
                >
                  <Cog className="w-5 h-5 text-cyan-500/50" />
                  <span className="text-[8px] mt-1">{g}</span>
                </motion.div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="text-center text-[10px] text-green-300/40" data-testid="text-tick">
        TICK #{tick}
      </div>
    </div>
  );
}

export default WalletWindow;
