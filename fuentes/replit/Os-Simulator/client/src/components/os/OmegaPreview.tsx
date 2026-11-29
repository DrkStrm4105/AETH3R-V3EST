import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Axiom {
  formula: string;
  name: string;
  description: string;
  category: string;
  value?: number;
  components?: Record<string, string>;
}

interface Category {
  name: string;
  axioms: string[];
  features: string[];
  color: string;
}

interface OmegaData {
  axioms: Record<string, Axiom>;
  categories: Record<string, Category>;
  version: string;
}

const categoryIcons: Record<string, string> = {
  L0_PHYSICAL: '🧬',
  L1_QUANTUM: '⚛️',
  L2_MEMORY: '🔮',
  L3_NARRATIVE: '📜',
  L4_ECONOMIC: '💎',
  L5_TEMPORAL: '⏳',
  L6_GARDEN: '🌱'
};

const axiomIcons: Record<string, string> = {
  NX: '∞',
  AIR_367: '367',
  KLEIN_23: '23%',
  BIO_97: '♥',
  PHI_GOLDEN: 'φ',
  ANGLE_137: 'θ',
  AUTOPOIESIS: '◎'
};

export function OmegaPreview() {
  const [data, setData] = useState<OmegaData | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedAxiom, setSelectedAxiom] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/axioms')
      .then(res => res.json())
      .then(result => {
        if (result.success) {
          setData(result);
        }
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full bg-black/90 text-cyan-400 font-mono" data-testid="omega-preview-loading">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          className="text-4xl"
        >
          ⚛️
        </motion.div>
        <span className="ml-4">Cargando Cosmogonía...</span>
      </div>
    );
  }

  if (!data) {
    return <div className="text-red-500 p-4" data-testid="omega-preview-error">Error cargando axiomas</div>;
  }

  return (
    <div className="h-full bg-gradient-to-br from-gray-900 via-black to-gray-900 text-white font-mono overflow-auto p-4" data-testid="omega-preview">
      <header className="text-center mb-6">
        <motion.h1 
          className="text-3xl font-bold bg-gradient-to-r from-cyan-400 via-purple-500 to-pink-500 bg-clip-text text-transparent"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          ÆTH3R-OS {data.version}
        </motion.h1>
        <p className="text-gray-500 text-sm mt-1">Cosmogonía Computacional</p>
      </header>

      <section className="mb-8">
        <h2 className="text-xl text-cyan-400 mb-4 border-b border-cyan-800 pb-2">⚡ AXIOMAS CONSTITUCIONALES</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {Object.entries(data.axioms).map(([key, axiom]) => (
            <motion.div
              key={key}
              data-testid={`axiom-card-${key}`}
              className={`p-3 rounded-lg border cursor-pointer transition-all ${
                selectedAxiom === key 
                  ? 'border-cyan-400 bg-cyan-900/30' 
                  : 'border-gray-700 bg-gray-800/50 hover:border-gray-500'
              }`}
              onClick={() => setSelectedAxiom(selectedAxiom === key ? null : key)}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <div className="text-2xl mb-1">{axiomIcons[key] || '◆'}</div>
              <div className="text-xs text-gray-400">{key}</div>
              <div className="text-sm font-semibold text-white truncate">{axiom.name}</div>
              <div className="text-xs text-cyan-300 font-mono mt-1 truncate">{axiom.formula}</div>
            </motion.div>
          ))}
        </div>

        <AnimatePresence>
          {selectedAxiom && data.axioms[selectedAxiom] && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-4 p-4 bg-gray-800/80 rounded-lg border border-cyan-700"
              data-testid="axiom-detail"
            >
              <h3 className="text-lg text-cyan-300 mb-2">{data.axioms[selectedAxiom].name}</h3>
              <code className="block text-green-400 bg-black/50 p-2 rounded mb-2 text-sm">
                {data.axioms[selectedAxiom].formula}
              </code>
              <p className="text-gray-300 text-sm">{data.axioms[selectedAxiom].description}</p>
              {data.axioms[selectedAxiom].components && (
                <div className="mt-3 grid grid-cols-2 gap-2">
                  {Object.entries(data.axioms[selectedAxiom].components!).map(([k, v]) => (
                    <div key={k} className="text-xs bg-gray-900 p-2 rounded">
                      <span className="text-purple-400">{k}:</span> <span className="text-yellow-300">{v}</span>
                    </div>
                  ))}
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </section>

      <section className="mb-8">
        <h2 className="text-xl text-purple-400 mb-4 border-b border-purple-800 pb-2">🔮 CATEGORÍAS ONTOLÓGICAS</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.entries(data.categories).map(([key, cat]) => (
            <motion.div
              key={key}
              data-testid={`category-card-${key}`}
              className={`p-4 rounded-lg border cursor-pointer transition-all ${
                selectedCategory === key 
                  ? 'border-purple-400 bg-purple-900/30' 
                  : 'border-gray-700 bg-gray-800/50 hover:border-gray-500'
              }`}
              style={{ borderLeftColor: cat.color, borderLeftWidth: '4px' }}
              onClick={() => setSelectedCategory(selectedCategory === key ? null : key)}
              whileHover={{ scale: 1.01 }}
            >
              <div className="flex items-center gap-2 mb-2">
                <span className="text-2xl">{categoryIcons[key] || '◇'}</span>
                <div>
                  <div className="text-xs text-gray-500">{key}</div>
                  <div className="text-sm font-bold" style={{ color: cat.color }}>{cat.name}</div>
                </div>
              </div>
              
              <div className="flex flex-wrap gap-1 mt-2">
                {cat.axioms.map(ax => (
                  <span key={ax} className="text-xs bg-cyan-900/50 text-cyan-300 px-2 py-0.5 rounded">
                    {ax}
                  </span>
                ))}
              </div>
              
              <AnimatePresence>
                {selectedCategory === key && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="mt-3 pt-3 border-t border-gray-700"
                  >
                    <div className="text-xs text-gray-400 mb-1">Features:</div>
                    <div className="flex flex-wrap gap-1">
                      {cat.features.map(feat => (
                        <span key={feat} className="text-xs bg-purple-900/50 text-purple-300 px-2 py-0.5 rounded">
                          {feat}
                        </span>
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="text-xl text-pink-400 mb-4 border-b border-pink-800 pb-2">🌐 RELACIONES AXIOMÁTICAS</h2>
        <div className="bg-gray-900/80 rounded-lg p-4 border border-gray-700">
          <svg viewBox="0 0 600 300" className="w-full h-48">
            <defs>
              <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
                <polygon points="0 0, 10 3.5, 0 7" fill="#888" />
              </marker>
            </defs>
            
            {Object.entries(data.axioms).map(([key], i) => {
              const x = 80 + (i % 4) * 140;
              const y = 50 + Math.floor(i / 4) * 80;
              return (
                <g key={key}>
                  <circle cx={x} cy={y} r="25" fill="#1a1a2e" stroke="#00ffff" strokeWidth="2" />
                  <text x={x} y={y + 4} textAnchor="middle" fill="#00ffff" fontSize="10">{axiomIcons[key]}</text>
                  <text x={x} y={y + 40} textAnchor="middle" fill="#666" fontSize="8">{key}</text>
                </g>
              );
            })}
            
            {Object.entries(data.categories).map(([key], i) => {
              const x = 100 + (i % 3) * 180;
              const y = 220;
              const cat = data.categories[key];
              return (
                <g key={key}>
                  <rect x={x - 40} y={y - 15} width="80" height="30" rx="5" fill="#1a1a2e" stroke={cat.color} strokeWidth="2" />
                  <text x={x} y={y + 4} textAnchor="middle" fill={cat.color} fontSize="9">{cat.name}</text>
                </g>
              );
            })}
            
            <line x1="80" y1="75" x2="100" y2="200" stroke="#444" strokeWidth="1" markerEnd="url(#arrowhead)" strokeDasharray="4" />
            <line x1="220" y1="75" x2="280" y2="200" stroke="#444" strokeWidth="1" markerEnd="url(#arrowhead)" strokeDasharray="4" />
            <line x1="360" y1="75" x2="460" y2="200" stroke="#444" strokeWidth="1" markerEnd="url(#arrowhead)" strokeDasharray="4" />
          </svg>
          <p className="text-center text-gray-500 text-xs mt-2">Los axiomas gobiernan las categorías ontológicas</p>
        </div>
      </section>

      <footer className="mt-8 text-center text-gray-600 text-xs border-t border-gray-800 pt-4">
        <p>AxiomaA (NX) := '±∞∓:'.0ªºª0.':∓1±'</p>
        <p className="mt-1">"Como es arriba (Imagen), es abajo (Código), y todo es Vibración (Sonido)"</p>
      </footer>
    </div>
  );
}

export default OmegaPreview;
