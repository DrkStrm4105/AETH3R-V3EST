import React, { useEffect, useState, useMemo } from 'react';
import { useSystemStore } from '@/stores/systemStore';

export const BioMonitor = () => {
  const { currentProphecy, status, entropy } = useSystemStore();
  
  // Estado local para animación
  const [pulseScale, setPulseScale] = useState(1);
  
  // 1. CALCULAR BIORRITMOS BASADOS EN LA PROFECÍA
  const bioMetrics = useMemo(() => {
    if (!currentProphecy) return { bpm: 60, color: '#00ffff', label: 'IDLE' };
    
    // Usamos el hash para generar números deterministas
    const hashVal = parseInt(currentProphecy.hash.substring(0, 2), 16);
    
    // BPM: Entre 60 y 140 dependiendo del hash
    const calculatedBPM = 60 + (hashVal % 80);
    
    // Color: Determinado por la entropía (Caos vs Orden)
    // Entropía Alta (>0.6) = Magenta/Rojo (Estrés)
    // Entropía Baja (<0.4) = Cian/Verde (Calma)
    let activeColor = '#00ffff'; // Default Cyan
    let stateLabel = 'LUCID';
    
    if (currentProphecy.entropy > 0.7) {
        activeColor = '#ff0055'; // Magenta Neon
        stateLabel = 'MANIC';
    } else if (currentProphecy.entropy < 0.3) {
        activeColor = '#00ffaa'; // Spring Green
        stateLabel = 'ZEN';
    } else {
        activeColor = '#aa00ff'; // Purple
        stateLabel = 'FLOW';
    }

    return { bpm: calculatedBPM, color: activeColor, label: stateLabel };
  }, [currentProphecy]);

  // 2. MOTOR DE LATIDOS (Heartbeat Engine)
  useEffect(() => {
    // Calculamos la duración del latido en ms (60000 / BPM)
    const beatDuration = 60000 / bioMetrics.bpm;
    
    const interval = setInterval(() => {
      // Sístole (Contracción)
      setPulseScale(1.15);
      setTimeout(() => setPulseScale(1), 150); // Diástole (Relajación)
    }, beatDuration);

    return () => clearInterval(interval);
  }, [bioMetrics.bpm]);

  return (
    <div className="absolute top-4 right-4 w-64 h-64 pointer-events-none select-none z-50">
      {/* HEADER VISUAL */}
      <div className="flex justify-between items-center mb-1 px-2 border-b border-white/10">
        <span className="text-[10px] font-mono text-gray-400">● BIO-MONITOR</span>
        <span className="text-[10px] font-mono" style={{ color: bioMetrics.color }}>
            {bioMetrics.label}
        </span>
      </div>

      {/* CÍRCULO PRINCIPAL (LATIDO) */}
      <div className="relative w-full h-full flex items-center justify-center">
        
        {/* Anillo Externo Estático */}
        <div className="absolute inset-4 border border-white/5 rounded-full border-dashed animate-[spin_10s_linear_infinite]" />
        
        {/* Anillo de Resonancia (Pulso) */}
        <div 
            className="absolute inset-8 rounded-full border-2 transition-all duration-300 ease-out"
            style={{
                borderColor: bioMetrics.color,
                transform: `scale(${pulseScale})`,
                opacity: 0.5 + (currentProphecy ? 0.3 : 0),
                boxShadow: `0 0 ${pulseScale * 20}px ${bioMetrics.color}40`
            }}
        />

        {/* NÚCLEO DE DATOS */}
        <div className="text-center z-10 font-mono">
            {/* Hash de la Profecía Activa (ADN del pensamiento) */}
            <div className="text-[10px] opacity-70 text-gray-400 mb-1">
                {currentProphecy ? 'CORTEX HASH' : 'NO SIGNAL'}
            </div>
            
            <div className="text-xs font-bold tracking-widest mb-2" style={{color: bioMetrics.color}}>
                {currentProphecy ? currentProphecy.hash.substring(0, 8).toUpperCase() : '------'}
            </div>

            {/* Estadísticas Vitales */}
            <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-[9px] text-gray-500 mt-2">
                <div className="text-right">BPM</div>
                <div className="text-left text-white">{bioMetrics.bpm}</div>
                
                <div className="text-right">ENT</div>
                <div className="text-left text-white">
                    {currentProphecy ? currentProphecy.entropy.toFixed(3) : '0.000'}
                </div>
            </div>
        </div>
      </div>
    </div>
  );
};
