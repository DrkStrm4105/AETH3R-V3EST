import { KernelState } from "@/lib/os/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Cpu, Activity, Zap, MoveUp, MoveDown, HelpCircle, HardDrive } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { formatTrit, decimalToTrits } from "@/lib/os/ternary";
import { useTernaryKernel } from "@/hooks/useTernaryKernel";

export function ProcessViewer({ kernel, ternary, driverStates, loopPhase }: { kernel: KernelState, ternary?: any, driverStates?: Record<string, 'IDLE' | 'BUSY'>, loopPhase?: string | null }) {
  const runningProcess = kernel.processes.find(p => p.id === kernel.cpu.runningProcessId);
  const DRIVERS = ['ConsoleInDriver', 'ConsoleOutDriver', 'GPTDriver', 'FileDriver'];

  // Semantic Transducer: ACTIVE mientras el loop simulado traduce un comando
  // (alguna fase activa o algún driver BUSY); IDLE en reposo. Es estado derivado
  // de la simulación local, NO del kernel real.
  const transducerActive = loopPhase != null || Object.values(driverStates ?? {}).some(s => s === 'BUSY');

  // Helper to render Spin Icon
  const renderSpin = (pid: number) => {
      if (kernel.architecture !== 'TERNARY' || !ternary) return null;
      
      const particle = ternary.quantumState.particles.find((p: any) => p.id === pid);
      if (!particle) return null;

      if (particle.spin === 1) return <MoveUp className="w-3 h-3 text-green-500" />;
      if (particle.spin === -1) return <MoveDown className="w-3 h-3 text-red-500" />;
      return <HelpCircle className="w-3 h-3 text-blue-400 animate-pulse" />; // Superposition
  };

  // Helper to render Entanglement Lines (Visual approximation)
  const renderEntanglements = () => {
      if (kernel.architecture !== 'TERNARY' || !ternary) return null;
      // In a real advanced UI, we'd use SVG overlay. 
      // For this list view, we'll just add an icon indicator for now.
      return null; 
  };

  return (
    <Card className="h-full flex flex-col bg-card/50 backdrop-blur-sm relative overflow-hidden">
      {/* Glitch Overlay for Entropy */}
      {kernel.architecture === 'TERNARY' && ternary?.quantumState.entropy > 50 && (
          <div className="absolute inset-0 pointer-events-none opacity-10 bg-red-500 mix-blend-overlay z-0 animate-pulse" />
      )}

      <CardHeader className="py-3 px-4 border-b border-border z-10">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4 text-primary" />
            NODO GESTOR DE DRIVERS
          </div>
          {kernel.architecture === 'TERNARY' && (
              <Badge variant="outline" className="text-[10px] border-primary/50 text-primary">
                  ENTROPY: {Math.floor(ternary.quantumState.entropy)}%
              </Badge>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-4 overflow-hidden flex flex-col gap-4 z-10">

        {/* DRIVERS — Nodo Gestor */}
        <div className="bg-background/50 border border-border rounded p-3">
          <div className="text-xs text-muted-foreground mb-2 flex items-center justify-between">
            <span className="flex items-center gap-2"><HardDrive className="w-3 h-3" /> DRIVERS <span className="text-[9px] text-muted-foreground/60 normal-case">(sim local)</span></span>
            {loopPhase && <span className="text-[10px] text-primary animate-pulse font-mono" data-testid="text-loop-phase">SIM ▸ {loopPhase}</span>}
          </div>
          <div className="space-y-1">
            {DRIVERS.map(d => {
              const st = driverStates?.[d] ?? 'IDLE';
              const busy = st === 'BUSY';
              return (
                <div key={d} className="flex items-center justify-between text-xs" data-testid={`driver-${d}`}>
                  <span className="flex items-center gap-2 font-mono">
                    <span className={`w-2 h-2 rounded-full ${busy ? 'bg-green-400 animate-pulse' : 'bg-muted-foreground/40'}`} />
                    {d}
                  </span>
                  <Badge variant="outline" className={`text-[10px] h-5 font-mono ${busy ? 'border-green-500/60 text-green-400' : 'border-border text-muted-foreground'}`}>
                    {st}
                  </Badge>
                </div>
              );
            })}
          </div>

          {/* Semantic Transducer state (IDLE/ACTIVE) */}
          <div className="mt-2 pt-2 border-t border-border/40 flex items-center justify-between text-xs" data-testid="field-semantic-transducer">
            <span className="flex items-center gap-2 font-mono">
              <span className={`w-2 h-2 rounded-full ${transducerActive ? 'bg-purple-400 animate-pulse' : 'bg-muted-foreground/40'}`} />
              Semantic Transducer
            </span>
            <Badge variant="outline" className={`text-[10px] h-5 font-mono ${transducerActive ? 'border-purple-500/60 text-purple-300' : 'border-border text-muted-foreground'}`}>
              {transducerActive ? 'ACTIVE' : 'IDLE'}
            </Badge>
          </div>
        </div>

        {/* CPU State */}
        <div className="bg-background/50 border border-border rounded p-3 relative">
          <div className="text-xs text-muted-foreground mb-2 flex justify-between">
            <span>CPU CORE 0 {kernel.architecture === 'TERNARY' ? '[BALANCED 3]' : ''}</span>
            <span>TICK: {kernel.tick}</span>
          </div>
          <div className="h-16 flex items-center justify-center border border-dashed border-border rounded relative overflow-hidden">
            <AnimatePresence mode="wait">
              {runningProcess ? (
                <motion.div
                  key={runningProcess.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  className="w-full h-full flex items-center justify-center bg-primary/10"
                >
                  <div className="text-center flex flex-col items-center">
                    <div className="font-bold text-primary flex items-center gap-2">
                        PID {runningProcess.id}
                        {renderSpin(runningProcess.id)}
                    </div>
                    <div className="text-xs text-muted-foreground">{runningProcess.name}</div>
                  </div>
                </motion.div>
              ) : (
                <motion.div 
                  key="idle"
                  initial={{ opacity: 0 }} 
                  animate={{ opacity: 1 }}
                  className="text-muted-foreground text-xs uppercase"
                >
                  Idle
                </motion.div>
              )}
            </AnimatePresence>
            
            {/* Scanline effect over CPU */}
            <div className="absolute inset-0 bg-gradient-to-b from-transparent via-primary/5 to-transparent animate-pulse pointer-events-none" />
          </div>
        </div>

        {/* Ready Queue */}
        <div className="flex-1">
          <div className="text-xs text-muted-foreground mb-2 flex items-center gap-2">
            <Activity className="w-3 h-3" />
            READY QUEUE
          </div>
          <div className="space-y-2">
            {kernel.scheduler.queue.map(pid => {
              const proc = kernel.processes.find(p => p.id === pid);
              if (!proc) return null;
              
              // Visualize Priority based on Architecture
              let priorityDisplay = `P${proc.priority}`;
              if (kernel.architecture === 'TERNARY') {
                  const trits = decimalToTrits(proc.priority, 3);
                  priorityDisplay = `T[${trits.map(formatTrit).join('')}]`;
              }

              // Check entanglement
              const particle = ternary?.quantumState.particles.find((p: any) => p.id === pid);
              const isEntangled = particle?.entangledWithId !== undefined;

              return (
                <div key={pid} className="flex items-center justify-between bg-muted/20 border border-border rounded p-2 text-xs relative overflow-hidden">
                  {/* Entanglement Connector Line Stub */}
                  {isEntangled && <div className="absolute left-0 top-0 bottom-0 w-1 bg-purple-500/50" />}

                  <div className="flex items-center gap-2 pl-2">
                    <div className="w-2 h-2 rounded-full" style={{ backgroundColor: proc.color }} />
                    <span className="font-bold">PID {pid}</span>
                    <span className="opacity-70">{proc.name}</span>
                    {renderSpin(pid)}
                    {isEntangled && <Zap className="w-3 h-3 text-purple-400" />}
                  </div>
                  <Badge variant="outline" className="text-[10px] h-5 border-border font-mono">
                      {priorityDisplay}
                  </Badge>
                </div>
              );
            })}
            {kernel.scheduler.queue.length === 0 && (
              <div className="text-xs text-muted-foreground italic text-center py-4">Queue Empty</div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
