import { ReactNode, useState, useRef } from 'react';
import { RotateCcw, ChevronLeft, ChevronRight } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface DockItem {
  id: string;
  icon: ReactNode;
  label: string;
  isOpen: boolean;
  isMinimized: boolean;
  category?: 'kha0z' | 'orden' | 'vector' | 'bioetiko';
  description?: string;
  examples?: string[];
  hasPendingMutations?: boolean;
}

interface DockProps {
  items: DockItem[];
  onItemClick: (id: string) => void;
  onResetLayout?: () => void;
  hasPendingMutations?: boolean;
}

const CATEGORY_CONFIG = {
  orden: {
    label: '+ORDEN',
    symbol: '+1',
    sublabel: 'L7·Estructura·Control',
    color: 'text-cyan-400',
    bgColor: 'bg-cyan-500/10',
    borderColor: 'border-cyan-500/30',
    glowColor: 'rgba(0,255,255,0.25)',
    iconBg: 'bg-cyan-500/20',
    ternaryValue: 1,
  },
  vector: {
    label: '→VECTOR',
    symbol: '·0·',
    sublabel: 'L4·Flujo·Transición',
    color: 'text-amber-400',
    bgColor: 'bg-amber-500/10',
    borderColor: 'border-amber-500/30',
    glowColor: 'rgba(255,191,0,0.25)',
    iconBg: 'bg-amber-500/20',
    ternaryValue: 0,
  },
  kha0z: {
    label: '0KHA0Z',
    symbol: '-1',
    sublabel: 'L0·Vacío·Creación',
    color: 'text-purple-400',
    bgColor: 'bg-purple-500/10',
    borderColor: 'border-purple-500/30',
    glowColor: 'rgba(168,85,247,0.25)',
    iconBg: 'bg-purple-500/20',
    ternaryValue: -1,
  },
  bioetiko: {
    label: '∞BIOÉTIÍKO',
    symbol: '∞',
    sublabel: 'L5·Ética·Economía',
    color: 'text-emerald-400',
    bgColor: 'bg-emerald-500/10',
    borderColor: 'border-emerald-500/30',
    glowColor: 'rgba(16,185,129,0.25)',
    iconBg: 'bg-emerald-500/20',
    ternaryValue: Infinity,
  },
};

export function Dock({ items, onItemClick, onResetLayout, hasPendingMutations }: DockProps) {
  const [activeCategory, setActiveCategory] = useState<'kha0z' | 'orden' | 'vector' | 'bioetiko'>('orden');
  const [hoveredItem, setHoveredItem] = useState<string | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const categories: Array<'kha0z' | 'orden' | 'vector' | 'bioetiko'> = ['orden', 'vector', 'kha0z', 'bioetiko'];
  
  const categorizedItems = items.filter(item => item.category === activeCategory);
  
  const cycleCategory = (direction: 'prev' | 'next') => {
    const currentIndex = categories.indexOf(activeCategory);
    const len = categories.length;
    if (direction === 'next') {
      setActiveCategory(categories[(currentIndex + 1) % len]);
    } else {
      setActiveCategory(categories[(currentIndex - 1 + len) % len]);
    }
  };

  const currentConfig = CATEGORY_CONFIG[activeCategory];
  const hoveredItemData = items.find(i => i.id === hoveredItem);

  return (
    <div 
      data-testid="dock"
      className="fixed bottom-4 left-1/2 -translate-x-1/2 z-[9999] flex flex-col items-center gap-2"
    >
      {hoveredItem && hoveredItemData && (
        <motion.div 
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 10 }}
          className={`bg-black/95 backdrop-blur-lg rounded-lg border ${currentConfig.borderColor} px-4 py-3 max-w-sm`}
          style={{ boxShadow: `0 0 20px ${currentConfig.glowColor}` }}
        >
          <div className="flex items-center gap-2 mb-2">
            <span className={`text-lg font-mono ${currentConfig.color}`}>{currentConfig.symbol}</span>
            <span className={`font-bold text-sm ${currentConfig.color}`}>{hoveredItemData.label}</span>
          </div>
          {hoveredItemData.description && (
            <div className="text-gray-300 text-xs mb-2 leading-relaxed">{hoveredItemData.description}</div>
          )}
          {hoveredItemData.examples && hoveredItemData.examples.length > 0 && (
            <div className="text-gray-500 text-[10px] border-t border-white/10 pt-2 mt-2">
              <span className={`${currentConfig.color} opacity-70`}>Ejemplos:</span> {hoveredItemData.examples.join(' · ')}
            </div>
          )}
        </motion.div>
      )}

      <div 
        ref={containerRef}
        className={`flex items-center gap-2 px-4 py-2 bg-black/70 backdrop-blur-lg rounded-2xl border ${currentConfig.borderColor} transition-all duration-300`}
        style={{ boxShadow: `0 0 30px ${currentConfig.glowColor}` }}
      >
        <button
          onClick={() => cycleCategory('prev')}
          className="p-1.5 rounded-lg hover:bg-white/10 transition-colors"
          data-testid="dock-prev-category"
        >
          <ChevronLeft className={`w-4 h-4 ${currentConfig.color}`} />
        </button>

        <div className={`flex flex-col items-center px-3 py-1 rounded-lg ${currentConfig.bgColor} min-w-[90px]`}>
          <div className="flex items-center gap-1.5">
            <span className={`text-base font-mono font-bold ${currentConfig.color}`}>{currentConfig.symbol}</span>
            <span className={`text-xs font-bold ${currentConfig.color}`}>
              {currentConfig.label}
            </span>
          </div>
          <span className="text-[9px] text-gray-500">
            {currentConfig.sublabel}
          </span>
        </div>

        <div className="w-px h-8 bg-white/10" />

        <AnimatePresence mode="wait">
          <motion.div
            key={activeCategory}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.2 }}
            className="flex items-center gap-1"
          >
            {categorizedItems.length === 0 ? (
              <div className="text-gray-500 text-xs px-4 py-2">Sin paneles</div>
            ) : (
              categorizedItems.map((item) => (
                <button
                  key={item.id}
                  data-testid={`dock-item-${item.id}`}
                  onClick={() => onItemClick(item.id)}
                  onMouseEnter={() => setHoveredItem(item.id)}
                  onMouseLeave={() => setHoveredItem(null)}
                  className={`
                    relative flex flex-col items-center gap-1 p-2 rounded-lg
                    transition-all duration-200 hover:scale-110
                    ${item.isOpen && !item.isMinimized 
                      ? currentConfig.bgColor
                      : 'hover:bg-white/10'
                    }
                  `}
                  title={item.label}
                >
                  <div className={`
                    text-xl relative
                    ${item.isOpen ? currentConfig.color : 'text-gray-400'}
                    ${item.id === 'evolution' && hasPendingMutations ? 'text-purple-400 animate-pulse' : ''}
                    transition-colors
                  `}>
                    {item.icon}
                    {item.id === 'evolution' && hasPendingMutations && (
                      <span className="absolute -top-1 -right-1 w-2 h-2 bg-purple-500 rounded-full animate-ping" />
                    )}
                  </div>
                  
                  <span className="text-[9px] text-gray-400 font-mono uppercase tracking-wider max-w-[60px] truncate">
                    {item.label}
                  </span>
                  
                  {item.isOpen && (
                    <div 
                      className={`
                        absolute -bottom-1 left-1/2 -translate-x-1/2
                        w-1.5 h-1.5 rounded-full
                        ${item.isMinimized 
                          ? 'bg-yellow-400' 
                          : `${currentConfig.color.replace('text-', 'bg-')} animate-pulse`
                        }
                      `}
                    />
                  )}
                </button>
              ))
            )}
          </motion.div>
        </AnimatePresence>

        <div className="w-px h-8 bg-white/10" />

        <button
          onClick={() => cycleCategory('next')}
          className="p-1.5 rounded-lg hover:bg-white/10 transition-colors"
          data-testid="dock-next-category"
        >
          <ChevronRight className={`w-4 h-4 ${currentConfig.color}`} />
        </button>
        
        {onResetLayout && (
          <>
            <div className="w-px h-8 bg-white/10 mx-1" />
            <button
              data-testid="dock-reset-layout"
              onClick={onResetLayout}
              className="flex flex-col items-center gap-1 p-2 rounded-lg
                         transition-all duration-200 hover:scale-110 hover:bg-red-500/20"
              title="Reset Layout"
            >
              <RotateCcw className="w-4 h-4 text-red-400" />
              <span className="text-[9px] text-red-400 font-mono uppercase">
                Reset
              </span>
            </button>
          </>
        )}
      </div>

      <div className="flex gap-1">
        {categories.map(cat => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`w-2 h-2 rounded-full transition-all ${
              activeCategory === cat 
                ? `${CATEGORY_CONFIG[cat].color.replace('text-', 'bg-')} scale-125` 
                : 'bg-gray-600 hover:bg-gray-500'
            }`}
            data-testid={`dock-indicator-${cat}`}
          />
        ))}
      </div>
      
      <div className="absolute inset-0 rounded-2xl pointer-events-none bg-gradient-to-t from-cyan-500/5 to-transparent" />
    </div>
  );
}
