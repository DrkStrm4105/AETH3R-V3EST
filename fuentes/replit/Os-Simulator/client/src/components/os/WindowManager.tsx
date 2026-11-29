import { ReactNode, isValidElement, cloneElement, ReactElement } from 'react';
import { WindowFrame } from './WindowFrame';
import { usePersistentWindows, WindowState } from '@/hooks/usePersistentWindows';

export type OntologicalCategory = 'kha0z' | 'orden' | 'vector' | 'bioetiko';

export interface WindowConfig {
  id: string;
  title: string;
  icon: ReactNode;
  component: ReactNode;
  defaultOpen?: boolean;
  transparent?: boolean;
  defaultWidth?: number;
  defaultHeight?: number;
  defaultPosition?: { x: number; y: number };
  category?: OntologicalCategory;
}

interface WindowManagerProps {
  windows: WindowConfig[];
}

export function WindowManager({ windows }: WindowManagerProps) {
  const {
    windowStates,
    openWindow,
    closeWindow,
    minimizeWindow,
    toggleWindow,
    bringToFront,
    updatePosition,
    updateSize,
    resetLayout,
  } = usePersistentWindows(windows);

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
    renderWindows: () => (
      <>
        {windows.map(win => {
          const state = windowStates[win.id];
          if (!state) return null;
          return (
            <WindowFrame
              key={win.id}
              id={win.id}
              title={win.title}
              isOpen={state.isOpen}
              isMinimized={state.isMinimized}
              position={state.position}
              size={state.size}
              zIndex={state.zIndex}
              onClose={() => closeWindow(win.id)}
              onMinimize={() => minimizeWindow(win.id)}
              onFocus={() => bringToFront(win.id)}
              onDrag={(x, y) => updatePosition(win.id, x, y)}
              onResize={(w, h) => updateSize(win.id, w, h)}
              transparent={win.transparent}
              category={win.category}
            >
              {isValidElement(win.component) 
                ? cloneElement(win.component as ReactElement<{ onClose?: () => void }>, { 
                    onClose: () => closeWindow(win.id) 
                  })
                : win.component}
            </WindowFrame>
          );
        })}
      </>
    ),
  };
}

export type { WindowState };
