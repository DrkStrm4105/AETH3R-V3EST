import { useEffect, useState, useRef } from "react";
import { KernelState } from "@/lib/os/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { BrainCircuit, Activity, Zap } from "lucide-react";
import { formatTrit, Trit } from "@/lib/os/ternary";
import { motion, AnimatePresence } from "framer-motion";

interface Signal {
  id: number;
  level: number;
  value: string;
  strength: number; // 0-100 (Persistencia)
  type: 'INFO' | 'WARN' | 'SHADOW';
}

export function SemanticTransducer({ kernel }: { kernel: KernelState }) {
  const [signals, setSignals] = useState<Signal[]>([]);
  const [shadowPool, setShadowPool] = useState<number>(0);
  const [semanticState, setSemanticState] = useState<string>("IDLE");
  
  // Ref to track last tick to detect changes
  const lastTickRef = useRef(kernel.tick);

  useEffect(() => {
    if (kernel.tick === lastTickRef.current) return;
    lastTickRef.current = kernel.tick;

    // 1. INPUT: Capture raw signals from Kernel State
    const newSignals: Signal[] = [];
    
    // Kha0z Protocol: Entropy from Trit Registers
    // -1 (Sombra) injects entropy, 0 (Kha0z) returns to infinite flow
    const entropy = kernel.architecture === 'TERNARY' 
      ? kernel.cpu.registers.S[0] === -1 ? 5 : 0
      : 0;
    
    // Kha0z decay: returning to infinite potential (not deletion)
    if (entropy > 0) {
        setShadowPool(prev => Math.min(prev + entropy, 100));
    } else {
        // Gradual return to Kha0z state (equilibrium around 0)
        setShadowPool(prev => Math.max(prev - 1, 0));
    }

    // Process Activity Signal
    if (kernel.cpu.runningProcessId !== null) {
      newSignals.push({
        id: Math.random(),
        level: 1,
        value: `PROC_ACT`,
        strength: 10,
        type: 'INFO'
      });
    }

    // Memory Pressure Signal
    const usedMem = kernel.memory.frames.filter(f => f.processId !== null).length;
    if (usedMem > 40) {
       newSignals.push({ id: Math.random(), level: 1, value: "MEM_PRESSURE", strength: 30, type: 'WARN' });
    }

    // 2. BUFFER & PERSISTENCE (Update existing signals)
    setSignals(prev => {
      let next = [...prev];
      
      // Decay existing
      next = next.map(s => ({ ...s, strength: s.strength - (kernel.architecture === 'TERNARY' ? 2 : 5) })); // Slower decay in Ternary (more "analog")
      
      // Merge new signals (reinforce existing)
      newSignals.forEach(ns => {
        const existing = next.find(s => s.value === ns.value);
        if (existing) {
          existing.strength = Math.min(existing.strength + ns.strength, 100);
          existing.id = Math.random(); // Refresh for animation key? No, keep stable? Let's refresh to show "pulse"
        } else {
          next.push(ns);
        }
      });
      
      // Filter dead signals
      return next.filter(s => s.strength > 0);
    });

  }, [kernel.tick, kernel.cpu.runningProcessId, kernel.memory, kernel.architecture]);

  // 3. TRANSLATION (Map Level 1 -> Level 2)
  useEffect(() => {
     // Calculate "Critical Mass"
     const mass = signals.reduce((acc, s) => acc + s.strength, 0);
     
     if (mass > 200) setSemanticState("SYSTEM_OVERLOAD");
     else if (mass > 100) setSemanticState("HIGH_COGNITION");
     else if (shadowPool > 50) setSemanticState("ENTROPY_LEAK");
     else if (mass > 20) setSemanticState("PROCESSING");
     else setSemanticState("IDLE");

  }, [signals, shadowPool]);

  return (
    <Card className="h-full flex flex-col bg-card/50 backdrop-blur-sm border-primary/20 overflow-hidden">
      <CardHeader className="py-2 px-4 border-b border-border/50 bg-muted/10">
        <CardTitle className="text-xs font-mono uppercase tracking-widest flex items-center justify-between text-muted-foreground">
          <div className="flex items-center gap-2">
            <BrainCircuit className="w-3 h-3 text-purple-400" />
            Semantic Transducer
          </div>
          <span className={semanticState === "ENTROPY_LEAK" ? "text-destructive animate-pulse" : "text-primary"}>
             [{semanticState}]
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-0 flex flex-col relative">
        
        {/* Layer 2: Meaning (Top) */}
        <div className="h-1/3 border-b border-border/30 p-2 relative">
             <div className="text-[9px] uppercase text-muted-foreground absolute top-1 right-2">L2: Meaning</div>
             <div className="flex items-center justify-center h-full">
                 <AnimatePresence mode="wait">
                    <motion.div 
                        key={semanticState}
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0 }}
                        className={`text-xl font-bold tracking-tighter ${
                            semanticState.includes("OVERLOAD") || semanticState.includes("LEAK") 
                            ? "text-destructive shadow-red-500/20 drop-shadow-lg" 
                            : "text-foreground"
                        }`}
                    >
                        {semanticState}
                    </motion.div>
                 </AnimatePresence>
             </div>
        </div>

        {/* Layer 1: Persistent Signals (Middle) */}
        <div className="flex-1 p-2 relative overflow-hidden">
             <div className="text-[9px] uppercase text-muted-foreground absolute top-1 right-2">L1: Persistence</div>
             <div className="flex flex-wrap content-start gap-2 pt-4">
                 {signals.filter(s => s.strength > 20).map(s => (
                     <div key={s.value} className="bg-primary/10 border border-primary/20 text-[10px] px-2 py-0.5 rounded-full flex items-center gap-1">
                        <Activity className="w-2 h-2" />
                        {s.value} 
                        <span className="opacity-50">{(s.strength/10).toFixed(0)}</span>
                     </div>
                 ))}
             </div>
             
             {/* Threshold Line */}
             <div className="absolute bottom-0 left-0 w-full h-px bg-gradient-to-r from-transparent via-primary/50 to-transparent" />
        </div>

        {/* Shadow Channel (Bottom Overlay) - Kha0z Protocol */}
        <div className="h-12 bg-black/40 border-t border-border/30 p-2 flex items-center gap-4 relative overflow-hidden">
             <div className="text-[9px] uppercase text-muted-foreground absolute top-1 right-2">
                Shadow Channel (-1) → Kha0z (0)
             </div>
             
             {/* Shadow Pool Visualizer */}
             <div className="flex-1 h-2 bg-muted/20 rounded-full overflow-hidden relative">
                 <motion.div 
                    className="h-full bg-destructive/60 blur-[2px]"
                    animate={{ width: `${shadowPool}%` }}
                 />
                 {/* Scanline noise on shadow */}
                 <div className="absolute inset-0 bg-[url('/noise.png')] opacity-20 mix-blend-overlay" />
             </div>
             <div className="text-xs font-mono text-destructive w-8 text-right">{shadowPool}%</div>
        </div>

        {/* Connection Lines (Decor) */}
        <svg className="absolute inset-0 pointer-events-none opacity-20" width="100%" height="100%">
            <line x1="50%" y1="33%" x2="50%" y2="66%" stroke="currentColor" strokeDasharray="2 2" />
        </svg>

      </CardContent>
    </Card>
  );
}
