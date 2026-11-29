import { useState, useCallback, useEffect, useRef } from 'react';

const STORAGE_KEY = 'cyberdeck-window-states';

export interface WindowState {
  isOpen: boolean;
  isMinimized: boolean;
  position: { x: number; y: number };
  size: { width: number; height: number };
  zIndex: number;
}

export interface WindowDefaults {
  id: string;
  defaultOpen?: boolean;
  defaultWidth?: number;
  defaultHeight?: number;
  defaultPosition?: { x: number; y: number };
}

function loadFromStorage(windowDefaults: WindowDefaults[]): Record<string, WindowState> | null {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved) as Record<string, Partial<WindowState>>;
      const validated: Record<string, WindowState> = {};
      
      for (const [id, state] of Object.entries(parsed)) {
        const win = windowDefaults.find(w => w.id === id);
        const index = windowDefaults.findIndex(w => w.id === id);
        
        validated[id] = {
          isOpen: state.isOpen ?? false,
          isMinimized: state.isMinimized ?? false,
          position: state.position ?? { x: 50 + index * 30, y: 50 + index * 30 },
          size: state.size ?? { width: win?.defaultWidth ?? 400, height: win?.defaultHeight ?? 300 },
          zIndex: state.zIndex ?? 100 + index,
        };
      }
      return validated;
    }
  } catch (e) {
    console.warn('[usePersistentWindows] Error loading from localStorage:', e);
  }
  return null;
}

function saveToStorage(states: Record<string, WindowState>) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(states));
  } catch (e) {
    console.warn('[usePersistentWindows] Error saving to localStorage:', e);
  }
}

export function usePersistentWindows(windowDefaults: WindowDefaults[]) {
  const [windowStates, setWindowStates] = useState<Record<string, WindowState>>(() => {
    const saved = loadFromStorage(windowDefaults);
    const initial: Record<string, WindowState> = {};
    
    windowDefaults.forEach((win, index) => {
      if (saved && saved[win.id]) {
        initial[win.id] = saved[win.id];
      } else {
        initial[win.id] = {
          isOpen: win.defaultOpen ?? false,
          isMinimized: false,
          position: win.defaultPosition ?? { x: 50 + index * 30, y: 50 + index * 30 },
          size: { width: win.defaultWidth ?? 400, height: win.defaultHeight ?? 300 },
          zIndex: 100 + index,
        };
      }
    });
    
    return initial;
  });

  const [maxZIndex, setMaxZIndex] = useState(() => {
    const saved = loadFromStorage(windowDefaults);
    if (saved) {
      return Math.max(100, ...Object.values(saved).map(s => s.zIndex)) + 1;
    }
    return 100 + windowDefaults.length;
  });

  const saveTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (saveTimeoutRef.current) {
      clearTimeout(saveTimeoutRef.current);
    }
    saveTimeoutRef.current = setTimeout(() => {
      saveToStorage(windowStates);
    }, 500);

    return () => {
      if (saveTimeoutRef.current) {
        clearTimeout(saveTimeoutRef.current);
      }
    };
  }, [windowStates]);

  const windowIdList = windowDefaults.map(w => w.id).join(',');
  
  useEffect(() => {
    setMaxZIndex(prevZ => {
      let currentZ = prevZ;
      setWindowStates(states => {
        let hasNew = false;
        windowDefaults.forEach(win => {
          if (!states[win.id]) hasNew = true;
        });
        if (!hasNew) return states;

        const newStates = { ...states };
        windowDefaults.forEach((win, index) => {
          if (!newStates[win.id]) {
            currentZ++;
            newStates[win.id] = {
              isOpen: win.defaultOpen ?? false,
              isMinimized: false,
              position: win.defaultPosition ?? { x: 50 + index * 30, y: 50 + index * 30 },
              size: { width: win.defaultWidth ?? 400, height: win.defaultHeight ?? 300 },
              zIndex: currentZ,
            };
          }
        });
        return newStates;
      });
      return currentZ;
    });
  }, [windowIdList, windowDefaults]);

  const bringToFront = useCallback((id: string) => {
    setMaxZIndex(prev => {
      const newZ = prev + 1;
      setWindowStates(states => {
        const state = states[id];
        if (!state) return states;
        return { ...states, [id]: { ...state, zIndex: newZ } };
      });
      return newZ;
    });
  }, []);

  const openWindow = useCallback((id: string) => {
    setMaxZIndex(prev => {
      const newZ = prev + 1;
      setWindowStates(states => {
        const state = states[id];
        if (!state) return states;
        return { ...states, [id]: { ...state, isOpen: true, isMinimized: false, zIndex: newZ } };
      });
      return newZ;
    });
  }, []);

  const closeWindow = useCallback((id: string) => {
    setWindowStates(states => {
      const state = states[id];
      if (!state) return states;
      return { ...states, [id]: { ...state, isOpen: false } };
    });
  }, []);

  const minimizeWindow = useCallback((id: string) => {
    setWindowStates(states => {
      const state = states[id];
      if (!state) return states;
      return { ...states, [id]: { ...state, isMinimized: true } };
    });
  }, []);

  const toggleWindow = useCallback((id: string) => {
    setMaxZIndex(prevZ => {
      const newZ = prevZ + 1;
      setWindowStates(states => {
        const state = states[id];
        if (!state) return states;
        
        if (!state.isOpen) {
          return { ...states, [id]: { ...state, isOpen: true, isMinimized: false, zIndex: newZ } };
        } else if (state.isMinimized) {
          return { ...states, [id]: { ...state, isMinimized: false, zIndex: newZ } };
        } else {
          return { ...states, [id]: { ...state, zIndex: newZ } };
        }
      });
      return newZ;
    });
  }, []);

  const updatePosition = useCallback((id: string, x: number, y: number) => {
    setWindowStates(states => {
      const state = states[id];
      if (!state) return states;
      return { ...states, [id]: { ...state, position: { x, y } } };
    });
  }, []);

  const updateSize = useCallback((id: string, width: number, height: number) => {
    setWindowStates(states => {
      const state = states[id];
      if (!state) return states;
      return { ...states, [id]: { ...state, size: { width, height } } };
    });
  }, []);

  const resetLayout = useCallback(() => {
    const initial: Record<string, WindowState> = {};
    windowDefaults.forEach((win, index) => {
      initial[win.id] = {
        isOpen: win.defaultOpen ?? false,
        isMinimized: false,
        position: win.defaultPosition ?? { x: 50 + index * 30, y: 50 + index * 30 },
        size: { width: win.defaultWidth ?? 400, height: win.defaultHeight ?? 300 },
        zIndex: 100 + index,
      };
    });
    setWindowStates(initial);
    setMaxZIndex(100 + windowDefaults.length);
    localStorage.removeItem(STORAGE_KEY);
  }, [windowDefaults]);

  return {
    windowStates,
    openWindow,
    closeWindow,
    minimizeWindow,
    toggleWindow,
    bringToFront,
    updatePosition,
    updateSize,
    resetLayout,
  };
}
