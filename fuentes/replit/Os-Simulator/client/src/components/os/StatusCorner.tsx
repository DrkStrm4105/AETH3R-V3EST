import { motion } from 'framer-motion';
import { Brain, Heart, HardDrive, Thermometer } from 'lucide-react';

interface StatusCornerProps {
  sinapsis: number;
  prana: number;
  mnemosyne: number;
  temp: number;
}

export function StatusCorner({ sinapsis, prana, mnemosyne, temp }: StatusCornerProps) {
  const getTempLabel = () => {
    if (temp >= 111) return '!!FIEBRE!!';
    if (temp >= 60) return 'FIEBRE';
    return 'TEMP';
  };

  const getTempColor = () => {
    if (temp >= 111) return 'text-red-500 animate-pulse';
    if (temp >= 60) return 'text-orange-400';
    return 'text-green-400';
  };

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed bottom-4 right-4 z-50 bg-black/80 backdrop-blur-sm border border-green-900/50 rounded-lg p-3 font-mono text-xs"
      data-testid="status-corner"
    >
      <div className="flex flex-col gap-2">
        <StatusRow 
          icon={<Brain size={14} />}
          label="SINAPSIS"
          value={`${sinapsis}%`}
          description="Conexión neural bio-tech"
          color="text-purple-400"
        />
        <StatusRow 
          icon={<Heart size={14} />}
          label="PRANA"
          value={`${prana}%`}
          description="Energía vital del sistema"
          color="text-pink-400"
        />
        <StatusRow 
          icon={<HardDrive size={14} />}
          label="MNEMOSYNE"
          value={`${mnemosyne}%`}
          description="Memoria cristalizada activa"
          color="text-cyan-400"
        />
        <StatusRow 
          icon={<Thermometer size={14} />}
          label={getTempLabel()}
          value={`${Math.round(temp)}°`}
          description="Temperatura termodinámica"
          color={getTempColor()}
          isAlert={temp >= 60}
        />
      </div>
    </motion.div>
  );
}

interface StatusRowProps {
  icon: React.ReactNode;
  label: string;
  value: string;
  description: string;
  color: string;
  isAlert?: boolean;
}

function StatusRow({ icon, label, value, description, color, isAlert }: StatusRowProps) {
  return (
    <motion.div 
      className={`flex items-center gap-2 ${color} group relative`}
      animate={isAlert ? { scale: [1, 1.02, 1] } : {}}
      transition={isAlert ? { duration: 0.5, repeat: Infinity } : {}}
    >
      {icon}
      <div className="flex flex-col">
        <div className="flex items-center gap-2">
          <span className="text-[10px] opacity-70 w-20">{label}</span>
          <span className="font-bold">{value}</span>
        </div>
      </div>
      <div className="absolute left-full ml-2 bg-black/90 border border-green-900/50 rounded px-2 py-1 text-[9px] text-green-300/70 whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
        {description}
      </div>
    </motion.div>
  );
}

export default StatusCorner;
