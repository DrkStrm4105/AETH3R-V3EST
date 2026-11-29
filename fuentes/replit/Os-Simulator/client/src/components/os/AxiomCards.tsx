import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BookOpen, Sparkles, Zap, Heart, Scale, Orbit, Activity, Cpu, GitBranch, Shield, ChevronLeft, ChevronRight, Info } from 'lucide-react';

interface Axiom {
  id: string;
  name: string;
  formula: string;
  description: string;
  category: string;
  value?: number | string;
  icon: typeof Sparkles;
  color: string;
}

interface AxiomCardsProps {
  onAxiomSelect?: (axiom: Axiom) => void;
}

const AXIOMS: Axiom[] = [
  {
    id: 'NX',
    name: 'Dualidad Infinita → Unidad',
    formula: "±∞∓:'.0ªºª0.':∓1±",
    description: 'La dualidad infinita (±∞) colapsa en unidad (1) a través del cero axiomático (0ªºª0). Fundamento ontológico del sistema.',
    category: 'ONTOLOGICAL',
    icon: Orbit,
    color: '#8B5CF6'
  },
  {
    id: 'AIR_367',
    name: 'Límite Cosmológico',
    formula: 'MAX_AIR := 367',
    description: 'Límite absoluto de unidades AIR. Al alcanzarse, activa singularidad. Como el número de puntos en la espiral Vogel.',
    category: 'ECONOMIC',
    value: 367,
    icon: Scale,
    color: '#00F0FF'
  },
  {
    id: 'KLEIN_23',
    name: 'Ley de Klein',
    formula: '∀b > 100: derrame(b) = b × 0.23',
    description: 'Redistribución automática anti-acumulación. 23% de exceso sobre 100 se derrama al fondo común.',
    category: 'ECONOMIC',
    value: '23%',
    icon: GitBranch,
    color: '#FFB800'
  },
  {
    id: 'BIO_97',
    name: 'Pulso Vital',
    formula: 'heartbeat := 97 BPM',
    description: 'Latido del sistema basado en PHI (~1.618). Desviación >5 BPM activa protocolo LAST_DAY.',
    category: 'BIOLOGICAL',
    value: 97,
    icon: Heart,
    color: '#FF4444'
  },
  {
    id: 'PHI_GOLDEN',
    name: 'Proporción Áurea',
    formula: 'φ := (1 + √5) / 2',
    description: 'Base de toda geometría sagrada del sistema. φ = 1.618033988749895...',
    category: 'GEOMETRIC',
    value: 1.618,
    icon: Sparkles,
    color: '#FFD700'
  },
  {
    id: 'ANGLE_137',
    name: 'Ángulo Áureo',
    formula: 'θ := 137.5077640500378546463487°',
    description: 'Ángulo de rotación para espiral Vogel con 367 puntos. Deriva de φ: 360° × (1 - 1/φ²).',
    category: 'GEOMETRIC',
    value: '137.5°',
    icon: Activity,
    color: '#00FF88'
  },
  {
    id: 'AUTOPOIESIS',
    name: 'Autopoiesis',
    formula: '∃S: S ⊢ produce(S) ∧ boundary(S) ∧ interact(S,E)',
    description: 'Self-production + límites autónomos + interacción ambiental. El sistema se auto-produce y mantiene.',
    category: 'ONTOLOGICAL',
    icon: Cpu,
    color: '#00F0FF'
  },
  {
    id: 'FEIGENBAUM',
    name: 'Constante de Feigenbaum',
    formula: 'δ := 4.6692016091029...',
    description: 'Umbral entre orden y caos. Sistema bifurca si DOE > δ. Evolución o colapso, nunca estasis.',
    category: 'FRACTAL',
    value: 4.669,
    icon: Zap,
    color: '#FF00FF'
  },
  {
    id: 'EULER_NX',
    name: 'Motor Fractal',
    formula: 'e^(iπ) + 1 + NX = 0',
    description: 'Euler puro es muerte térmica. NX es vida. Oscilación perpetua cerca del equilibrio.',
    category: 'ONTOLOGICAL',
    icon: Orbit,
    color: '#8B5CF6'
  },
  {
    id: 'EGO_RULE',
    name: 'Regla del Ego',
    formula: 'τ := 0.99 if ¬anónimo else 0.01',
    description: 'Humildad (anonimato) recompensada. Vanidad taxada. Anti-narcisismo económico.',
    category: 'ECONOMIC',
    icon: Shield,
    color: '#FFB800'
  }
];

const CATEGORIES = {
  'ONTOLOGICAL': { name: 'Ontológico', color: '#8B5CF6' },
  'ECONOMIC': { name: 'Económico', color: '#00F0FF' },
  'BIOLOGICAL': { name: 'Biológico', color: '#FF4444' },
  'GEOMETRIC': { name: 'Geométrico', color: '#00FF88' },
  'FRACTAL': { name: 'Fractal', color: '#FF00FF' }
};

export function AxiomCards({ onAxiomSelect }: AxiomCardsProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [showDetails, setShowDetails] = useState(false);

  const filteredAxioms = selectedCategory 
    ? AXIOMS.filter(a => a.category === selectedCategory)
    : AXIOMS;

  const currentAxiom = filteredAxioms[currentIndex % filteredAxioms.length];

  useEffect(() => {
    setCurrentIndex(0);
    setIsFlipped(false);
  }, [selectedCategory]);

  const nextCard = () => {
    setIsFlipped(false);
    setTimeout(() => {
      setCurrentIndex(prev => (prev + 1) % filteredAxioms.length);
    }, 100);
  };

  const prevCard = () => {
    setIsFlipped(false);
    setTimeout(() => {
      setCurrentIndex(prev => (prev - 1 + filteredAxioms.length) % filteredAxioms.length);
    }, 100);
  };

  const CategoryIcon = currentAxiom.icon;
  const categoryInfo = CATEGORIES[currentAxiom.category as keyof typeof CATEGORIES];

  return (
    <div className="h-full flex flex-col bg-black/90 text-amber-400 font-mono p-3 overflow-hidden">
      <div className="flex items-center justify-between mb-3 border-b border-amber-900/50 pb-2">
        <div className="flex items-center gap-2">
          <BookOpen className="w-5 h-5" />
          <span className="text-sm font-bold tracking-wider">AXIOMAS ONTOLÓGICOS</span>
        </div>
        <motion.button
          onClick={() => setShowDetails(!showDetails)}
          className={`p-1 rounded ${showDetails ? 'bg-amber-900/30' : ''}`}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
          data-testid="toggle-details"
        >
          <Info className="w-4 h-4" />
        </motion.button>
      </div>

      <div className="flex gap-1 mb-3 flex-wrap">
        <motion.button
          onClick={() => setSelectedCategory(null)}
          className={`px-2 py-0.5 text-xs rounded border ${
            !selectedCategory 
              ? 'border-amber-400 bg-amber-900/40 text-amber-200'
              : 'border-amber-900/50 bg-black/30 text-amber-600'
          }`}
          whileHover={{ scale: 1.02 }}
          data-testid="filter-all"
        >
          TODOS ({AXIOMS.length})
        </motion.button>
        {Object.entries(CATEGORIES).map(([key, { name, color }]) => {
          const count = AXIOMS.filter(a => a.category === key).length;
          return (
            <motion.button
              key={key}
              onClick={() => setSelectedCategory(key)}
              className={`px-2 py-0.5 text-xs rounded border ${
                selectedCategory === key 
                  ? 'bg-amber-900/40' 
                  : 'bg-black/30'
              }`}
              style={{ 
                borderColor: selectedCategory === key ? color : 'transparent',
                color: selectedCategory === key ? color : '#92400E'
              }}
              whileHover={{ scale: 1.02 }}
              data-testid={`filter-${key}`}
            >
              {name} ({count})
            </motion.button>
          );
        })}
      </div>

      <div className="flex-1 flex items-center justify-center relative overflow-hidden">
        <motion.button
          onClick={prevCard}
          className="absolute left-0 z-10 p-2 bg-black/50 rounded-r border-r border-t border-b border-amber-900/50"
          whileHover={{ scale: 1.1, x: 5 }}
          whileTap={{ scale: 0.9 }}
          data-testid="prev-card"
        >
          <ChevronLeft className="w-5 h-5" />
        </motion.button>

        <AnimatePresence mode="wait">
          <motion.div
            key={currentAxiom.id}
            className="w-full max-w-[280px] mx-8"
            initial={{ opacity: 0, rotateY: -90 }}
            animate={{ opacity: 1, rotateY: 0 }}
            exit={{ opacity: 0, rotateY: 90 }}
            transition={{ duration: 0.3 }}
            style={{ perspective: '1000px' }}
          >
            <motion.div
              className="relative cursor-pointer"
              onClick={() => {
                setIsFlipped(!isFlipped);
                if (!isFlipped) onAxiomSelect?.(currentAxiom);
              }}
              animate={{ rotateY: isFlipped ? 180 : 0 }}
              transition={{ duration: 0.4 }}
              style={{ transformStyle: 'preserve-3d' }}
              data-testid={`card-${currentAxiom.id}`}
            >
              <motion.div
                className="rounded-lg border-2 p-4 min-h-[200px] flex flex-col"
                style={{ 
                  borderColor: currentAxiom.color,
                  background: `linear-gradient(135deg, ${currentAxiom.color}10 0%, #00000090 100%)`,
                  backfaceVisibility: 'hidden'
                }}
              >
                <div className="flex items-center justify-between mb-3">
                  <div 
                    className="px-2 py-0.5 rounded text-xs"
                    style={{ backgroundColor: `${categoryInfo.color}30`, color: categoryInfo.color }}
                  >
                    {categoryInfo.name}
                  </div>
                  <CategoryIcon className="w-5 h-5" style={{ color: currentAxiom.color }} />
                </div>

                <div className="text-lg font-bold mb-2" style={{ color: currentAxiom.color }}>
                  {currentAxiom.name}
                </div>

                <div className="flex-1 flex items-center justify-center">
                  <div 
                    className="text-center font-mono text-sm p-2 rounded bg-black/50 border border-amber-900/30"
                    style={{ color: currentAxiom.color }}
                  >
                    {currentAxiom.formula}
                  </div>
                </div>

                {currentAxiom.value && (
                  <div className="text-center mt-3">
                    <span className="text-xs text-amber-600">VALOR: </span>
                    <span className="text-lg font-bold" style={{ color: currentAxiom.color }}>
                      {currentAxiom.value}
                    </span>
                  </div>
                )}

                <div className="text-center text-xs text-amber-700 mt-2">
                  Toca para ver descripción
                </div>
              </motion.div>

              <motion.div
                className="absolute inset-0 rounded-lg border-2 p-4 flex flex-col"
                style={{ 
                  borderColor: currentAxiom.color,
                  background: `linear-gradient(135deg, #00000090 0%, ${currentAxiom.color}20 100%)`,
                  backfaceVisibility: 'hidden',
                  transform: 'rotateY(180deg)'
                }}
              >
                <div className="text-sm font-bold mb-3" style={{ color: currentAxiom.color }}>
                  {currentAxiom.id}
                </div>
                <div className="flex-1 text-sm leading-relaxed text-amber-300/90">
                  {currentAxiom.description}
                </div>
                <div className="text-center text-xs text-amber-700 mt-2">
                  Toca para volver
                </div>
              </motion.div>
            </motion.div>
          </motion.div>
        </AnimatePresence>

        <motion.button
          onClick={nextCard}
          className="absolute right-0 z-10 p-2 bg-black/50 rounded-l border-l border-t border-b border-amber-900/50"
          whileHover={{ scale: 1.1, x: -5 }}
          whileTap={{ scale: 0.9 }}
          data-testid="next-card"
        >
          <ChevronRight className="w-5 h-5" />
        </motion.button>
      </div>

      <div className="mt-3 pt-2 border-t border-amber-900/50">
        <div className="flex items-center justify-center gap-1">
          {filteredAxioms.map((_, i) => (
            <motion.div
              key={i}
              className={`w-2 h-2 rounded-full cursor-pointer ${
                i === currentIndex % filteredAxioms.length 
                  ? 'bg-amber-400' 
                  : 'bg-amber-900/50'
              }`}
              onClick={() => {
                setIsFlipped(false);
                setCurrentIndex(i);
              }}
              whileHover={{ scale: 1.3 }}
            />
          ))}
        </div>
        <div className="text-center text-xs text-amber-600 mt-1">
          {(currentIndex % filteredAxioms.length) + 1} / {filteredAxioms.length}
        </div>
      </div>

      <AnimatePresence>
        {showDetails && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="mt-2 pt-2 border-t border-amber-900/50 text-xs overflow-hidden"
          >
            <div className="grid grid-cols-2 gap-2">
              <div className="text-amber-600">Total Axiomas:</div>
              <div className="text-amber-300">{AXIOMS.length}</div>
              <div className="text-amber-600">Categorías:</div>
              <div className="text-amber-300">{Object.keys(CATEGORIES).length}</div>
              <div className="text-amber-600">Fundamento:</div>
              <div className="text-purple-400">AxiomaA (NX)</div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
