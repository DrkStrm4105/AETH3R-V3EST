import { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { OMEGA_GRAPH, type OmegaComponent } from '../../lib/OmegaPoint';

interface NodePosition {
  x: number;
  y: number;
}

interface FilterState {
  categories: Set<string>;
  layers: Set<number>;
  searchTerm: string;
  minConnections: number;
}

export default function GraphExplorer() {
  const [selectedNode, setSelectedNode] = useState<OmegaComponent | null>(null);
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);
  const [filters, setFilters] = useState<FilterState>({
    categories: new Set(['orden', 'vector', 'kha0z', 'bioetiko']),
    layers: new Set([0, 1, 2, 3, 4, 5, 6, 7]),
    searchTerm: '',
    minConnections: 0
  });
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isPanning, setIsPanning] = useState(false);
  const [showLabels, setShowLabels] = useState(true);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const allCategories = useMemo(() => {
    const cats = new Set<string>();
    OMEGA_GRAPH.forEach(node => cats.add(node.category));
    return Array.from(cats);
  }, []);

  const allLayers = useMemo(() => {
    const layers = new Set<number>();
    OMEGA_GRAPH.forEach(node => layers.add(node.layer));
    return Array.from(layers).sort((a, b) => a - b);
  }, []);

  const filteredNodes = useMemo(() => {
    return OMEGA_GRAPH.filter(node => {
      if (!filters.categories.has(node.category)) return false;
      if (!filters.layers.has(node.layer)) return false;
      if (node.connections.length < filters.minConnections) return false;
      if (filters.searchTerm) {
        const term = filters.searchTerm.toLowerCase();
        if (!node.id.toLowerCase().includes(term) && 
            !node.desc.toLowerCase().includes(term)) return false;
      }
      return true;
    });
  }, [filters]);

  const nodePositions = useMemo(() => {
    const positions: Record<string, NodePosition> = {};
    const width = 600;
    const height = 400;
    const centerX = width / 2;
    const centerY = height / 2;

    filteredNodes.forEach((node, i) => {
      const angle = (i / filteredNodes.length) * Math.PI * 2;
      const layerRadius = 80 + node.layer * 20;
      const radius = layerRadius + (node.connections.length * 5);
      
      positions[node.id] = {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle)
      };
    });

    return positions;
  }, [filteredNodes]);

  const getCategoryColor = (category: string) => {
    const colors: Record<string, { fill: string; stroke: string; text: string }> = {
      'orden': { fill: '#0ea5e9', stroke: '#38bdf8', text: 'text-cyan-400' },
      'vector': { fill: '#f59e0b', stroke: '#fbbf24', text: 'text-amber-400' },
      'kha0z': { fill: '#a855f7', stroke: '#c084fc', text: 'text-purple-400' },
      'bioetiko': { fill: '#10b981', stroke: '#34d399', text: 'text-emerald-400' }
    };
    return colors[category] || { fill: '#22c55e', stroke: '#4ade80', text: 'text-green-400' };
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;

    ctx.fillStyle = '#000a00';
    ctx.fillRect(0, 0, width, height);

    ctx.save();
    ctx.translate(pan.x, pan.y);
    ctx.scale(zoom, zoom);

    filteredNodes.forEach(node => {
      const pos = nodePositions[node.id];
      if (!pos) return;

      node.connections.forEach(connId => {
        const targetPos = nodePositions[connId];
        if (!targetPos) return;

        const isHighlighted = hoveredNode === node.id || hoveredNode === connId ||
                             selectedNode?.id === node.id || selectedNode?.id === connId;

        ctx.strokeStyle = isHighlighted ? 'rgba(0, 255, 0, 0.6)' : 'rgba(0, 255, 0, 0.15)';
        ctx.lineWidth = isHighlighted ? 2 : 1;
        ctx.beginPath();
        ctx.moveTo(pos.x, pos.y);
        ctx.lineTo(targetPos.x, targetPos.y);
        ctx.stroke();
      });
    });

    filteredNodes.forEach(node => {
      const pos = nodePositions[node.id];
      if (!pos) return;

      const colors = getCategoryColor(node.category);
      const isHovered = hoveredNode === node.id;
      const isSelected = selectedNode?.id === node.id;
      const baseSize = 8 + node.connections.length * 0.8;
      const size = isHovered || isSelected ? baseSize * 1.3 : baseSize;

      const gradient = ctx.createRadialGradient(pos.x, pos.y, 0, pos.x, pos.y, size * 2);
      gradient.addColorStop(0, colors.fill);
      gradient.addColorStop(0.5, colors.fill + '80');
      gradient.addColorStop(1, 'transparent');
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(pos.x, pos.y, size * 2, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = isSelected ? '#ffffff' : colors.fill;
      ctx.strokeStyle = colors.stroke;
      ctx.lineWidth = isSelected ? 3 : 1;
      ctx.beginPath();
      ctx.arc(pos.x, pos.y, size, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      if (showLabels && zoom > 0.7) {
        ctx.fillStyle = isHovered || isSelected ? '#ffffff' : 'rgba(0, 255, 0, 0.7)';
        ctx.font = `${10 / zoom}px monospace`;
        ctx.textAlign = 'center';
        const label = node.id.length > 12 ? node.id.slice(0, 12) + '...' : node.id;
        ctx.fillText(label, pos.x, pos.y + size + 12);
      }
    });

    ctx.restore();

  }, [filteredNodes, nodePositions, hoveredNode, selectedNode, zoom, pan, showLabels]);

  const handleCanvasClick = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left - pan.x) / zoom;
    const y = (e.clientY - rect.top - pan.y) / zoom;

    for (const node of filteredNodes) {
      const pos = nodePositions[node.id];
      if (!pos) continue;

      const dist = Math.sqrt((x - pos.x) ** 2 + (y - pos.y) ** 2);
      if (dist < 15) {
        setSelectedNode(node);
        return;
      }
    }
    setSelectedNode(null);
  }, [filteredNodes, nodePositions, zoom, pan]);

  const handleCanvasMouseMove = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    if (isPanning) {
      setPan(prev => ({
        x: prev.x + e.movementX,
        y: prev.y + e.movementY
      }));
      return;
    }

    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left - pan.x) / zoom;
    const y = (e.clientY - rect.top - pan.y) / zoom;

    for (const node of filteredNodes) {
      const pos = nodePositions[node.id];
      if (!pos) continue;

      const dist = Math.sqrt((x - pos.x) ** 2 + (y - pos.y) ** 2);
      if (dist < 15) {
        setHoveredNode(node.id);
        return;
      }
    }
    setHoveredNode(null);
  }, [filteredNodes, nodePositions, zoom, pan, isPanning]);

  const toggleCategory = (cat: string) => {
    setFilters(prev => {
      const newCats = new Set(prev.categories);
      if (newCats.has(cat)) newCats.delete(cat);
      else newCats.add(cat);
      return { ...prev, categories: newCats };
    });
  };

  const toggleLayer = (layer: number) => {
    setFilters(prev => {
      const newLayers = new Set(prev.layers);
      if (newLayers.has(layer)) newLayers.delete(layer);
      else newLayers.add(layer);
      return { ...prev, layers: newLayers };
    });
  };

  return (
    <div className="p-4 bg-black/90 border border-green-500/30 rounded-lg" data-testid="graph-explorer">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-green-400 font-mono text-lg">🕸️ EXPLORADOR OmegAP01nT</h2>
        <div className="flex items-center gap-2 text-xs font-mono text-green-400/70">
          <span>{filteredNodes.length}/{OMEGA_GRAPH.length} nodos</span>
        </div>
      </div>

      <div className="mb-4 space-y-3">
        <div className="flex flex-wrap gap-2">
          <input
            type="text"
            placeholder="Buscar nodo..."
            value={filters.searchTerm}
            onChange={(e) => setFilters(prev => ({ ...prev, searchTerm: e.target.value }))}
            className="flex-1 min-w-[150px] px-3 py-1 bg-black/50 border border-green-500/30 rounded text-green-400 text-sm font-mono placeholder-green-400/30 focus:border-green-500/50 outline-none"
            data-testid="input-search"
          />
          <button
            onClick={() => setShowLabels(!showLabels)}
            className={`px-3 py-1 rounded text-xs font-mono transition-colors ${
              showLabels ? 'bg-green-900/50 text-green-400 border border-green-500/50' : 'bg-gray-900/50 text-gray-400 border border-gray-500/30'
            }`}
            data-testid="button-labels"
          >
            {showLabels ? '🏷️ ON' : '🏷️ OFF'}
          </button>
        </div>

        <div className="flex flex-wrap gap-1">
          <span className="text-xs font-mono text-green-400/60 mr-1">Categorías:</span>
          {allCategories.map(cat => (
            <button
              key={cat}
              onClick={() => toggleCategory(cat)}
              className={`px-2 py-0.5 rounded text-xs font-mono transition-colors ${
                filters.categories.has(cat)
                  ? getCategoryColor(cat).text + ' bg-gray-900/50 border border-current'
                  : 'text-gray-500 bg-gray-900/30 border border-gray-600/30'
              }`}
              data-testid={`filter-category-${cat}`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap gap-1">
          <span className="text-xs font-mono text-green-400/60 mr-1">Capas:</span>
          {allLayers.map(layer => (
            <button
              key={layer}
              onClick={() => toggleLayer(layer)}
              className={`px-2 py-0.5 rounded text-xs font-mono transition-colors ${
                filters.layers.has(layer)
                  ? 'text-green-400 bg-green-900/50 border border-green-500/50'
                  : 'text-gray-500 bg-gray-900/30 border border-gray-600/30'
              }`}
              data-testid={`filter-layer-${layer}`}
            >
              L{layer}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-mono text-green-400/60">Conexiones mín:</span>
          <input
            type="range"
            min="0"
            max="10"
            value={filters.minConnections}
            onChange={(e) => setFilters(prev => ({ ...prev, minConnections: parseInt(e.target.value) }))}
            className="flex-1 accent-green-500"
            data-testid="slider-connections"
          />
          <span className="text-xs font-mono text-green-400 w-4">{filters.minConnections}</span>
        </div>
      </div>

      <div 
        ref={containerRef}
        className="relative border border-green-500/20 rounded overflow-hidden"
      >
        <canvas
          ref={canvasRef}
          width={600}
          height={400}
          className="w-full cursor-crosshair"
          onClick={handleCanvasClick}
          onMouseMove={handleCanvasMouseMove}
          onMouseDown={() => setIsPanning(true)}
          onMouseUp={() => setIsPanning(false)}
          onMouseLeave={() => { setIsPanning(false); setHoveredNode(null); }}
          onWheel={(e) => {
            e.preventDefault();
            setZoom(prev => Math.max(0.3, Math.min(3, prev - e.deltaY * 0.001)));
          }}
          data-testid="graph-canvas"
        />

        <div className="absolute top-2 right-2 flex flex-col gap-1">
          <button
            onClick={() => setZoom(prev => Math.min(3, prev + 0.2))}
            className="w-6 h-6 bg-black/70 border border-green-500/30 rounded text-green-400 text-xs hover:bg-green-900/50"
            data-testid="button-zoom-in"
          >
            +
          </button>
          <button
            onClick={() => setZoom(prev => Math.max(0.3, prev - 0.2))}
            className="w-6 h-6 bg-black/70 border border-green-500/30 rounded text-green-400 text-xs hover:bg-green-900/50"
            data-testid="button-zoom-out"
          >
            −
          </button>
          <button
            onClick={() => { setZoom(1); setPan({ x: 0, y: 0 }); }}
            className="w-6 h-6 bg-black/70 border border-green-500/30 rounded text-green-400 text-xs hover:bg-green-900/50"
            data-testid="button-reset-view"
          >
            ⟲
          </button>
        </div>

        <div className="absolute bottom-2 left-2 text-xs font-mono text-green-400/50">
          Zoom: {(zoom * 100).toFixed(0)}% | Clic para seleccionar | Arrastra para mover
        </div>
      </div>

      <AnimatePresence>
        {selectedNode && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="mt-4 p-4 bg-gray-900/50 border border-cyan-500/30 rounded"
            data-testid="node-details"
          >
            <div className="flex justify-between items-start mb-3">
              <div>
                <div className={`font-mono font-bold ${getCategoryColor(selectedNode.category).text}`}>
                  {selectedNode.id}
                </div>
                <div className="text-xs text-gray-400">
                  Capa {selectedNode.layer} · {selectedNode.category}
                </div>
              </div>
              <button
                onClick={() => setSelectedNode(null)}
                className="text-gray-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            <div className="text-sm text-green-400/80 mb-3">{selectedNode.desc}</div>

            <div>
              <div className="text-xs font-mono text-green-400/60 mb-1">
                CONEXIONES ({selectedNode.connections.length})
              </div>
              <div className="flex flex-wrap gap-1">
                {selectedNode.connections.map(connId => {
                  const connNode = OMEGA_GRAPH.find(n => n.id === connId);
                  return (
                    <button
                      key={connId}
                      onClick={() => {
                        const node = OMEGA_GRAPH.find(n => n.id === connId);
                        if (node) setSelectedNode(node);
                      }}
                      className={`px-2 py-0.5 rounded text-xs font-mono transition-colors ${
                        connNode ? getCategoryColor(connNode.category).text + ' bg-gray-900/50 border border-current hover:bg-gray-800/50' : 'text-gray-500'
                      }`}
                      data-testid={`connection-${connId}`}
                    >
                      {connId.length > 15 ? connId.slice(0, 15) + '...' : connId}
                    </button>
                  );
                })}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
