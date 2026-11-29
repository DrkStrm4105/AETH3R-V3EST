import { ReactNode, useRef, useState, useEffect } from 'react';
import Draggable from 'react-draggable';
import { Resizable } from 're-resizable';
import { X, Minus } from 'lucide-react';
import { motion } from 'framer-motion';
import { AdaptiveAuraField } from './AdaptiveAuraField';

type OntologicalCategory = 'kha0z' | 'orden' | 'vector' | 'bioetiko';

const CATEGORY_COLORS: Record<OntologicalCategory, { border: string; text: string; bg: string; glow: string; scrollbar: string }> = {
  kha0z: {
    border: 'border-red-500/30',
    text: 'text-red-400',
    bg: 'bg-red-900/50',
    glow: 'rgba(239,68,68,0.2)',
    scrollbar: 'scrollbar-thumb-red-500/30',
  },
  orden: {
    border: 'border-cyan-500/30',
    text: 'text-cyan-400',
    bg: 'bg-cyan-900/50',
    glow: 'rgba(0,255,255,0.2)',
    scrollbar: 'scrollbar-thumb-cyan-500/30',
  },
  vector: {
    border: 'border-green-500/30',
    text: 'text-green-400',
    bg: 'bg-green-900/50',
    glow: 'rgba(34,197,94,0.2)',
    scrollbar: 'scrollbar-thumb-green-500/30',
  },
  bioetiko: {
    border: 'border-purple-500/30',
    text: 'text-purple-400',
    bg: 'bg-purple-900/50',
    glow: 'rgba(168,85,247,0.2)',
    scrollbar: 'scrollbar-thumb-purple-500/30',
  },
};

interface WindowFrameProps {
  id: string;
  title: string;
  children: ReactNode;
  isOpen: boolean;
  isMinimized: boolean;
  position: { x: number; y: number };
  size: { width: number; height: number };
  zIndex: number;
  onClose: () => void;
  onMinimize: () => void;
  onFocus: () => void;
  onDrag: (x: number, y: number) => void;
  onResize: (width: number, height: number) => void;
  transparent?: boolean;
  category?: OntologicalCategory;
  resonance?: number;
  entropy?: number;
  stress?: number;
}

export function WindowFrame({
  id,
  title,
  children,
  isOpen,
  isMinimized,
  position,
  size,
  zIndex,
  onClose,
  onMinimize,
  onFocus,
  onDrag,
  onResize,
  transparent = false,
  category = 'orden',
  resonance = 50,
  entropy = 0.3,
  stress = 0.2,
}: WindowFrameProps) {
  const dragRef = useRef<HTMLDivElement>(null);
  const colors = CATEGORY_COLORS[category];
  const [isActive, setIsActive] = useState(false);

  if (!isOpen || isMinimized) return null;
  
  const safeSize = {
    width: size?.width ?? 400,
    height: size?.height ?? 300,
  };

  return (
    <Draggable
      handle=".window-handle"
      position={position}
      onDrag={(e, data) => onDrag(data.x, data.y)}
      onStart={onFocus}
      nodeRef={dragRef}
    >
      <div
        ref={dragRef}
        data-testid={`window-${id}`}
        className="absolute select-none"
        style={{ zIndex }}
        onMouseDown={() => { onFocus(); setIsActive(true); }}
        onMouseLeave={() => setIsActive(false)}
      >
        <Resizable
          size={safeSize}
          onResizeStop={(e, direction, ref, d) => {
            onResize(safeSize.width + d.width, safeSize.height + d.height);
          }}
          minWidth={200}
          minHeight={150}
          enable={{
            top: false,
            right: true,
            bottom: true,
            left: false,
            topRight: false,
            bottomRight: true,
            bottomLeft: false,
            topLeft: false,
          }}
          handleStyles={{
            bottomRight: {
              width: '20px',
              height: '20px',
              right: '0',
              bottom: '0',
              cursor: 'nwse-resize',
            },
          }}
          handleClasses={{
            bottomRight: 'resize-handle',
          }}
        >
          <div
            className={`
              rounded-lg overflow-hidden h-full
              ${transparent 
                ? 'bg-transparent' 
                : `bg-black/80 backdrop-blur-md border ${colors.border}`
              }
            `}
            style={{ boxShadow: `0 0 20px ${colors.glow}` }}
          >
            <div 
              className={`window-handle flex items-center justify-between px-3 py-2 cursor-move
                         ${colors.bg} border-b ${colors.border}`}
            >
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${colors.text.replace('text-', 'bg-')} animate-pulse`} />
                <span className={`${colors.text} text-sm font-mono tracking-wider uppercase`}>
                  {title}
                </span>
              </div>
              
              <div className="flex items-center gap-1">
                <button
                  data-testid={`window-minimize-${id}`}
                  onClick={(e) => { e.stopPropagation(); onMinimize(); }}
                  className="p-1 hover:bg-yellow-500/30 rounded transition-colors group"
                >
                  <Minus size={14} className="text-yellow-400 group-hover:text-yellow-300" />
                </button>
                <button
                  data-testid={`window-close-${id}`}
                  onClick={(e) => { e.stopPropagation(); onClose(); }}
                  className="p-1 hover:bg-red-500/30 rounded transition-colors group"
                >
                  <X size={14} className="text-red-400 group-hover:text-red-300" />
                </button>
              </div>
            </div>
            
            <div 
              className={`
                ${transparent ? '' : 'p-2'}
                overflow-auto
                scrollbar-thin ${colors.scrollbar} scrollbar-track-transparent
              `}
              style={{ height: safeSize.height - 44 }}
            >
              {children}
            </div>

            <div 
              className={`absolute bottom-0 right-0 w-4 h-4 cursor-nwse-resize
                         border-r-2 border-b-2 ${colors.border} rounded-br`}
              style={{ pointerEvents: 'none' }}
            />
          </div>
        </Resizable>
        
        <div 
          className={`absolute inset-0 rounded-lg pointer-events-none
                     border ${colors.border}`}
          style={{ zIndex: -1, boxShadow: `inset 0 0 30px ${colors.glow.replace('0.2', '0.05')}` }}
        />
        
        <AdaptiveAuraField
          category={category}
          resonance={resonance}
          entropy={entropy}
          stress={stress}
          intensity={isActive ? 1.5 : 0.3}
          active={isActive}
        >
          <div className="absolute inset-0 pointer-events-none" />
        </AdaptiveAuraField>
      </div>
    </Draggable>
  );
}
