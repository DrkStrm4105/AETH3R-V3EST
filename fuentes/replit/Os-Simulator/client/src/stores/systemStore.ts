import { create } from 'zustand';

interface Prophecy {
  text: string;
  hash: string;
  entropy?: number;
  quantum_state?: string;
}

interface SystemState {
  currentProphecy: Prophecy | null;
  circadianMode: 'awake' | 'dream' | 'sleep';
  tutorial: { isActive: boolean; currentStep: number } | null;
  setProphecy: (prophecy: Prophecy) => void;
  clearProphecy: () => void;
  toggleSleepMode: () => void;
  setCircadianMode: (mode: 'awake' | 'dream' | 'sleep') => void;
}

export const useSystemStore = create<SystemState>((set) => ({
  currentProphecy: null,
  circadianMode: 'awake',
  tutorial: null,
  setProphecy: (prophecy: Prophecy) => set({ currentProphecy: prophecy }),
  clearProphecy: () => set({ currentProphecy: null }),
  toggleSleepMode: () => set((state) => ({ 
    circadianMode: state.circadianMode === 'sleep' ? 'awake' : 'sleep' 
  })),
  setCircadianMode: (mode) => set({ circadianMode: mode }),
}));
