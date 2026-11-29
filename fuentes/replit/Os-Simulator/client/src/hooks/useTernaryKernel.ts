import { useState, useCallback, useEffect } from 'react';
import { Trit, TritOps, formatTrit } from '@/lib/os/ternary';
import { KernelState } from '@/lib/os/types';

// Simplified Hook for Ternary Logic & Quantum Effects
export interface QuantumParticle {
  id: number;
  spin: Trit; // -1, 0, +1
  entangledWithId?: number;
}

export interface TernaryKernelState {
  bus: Trit[];
  entropy: number; // 0-100
  particles: QuantumParticle[];
  shadowChannel: Trit[]; // Residue/Error log
}

export function useTernaryKernel(kernel: KernelState) {
  const [quantumState, setQuantumState] = useState<TernaryKernelState>({
    bus: [0, 0, 0],
    entropy: 0,
    particles: [],
    shadowChannel: []
  });

  // Sync particles with kernel processes
  useEffect(() => {
    if (kernel.architecture !== 'TERNARY') return;

    setQuantumState(prev => {
      const currentPids = kernel.processes.map(p => p.id);
      
      // Update existing or add new particles based on processes
      const newParticles = kernel.processes.map(proc => {
        const existing = prev.particles.find(p => p.id === proc.id);
        if (existing) {
             // If process has explicit quantum state, sync it, else keep existing
             if (proc.quantum) {
                 return { ...existing, spin: proc.quantum.spin, entangledWithId: proc.quantum.entangledWith };
             }
             return existing;
        }
        // New particle default
        return { 
            id: proc.id, 
            spin: (Math.random() > 0.5 ? 1 : -1) as Trit, // Random init spin
            entangledWithId: undefined 
        };
      });

      return {
          ...prev,
          particles: newParticles
      };
    });
  }, [kernel.processes, kernel.architecture]);

  // Tick Logic: Bus Traffic, Entropy & Glitches
  useEffect(() => {
    if (kernel.architecture !== 'TERNARY') return;

    // Simulate Bus Activity based on running process
    const runningProc = kernel.processes.find(p => p.id === kernel.cpu.runningProcessId);
    let newBus: Trit[] = [0, 0, 0];
    
    if (runningProc) {
        // Generate activity based on spin
        const spin = runningProc.quantum?.spin || 0;
        newBus = [
            spin, 
            (Math.random() > 0.5 ? 1 : 0) as Trit, 
            (Math.random() > 0.8 ? -1 : 0) as Trit
        ];
    } else {
        // Idle noise
        newBus = [0, 0, 0];
    }

    // Shadow/Entropy Logic
    setQuantumState(prev => {
        let newEntropy = prev.entropy;
        // Entropy rises if negative spins active or error on bus
        if (newBus.includes(-1)) newEntropy += 0.5;
        // Entropy decays slowly
        newEntropy = Math.max(0, newEntropy - 0.1);
        
        // Cap at 100
        if (newEntropy > 100) newEntropy = 100;

        // Shadow Channel Log
        let newShadow = [...prev.shadowChannel];
        if (newBus.includes(-1) && Math.random() > 0.7) {
             newShadow.push(-1);
             if (newShadow.length > 20) newShadow.shift();
        }

        return {
            ...prev,
            bus: newBus,
            entropy: newEntropy,
            shadowChannel: newShadow
        };
    });

  }, [kernel.tick, kernel.architecture, kernel.cpu.runningProcessId]);

  // Effect: Apply Visual Glitches via CSS Variables
  useEffect(() => {
      if (kernel.architecture !== 'TERNARY') {
          document.documentElement.style.setProperty('--glitch-intensity', '0px');
          document.documentElement.style.setProperty('--chromatic-aberration', '0px');
          return;
      }

      const intensity = Math.floor(quantumState.entropy / 10); // 0-10px
      const aberration = Math.floor(quantumState.entropy / 20); // 0-5px
      
      document.documentElement.style.setProperty('--glitch-intensity', `${intensity}px`);
      document.documentElement.style.setProperty('--chromatic-aberration', `${aberration}px`);
      
  }, [quantumState.entropy, kernel.architecture]);

  // Actions
  const entangle = useCallback((id1: number, id2: number) => {
      setQuantumState(prev => {
          const p1 = prev.particles.find(p => p.id === id1);
          const p2 = prev.particles.find(p => p.id === id2);
          if (!p1 || !p2) return prev;

          return {
              ...prev,
              particles: prev.particles.map(p => {
                  if (p.id === id1) return { ...p, entangledWithId: id2, spin: 0 }; // Superposition when entangled start?
                  if (p.id === id2) return { ...p, entangledWithId: id1, spin: 0 };
                  return p;
              })
          };
      });
  }, []);

  const measure = useCallback((id: number) => {
      setQuantumState(prev => {
          const p = prev.particles.find(p => p.id === id);
          if (!p) return prev;
          
          // Collapse to +1 or -1
          const outcome = Math.random() > 0.5 ? 1 : -1;
          
          // If entangled, collapse partner too
          let newParticles = prev.particles.map(part => {
              if (part.id === id) return { ...part, spin: outcome as Trit };
              if (part.id === p.entangledWithId) return { ...part, spin: (outcome * -1) as Trit }; // Anti-correlated
              return part;
          });
          
          return { ...prev, particles: newParticles };
      });
  }, []);

  const demo = useCallback(() => {
     // Trigger some random entanglements and spins
     setQuantumState(prev => ({
         ...prev,
         entropy: Math.min(prev.entropy + 20, 100),
         bus: [1, -1, 0]
     }));
     
     setTimeout(() => {
         setQuantumState(prev => ({ ...prev, bus: [0, 0, 0] }));
     }, 500);
  }, []);

  // Inject Noise: sube entropía manualmente (Kha0z manifestándose)
  const injectNoise = useCallback((amount = 25) => {
      setQuantumState(prev => {
          let newShadow: Trit[] = [...prev.shadowChannel, -1 as Trit, -1 as Trit];
          if (newShadow.length > 20) newShadow = newShadow.slice(-20);
          return {
              ...prev,
              entropy: Math.min(prev.entropy + amount, 100),
              bus: [-1 as Trit, (Math.random() > 0.5 ? 1 : -1) as Trit, -1 as Trit],
              shadowChannel: newShadow
          };
      });
  }, []);

  return {
    quantumState,
    entangle,
    measure,
    demo,
    injectNoise
  };
}
