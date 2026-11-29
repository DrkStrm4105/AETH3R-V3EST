import { KernelState } from "@/lib/os/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { HardDrive } from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { formatTryte, TRIT_NAMES, Trit } from "@/lib/os/ternary";
import { useState, useEffect } from "react";

interface ActiveProcess {
  id: number;
  name: string;
  state: string;
  type: 'standard' | 'return_node';
  energy: number;
  entangled_with: number | null;
}

interface MemoryMapProps {
  kernel: KernelState;
  banachTarskiAnimation?: boolean;
  diracPool?: number;
  particles?: Array<{
    id: number;
    spin: number;
    entangledWithId?: number;
    type?: 'process' | 'return_node';
  }>;
  isBreathing?: boolean;
  activeProcesses?: ActiveProcess[];
  entropy?: number;
  polarityFlash?: 0 | 1 | -1;
  onInjectNoise?: () => void;
}

export function MemoryMap({ kernel, banachTarskiAnimation, diracPool, particles = [], isBreathing = false, activeProcesses = [], entropy = 0, polarityFlash = 0, onInjectNoise }: MemoryMapProps) {
  const { memory, processes, architecture, systemRadius, scaleLevel, baseMode, baseN } = kernel;
  
  // Calculate stats
  const usedFrames = memory.frames.filter(f => f.processId !== null).length;
  const utilization = Math.round((usedFrames / memory.totalFrames) * 100);
  
  // Protocolo de Fuga: Visualización Dimensional
  const isSpherical = baseN === 3; // Base 3 = Proyección esférica
  const isCubic = baseN === 10; // Base 10 = Cubo 10x10x10
  
  // Scaling Fractal: Zoom basado en el radio del sistema
  const getGridCols = () => {
    if (isSpherical) return 'grid-cols-10';
    if (isCubic) return 'grid-cols-10';
    if (systemRadius >= 100) return 'grid-cols-16';
    if (systemRadius >= 10) return 'grid-cols-12';
    return 'grid-cols-8';
  };
  
  const getCellSize = () => {
    if (isSpherical) return 'w-3 h-3 text-[6px]';
    if (isCubic) return 'w-2 h-2 text-[5px]';
    if (systemRadius >= 100) return 'w-2 h-2 text-[5px]';
    if (systemRadius >= 10) return 'w-3 h-3 text-[6px]';
    return 'w-4 h-4 text-[8px]';
  };
  
  const getScaleColor = () => {
    if (systemRadius >= 100) return 'text-purple-400';  // Cósmico
    if (systemRadius >= 10) return 'text-orange-400';   // Sistémico
    return 'text-cyan-400';                              // Cuántico
  };
  
  // Mapeo esférico: frame index → posición en esfera
  const getSphericalPosition = (index: number, total: number, polarity: Trit | undefined) => {
    if (!isSpherical) return {};
    
    // Latitud: basada en polaridad
    // +1 = polo norte (top), 0 = ecuador (center), -1 = polo sur (bottom)
    const latBase = polarity === 1 ? -60 : polarity === -1 ? 60 : 0;
    const latVariation = (Math.sin(index * 0.5) * 20); // Variación aleatoria
    const latitude = latBase + latVariation;
    
    // Longitud: distribuida uniformemente
    const longitude = (index / total) * 360;
    
    // Radio: 1 (superficie de la esfera)
    const radius = 100;
    
    // Convertir a coordenadas 3D
    const latRad = (latitude * Math.PI) / 180;
    const lonRad = (longitude * Math.PI) / 180;
    
    const x = radius * Math.cos(latRad) * Math.cos(lonRad);
    const y = radius * Math.sin(latRad);
    const z = radius * Math.cos(latRad) * Math.sin(lonRad);
    
    return {
      transform: `translate3d(${x}px, ${y}px, ${z}px) rotateY(${longitude}deg)`,
      position: 'absolute' as const,
      left: '50%',
      top: '50%',
    };
  };
  
  // Mapeo cúbico: frame index → posición en cubo 10x10x10
  // Representa el espacio decimal completo: 10 dimensiones por eje
  const getCubicCoords = (index: number) => {
    const cubeSize = 10;
    const cellSpacing = 10; // pixels entre celdas
    const cubeHalfSize = (cubeSize * cellSpacing) / 2;
    
    // Índice → coordenadas 3D (x, y, z)
    const ix = index % cubeSize;
    const iy = Math.floor(index / cubeSize) % cubeSize;
    const iz = Math.floor(index / (cubeSize * cubeSize));
    
    // Centrar el cubo
    const x = ix * cellSpacing - cubeHalfSize;
    const y = iy * cellSpacing - cubeHalfSize;
    const z = iz * cellSpacing - cubeHalfSize;
    
    return { x, y, z, ix, iy, iz };
  };

  const containerStyle = (isSpherical || isCubic) ? {
    perspective: '800px',
    perspectiveOrigin: '50% 50%',
  } : {};

  return (
    <Card className="h-full flex flex-col bg-card/50 backdrop-blur-sm relative overflow-hidden">
      {/* Glitch Overlay — entropía manifiesta el trit -1 (rojo/violeta errático). Umbral >60% (spec). */}
      {entropy > 60 && (
        <>
          <div
            className="absolute inset-0 pointer-events-none z-20 mix-blend-screen bg-red-600 animate-pulse"
            style={{ opacity: Math.min(0.04 + (entropy / 100) * 0.22, 0.26) }}
          />
          <div
            className="absolute inset-0 pointer-events-none z-20 mix-blend-screen bg-fuchsia-600"
            style={{ opacity: Math.min((entropy / 100) * 0.18, 0.2), transform: `translateX(${(entropy % 7) - 3}px)` }}
          />
        </>
      )}

      {/* Flash de polaridad: +1 verde (orden) / -1 rojo (caos) */}
      {polarityFlash !== 0 && (
        <div
          className={`absolute inset-0 pointer-events-none z-30 ${polarityFlash === 1 ? 'bg-green-400' : 'bg-red-500'}`}
          style={{ opacity: 0.18, animation: 'pulse 0.7s ease-out' }}
          data-testid="overlay-polarity-flash"
        />
      )}

      <CardHeader className="py-3 px-4 border-b border-border z-10">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center justify-between w-full">
          <div className="flex items-center gap-2">
             <HardDrive className="w-4 h-4 text-primary" />
             {architecture === 'TERNARY' ? 'Ternary Memory Core' : 'Memory Map'}
             {isSpherical && <span className="text-[10px] text-purple-400">🌐 SPHERE</span>}
             {isCubic && <span className="text-[10px] text-orange-400">🧊 CUBE 10³</span>}
          </div>
          <span className="text-xs font-normal flex items-center gap-2">
            <span className={getScaleColor()}>R={systemRadius}</span>
            <span className="text-primary">{utilization}%</span>
            {onInjectNoise && (
              <button
                onClick={onInjectNoise}
                data-testid="button-inject-noise"
                className="ml-1 px-2 py-0.5 rounded border border-red-500/50 text-red-400 hover:bg-red-500/10 text-[10px] uppercase tracking-wider transition-colors"
              >
                Inject Noise
              </button>
            )}
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-4 overflow-y-auto">
        {/* Scale Level Badge */}
        {architecture === 'TERNARY' && (
          <div className={`mb-2 text-center text-xs font-mono ${getScaleColor()} uppercase tracking-widest`}>
            ◈ {scaleLevel} ◈
          </div>
        )}
        
        <div 
          className={`${(isSpherical || isCubic) ? "relative h-64 transform-gpu" : `grid ${getGridCols()} gap-0.5 transition-all duration-500`} ${banachTarskiAnimation ? 'banach-active' : ''} ${isBreathing ? 'breathing-active' : ''}`}
          style={containerStyle}
        >
          {/* CUBE 10x10x10 Visualization - Espacio Decimal Sistémico */}
          {isCubic && (
            <div className="absolute inset-0 flex items-center justify-center">
              <div 
                className="relative transform-gpu"
                style={{
                  width: '120px',
                  height: '120px',
                  transformStyle: 'preserve-3d',
                  animation: 'cubeSpin 20s linear infinite',
                }}
              >
                {memory.frames.slice(0, 1000).map((frame, idx) => {
                  const proc = processes.find(p => p.id === frame.processId);
                  const isUsed = frame.processId !== null;
                  
                  if (frame.isPhantom) return null;
                  
                  const { x, y, z, ix, iy, iz } = getCubicCoords(idx);
                  
                  // Color basado en la polaridad ternaria o proceso
                  let bgColor = 'rgba(80, 80, 120, 0.15)';
                  let glowColor = 'transparent';
                  
                  if (architecture === 'TERNARY' && frame.trits) {
                    const dominantTrit = frame.polarity ?? frame.trits[0];
                    if (dominantTrit === 0) {
                      bgColor = 'rgba(255, 255, 255, 0.5)';
                      glowColor = 'rgba(255, 255, 255, 0.3)';
                    } else if (dominantTrit === 1) {
                      bgColor = isUsed ? (proc?.color || 'rgba(6, 182, 212, 0.8)') : 'rgba(6, 182, 212, 0.4)';
                      glowColor = 'rgba(6, 182, 212, 0.2)';
                    } else if (dominantTrit === -1) {
                      bgColor = isUsed ? (proc?.color || 'rgba(236, 72, 153, 0.8)') : 'rgba(236, 72, 153, 0.4)';
                      glowColor = 'rgba(236, 72, 153, 0.2)';
                    }
                  } else if (isUsed) {
                    bgColor = proc?.color || 'rgba(100, 200, 100, 0.7)';
                    glowColor = 'rgba(100, 200, 100, 0.2)';
                  }

                  return (
                    <div
                      key={frame.id}
                      className="absolute w-2 h-2 rounded-[2px]"
                      style={{
                        transform: `translate3d(${x}px, ${y}px, ${z}px)`,
                        backgroundColor: bgColor,
                        boxShadow: isUsed ? `0 0 4px ${glowColor}` : 'none',
                        opacity: isUsed ? 1 : 0.25,
                        left: '50%',
                        top: '50%',
                        marginLeft: '-4px',
                        marginTop: '-4px',
                      }}
                      title={`[${iz},${iy},${ix}] Frame ${frame.id}: ${isUsed ? proc?.name : 'FREE'}`}
                    />
                  );
                })}
                
                {/* Return Nodes as Golden Spheres - El sistema "paga" su deuda energética */}
                {activeProcesses.filter(p => p.type === 'return_node').map((rn, idx) => {
                  // Distribute golden nodes in orbit around the cube
                  const angle = (idx / Math.max(1, activeProcesses.filter(p => p.type === 'return_node').length)) * Math.PI * 2;
                  const orbitRadius = 70;
                  const gx = Math.cos(angle) * orbitRadius;
                  const gy = Math.sin(angle * 0.5) * 20;
                  const gz = Math.sin(angle) * orbitRadius;
                  
                  return (
                    <div
                      key={`rn-${rn.id}`}
                      className="absolute w-4 h-4 rounded-full animate-pulse"
                      style={{
                        transform: `translate3d(${gx}px, ${gy}px, ${gz}px)`,
                        background: 'radial-gradient(circle at 30% 30%, #ffd700, #b8860b, #8b6914)',
                        boxShadow: '0 0 15px rgba(255, 215, 0, 0.8), 0 0 30px rgba(255, 215, 0, 0.4), 0 0 45px rgba(255, 215, 0, 0.2)',
                        left: '50%',
                        top: '50%',
                        marginLeft: '-8px',
                        marginTop: '-8px',
                      }}
                      title={`⚖ ${rn.name} | Energy: ${rn.energy} | Entangled: ${rn.entangled_with}`}
                    />
                  );
                })}
                
                {/* Ejes del cubo para orientación */}
                <div className="absolute w-full h-0.5 bg-red-500/30" style={{ transform: 'translateZ(0) translateY(50px)', left: 0, top: '50%' }} />
                <div className="absolute w-0.5 h-full bg-green-500/30" style={{ transform: 'translateZ(0) translateX(50px)', left: '50%', top: 0 }} />
              </div>
            </div>
          )}
          
          {isSpherical && (
            <div 
              className="absolute inset-0 transform-gpu transition-transform duration-1000"
              style={{
                transformStyle: 'preserve-3d',
                animation: 'sphereSpin 20s linear infinite',
              }}
            >
              {memory.frames.map((frame) => {
                const proc = processes.find(p => p.id === frame.processId);
                const isUsed = frame.processId !== null;
                
                // === FÍSICA DE FUGA: MODO PHANTOM ===
                // Los bloques PHANTOM no se renderizan en la esfera (son invisibles)
                if (frame.isPhantom) {
                  return null;
                }
                
                // Kha0z Protocol Visualization
                let bgColor = 'transparent';
                let textColor = 'text-muted-foreground/20';
                let extraClasses = '';
                
                if (architecture === 'TERNARY' && frame.trits) {
                  const dominantTrit = frame.polarity ?? frame.trits[0];
                  
                  if (dominantTrit === 0) {
                    bgColor = 'rgba(255, 255, 255, 0.25)';
                    textColor = 'text-white/80';
                    extraClasses = 'animate-pulse';
                  } else if (dominantTrit === 1) {
                    bgColor = isUsed ? proc?.color || '#06b6d4' : 'rgba(6, 182, 212, 0.5)';
                    textColor = 'text-cyan-100';
                  } else if (dominantTrit === -1) {
                    bgColor = isUsed ? proc?.color || '#ec4899' : 'rgba(236, 72, 153, 0.5)';
                    textColor = 'text-pink-100';
                  }
                } else if (isUsed) {
                  bgColor = proc?.color || 'transparent';
                  textColor = 'text-black';
                }

                return (
                  <div
                    key={frame.id}
                    className={`${getCellSize()} rounded-full border border-white/30 flex items-center justify-center font-mono font-bold ${textColor} ${extraClasses} backdrop-blur-sm`}
                    style={{
                      ...getSphericalPosition(frame.id, memory.totalFrames, frame.polarity),
                      backgroundColor: bgColor,
                      opacity: isUsed ? 0.9 : 0.5,
                    }}
                    title={`Frame ${frame.id}: ${frame.processId ?? 'FREE'}`}
                  >
                    {frame.content.substring(0, 1)}
                  </div>
                );
              })}
              
              {/* Return Nodes as Golden Spheres orbiting the main sphere */}
              {activeProcesses.filter(p => p.type === 'return_node').map((rn, idx) => {
                const totalRn = activeProcesses.filter(p => p.type === 'return_node').length;
                const angle = (idx / Math.max(1, totalRn)) * Math.PI * 2;
                const orbitRadius = 120;
                const gx = Math.cos(angle) * orbitRadius;
                const gy = Math.sin(angle * 0.3) * 30;
                const gz = Math.sin(angle) * orbitRadius;
                
                return (
                  <div
                    key={`sphere-rn-${rn.id}`}
                    className="absolute w-5 h-5 rounded-full"
                    style={{
                      transform: `translate3d(${gx}px, ${gy}px, ${gz}px)`,
                      background: 'radial-gradient(circle at 30% 30%, #ffd700, #b8860b, #8b6914)',
                      boxShadow: '0 0 20px rgba(255, 215, 0, 0.9), 0 0 40px rgba(255, 215, 0, 0.5), 0 0 60px rgba(255, 215, 0, 0.3)',
                      left: '50%',
                      top: '50%',
                      marginLeft: '-10px',
                      marginTop: '-10px',
                      animation: 'goldenPulse 2s ease-in-out infinite',
                    }}
                    title={`⚖ RETURN NODE: ${rn.name} | Energy: ${rn.energy}`}
                  />
                );
              })}
            </div>
          )}
          
          {!isSpherical && !isCubic && memory.frames.map((frame) => {
            const proc = processes.find(p => p.id === frame.processId);
            const isUsed = frame.processId !== null;
            
            // === FÍSICA DE FUGA: MODO PHANTOM ===
            // Si el bloque es PHANTOM, renderizar como hueco vacío (invisible al radar)
            if (frame.isPhantom) {
              return (
                <div 
                  key={frame.id}
                  className="aspect-square border border-dashed border-purple-500/20 rounded-[1px] bg-transparent"
                  title={`Frame ${frame.id}: [PHANTOM - Dimensión 11]`}
                  data-testid={`memory-frame-phantom-${frame.id}`}
                />
              );
            }
            
            // Kha0z Protocol Visualization
            let bgColor = 'transparent';
            let textColor = 'text-muted-foreground/20';
            let extraClasses = '';
            
            if (architecture === 'TERNARY' && frame.trits) {
              const dominantTrit = frame.polarity ?? frame.trits[0];
              
              if (dominantTrit === 0) {
                bgColor = 'rgba(255, 255, 255, 0.15)';
                textColor = 'text-white/60';
                extraClasses = 'animate-pulse';
              } else if (dominantTrit === 1) {
                bgColor = isUsed ? proc?.color || '#06b6d4' : 'rgba(6, 182, 212, 0.3)';
                textColor = 'text-cyan-100';
              } else if (dominantTrit === -1) {
                bgColor = isUsed ? proc?.color || '#ec4899' : 'rgba(236, 72, 153, 0.3)';
                textColor = 'text-pink-100';
              }
            } else if (isUsed) {
              bgColor = proc?.color || 'transparent';
              textColor = 'text-black';
            }

            return (
              <TooltipProvider key={frame.id}>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <div 
                      className={`
                        aspect-square border rounded-[1px] ${getCellSize()} flex items-center justify-center font-mono cursor-help transition-all duration-500
                        ${isUsed ? 'border-transparent font-bold' : 'border-border/40'}
                        ${architecture === 'TERNARY' && isUsed ? 'font-black tracking-tighter' : ''}
                        ${textColor} ${extraClasses}
                      `}
                      style={{ 
                        backgroundColor: bgColor,
                        opacity: isUsed ? 0.9 : 1
                      }}
                    >
                      {frame.content}
                    </div>
                  </TooltipTrigger>
                  <TooltipContent className="font-mono text-xs p-2 bg-popover border-border">
                    <p>Frame: 0x{frame.id.toString(16).toUpperCase().padStart(2, '0')}</p>
                    <p>PID: {frame.processId ?? 'FREE'}</p>
                    <p>Data: {frame.content}</p>
                    {architecture === 'TERNARY' && frame.trits && (
                        <p>Trits: {formatTryte(frame.trits)}</p>
                    )}
                  </TooltipContent>
                </Tooltip>
              </TooltipProvider>
            );
          })}
        </div>
        
        {/* POST-0Z: Return Nodes Visualization (Golden Orbs) */}
        {particles.filter(p => p.type === 'return_node').length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2 justify-center" data-testid="return-nodes-container">
            {particles.filter(p => p.type === 'return_node').map(node => (
              <div 
                key={node.id}
                className="relative"
                title={`Return Node ${node.id} ↔ Process ${node.entangledWithId}`}
              >
                <div 
                  className="w-6 h-6 rounded-full animate-pulse shadow-lg"
                  style={{
                    background: 'radial-gradient(circle at 30% 30%, #ffd700, #b8860b)',
                    boxShadow: '0 0 15px rgba(255, 215, 0, 0.6), 0 0 30px rgba(255, 215, 0, 0.3)',
                  }}
                />
                <div 
                  className="absolute inset-0 rounded-full animate-ping opacity-30"
                  style={{ backgroundColor: '#ffd700' }}
                />
                <div className="text-[8px] text-center text-amber-300 font-mono mt-1">
                  Σ0
                </div>
              </div>
            ))}
          </div>
        )}
        
        <style dangerouslySetInnerHTML={{__html: `
          @keyframes sphereSpin {
            from { transform: rotateY(0deg) rotateX(15deg); }
            to { transform: rotateY(360deg) rotateX(15deg); }
          }
          @keyframes cubeSpin {
            0% { transform: rotateY(0deg) rotateX(-25deg); }
            25% { transform: rotateY(90deg) rotateX(-20deg); }
            50% { transform: rotateY(180deg) rotateX(-25deg); }
            75% { transform: rotateY(270deg) rotateX(-20deg); }
            100% { transform: rotateY(360deg) rotateX(-25deg); }
          }
          @keyframes sphereBreathing {
            0%, 100% { transform: rotateY(0deg) rotateX(15deg) scale(1); }
            50% { transform: rotateY(180deg) rotateX(15deg) scale(1.1); }
          }
          @keyframes goldenPulse {
            0%, 100% { 
              opacity: 0.9;
              box-shadow: 0 0 20px rgba(255, 215, 0, 0.9), 0 0 40px rgba(255, 215, 0, 0.5);
            }
            50% { 
              opacity: 1;
              box-shadow: 0 0 40px rgba(255, 215, 0, 1), 0 0 80px rgba(255, 215, 0, 0.8);
            }
          }
          @keyframes phantomPulse {
            0%, 100% { opacity: 0.1; }
            50% { opacity: 0.3; }
          }
          @keyframes banachSplit {
            0% { transform: scale(1); }
            25% { transform: scale(0.8) rotate(45deg); }
            50% { transform: scale(0.5) rotate(180deg); opacity: 0.5; }
            75% { transform: scale(0.8) rotate(270deg); }
            100% { transform: scale(1) rotate(360deg); }
          }
          @keyframes breathingGlow {
            0%, 100% { box-shadow: 0 0 20px rgba(0, 255, 255, 0.3); }
            50% { box-shadow: 0 0 40px rgba(168, 85, 247, 0.5); }
          }
          .banach-active {
            animation: banachSplit 2s ease-in-out;
          }
          .breathing-active {
            animation: sphereBreathing 4s ease-in-out infinite, breathingGlow 4s ease-in-out infinite;
          }
        `}} />
        
        {/* MAR DE DIRAC indicator */}
        {diracPool !== undefined && diracPool > 0 && (
          <div 
            className="absolute bottom-2 right-2 bg-purple-900/80 border border-purple-500/50 rounded px-2 py-1"
            data-testid="dirac-pool-indicator"
          >
            <div className="text-[10px] text-purple-300 font-mono">
              E=-mc² <span className="text-purple-400 font-bold">{diracPool.toFixed(1)}</span>
            </div>
          </div>
        )}
        
        <div className="mt-4 space-y-2">
          {architecture === 'TERNARY' && (
            <div className="mb-3 pb-3 border-b border-border/30">
              <div className="text-xs font-mono text-muted-foreground uppercase mb-2">
                Kha0z Protocol {isSpherical && '• Spherical Projection'}
              </div>
              <div className="flex flex-wrap gap-3 text-[10px]">
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-white/20 animate-pulse" />
                  <span className="opacity-80">0 = Kha0z {isSpherical && '(Center)'}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-cyan-500" />
                  <span className="opacity-80">+ = Orden {isSpherical && '(North)'}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-pink-500" />
                  <span className="opacity-80">- = Sombra {isSpherical && '(South)'}</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-full" style={{background: 'radial-gradient(circle at 30% 30%, #ffd700, #b8860b)'}} />
                  <span className="opacity-80 text-amber-400">⚖ = Return Node</span>
                </div>
              </div>
            </div>
          )}
          
          <div className="text-xs font-mono text-muted-foreground uppercase">Allocation Legend</div>
          <div className="flex flex-wrap gap-2">
            {processes.map(p => (
              <div key={p.id} className="flex items-center gap-1.5 text-[10px]">
                <div className="w-2 h-2 rounded-full" style={{ backgroundColor: p.color }} />
                <span className="opacity-80">{p.name}</span>
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
