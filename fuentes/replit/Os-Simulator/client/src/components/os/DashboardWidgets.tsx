import { useState, useCallback, useEffect } from 'react';
import { motion, Reorder } from 'framer-motion';
import TemporalNexus from './TemporalNexus';
import AnomalyDetector from './AnomalyDetector';
import GraphExplorer from './GraphExplorer';

interface Widget {
  id: string;
  title: string;
  component: string;
  enabled: boolean;
  size: 'small' | 'medium' | 'large';
}

const WIDGET_COMPONENTS: Record<string, React.ComponentType> = {
  'temporal-nexus': TemporalNexus,
  'anomaly-detector': AnomalyDetector,
  'graph-explorer': GraphExplorer,
};

const DEFAULT_WIDGETS: Widget[] = [
  { id: 'temporal-nexus', title: '🌌 Nexo Temporal', component: 'temporal-nexus', enabled: true, size: 'large' },
  { id: 'anomaly-detector', title: '🔬 Detector de Anomalías', component: 'anomaly-detector', enabled: true, size: 'medium' },
  { id: 'graph-explorer', title: '🕸️ Explorador de Grafos', component: 'graph-explorer', enabled: true, size: 'large' },
];

const AVAILABLE_WIDGETS = [
  { id: 'temporal-nexus', title: '🌌 Nexo Temporal', description: 'Time Crystals y Órganos Cuánticos' },
  { id: 'anomaly-detector', title: '🔬 Detector de Anomalías', description: 'Diagnósticos con IA' },
  { id: 'graph-explorer', title: '🕸️ Explorador de Grafos', description: 'OmegAP01nT visualización' },
];

export default function DashboardWidgets() {
  const [widgets, setWidgets] = useState<Widget[]>(() => {
    const saved = localStorage.getItem('aether-dashboard-widgets');
    return saved ? JSON.parse(saved) : DEFAULT_WIDGETS;
  });
  const [isConfiguring, setIsConfiguring] = useState(false);
  const [draggingId, setDraggingId] = useState<string | null>(null);

  useEffect(() => {
    localStorage.setItem('aether-dashboard-widgets', JSON.stringify(widgets));
  }, [widgets]);

  const toggleWidget = useCallback((id: string) => {
    setWidgets(prev => prev.map(w => 
      w.id === id ? { ...w, enabled: !w.enabled } : w
    ));
  }, []);

  const changeWidgetSize = useCallback((id: string, size: 'small' | 'medium' | 'large') => {
    setWidgets(prev => prev.map(w => 
      w.id === id ? { ...w, size } : w
    ));
  }, []);

  const addWidget = useCallback((widgetInfo: typeof AVAILABLE_WIDGETS[0]) => {
    if (widgets.find(w => w.id === widgetInfo.id)) {
      setWidgets(prev => prev.map(w => 
        w.id === widgetInfo.id ? { ...w, enabled: true } : w
      ));
    } else {
      setWidgets(prev => [...prev, {
        id: widgetInfo.id,
        title: widgetInfo.title,
        component: widgetInfo.id,
        enabled: true,
        size: 'medium'
      }]);
    }
  }, [widgets]);

  const resetToDefault = useCallback(() => {
    setWidgets(DEFAULT_WIDGETS);
    localStorage.removeItem('aether-dashboard-widgets');
  }, []);

  const getSizeClass = (size: string) => {
    switch (size) {
      case 'small': return 'col-span-1';
      case 'medium': return 'col-span-1 lg:col-span-1';
      case 'large': return 'col-span-1 lg:col-span-2';
      default: return 'col-span-1';
    }
  };

  const enabledWidgets = widgets.filter(w => w.enabled);

  return (
    <div className="p-4 min-h-screen bg-black" data-testid="dashboard-widgets">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-mono text-green-400">
          ÆTH3R-OS Dashboard v7.2
        </h1>
        <button
          onClick={() => setIsConfiguring(!isConfiguring)}
          className={`px-4 py-2 rounded border text-sm font-mono transition-colors ${
            isConfiguring 
              ? 'bg-cyan-900/50 border-cyan-500/50 text-cyan-400'
              : 'bg-gray-900/50 border-green-500/50 text-green-400 hover:bg-gray-800/50'
          }`}
          data-testid="button-configure"
        >
          {isConfiguring ? '✓ Listo' : '⚙️ Configurar'}
        </button>
      </div>

      {isConfiguring && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
          className="mb-6 p-4 bg-gray-900/50 border border-green-500/30 rounded-lg"
          data-testid="config-panel"
        >
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-green-400 font-mono">Configuración de Widgets</h2>
            <button
              onClick={resetToDefault}
              className="px-3 py-1 text-xs bg-red-900/30 border border-red-500/30 rounded text-red-400 hover:bg-red-900/50"
              data-testid="button-reset"
            >
              Restablecer
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
            {AVAILABLE_WIDGETS.map(widget => {
              const existing = widgets.find(w => w.id === widget.id);
              const isEnabled = existing?.enabled;
              
              return (
                <div
                  key={widget.id}
                  className={`p-3 rounded border transition-colors cursor-pointer ${
                    isEnabled 
                      ? 'bg-green-900/30 border-green-500/50' 
                      : 'bg-gray-900/30 border-gray-500/30 hover:border-gray-500/50'
                  }`}
                  onClick={() => isEnabled ? toggleWidget(widget.id) : addWidget(widget)}
                  data-testid={`widget-toggle-${widget.id}`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-sm">{widget.title}</span>
                    <span className={`text-xs ${isEnabled ? 'text-green-400' : 'text-gray-500'}`}>
                      {isEnabled ? '✓ ON' : '○ OFF'}
                    </span>
                  </div>
                  <div className="text-xs text-gray-400 mt-1">{widget.description}</div>
                </div>
              );
            })}
          </div>

          <div className="text-xs font-mono text-green-400/60 mb-2">
            Arrastra para reordenar widgets activos:
          </div>
          <Reorder.Group
            axis="x"
            values={enabledWidgets}
            onReorder={(newOrder) => {
              const disabledWidgets = widgets.filter(w => !w.enabled);
              setWidgets([...newOrder, ...disabledWidgets]);
            }}
            className="flex flex-wrap gap-2"
          >
            {enabledWidgets.map(widget => (
              <Reorder.Item
                key={widget.id}
                value={widget}
                className="cursor-grab active:cursor-grabbing"
                onDragStart={() => setDraggingId(widget.id)}
                onDragEnd={() => setDraggingId(null)}
              >
                <div
                  className={`px-3 py-2 rounded border font-mono text-xs transition-colors ${
                    draggingId === widget.id
                      ? 'bg-cyan-900/50 border-cyan-500/50 text-cyan-400'
                      : 'bg-gray-900/50 border-green-500/30 text-green-400'
                  }`}
                >
                  <span>{widget.title}</span>
                  <select
                    value={widget.size}
                    onChange={(e) => changeWidgetSize(widget.id, e.target.value as any)}
                    onClick={(e) => e.stopPropagation()}
                    className="ml-2 bg-black/50 border border-green-500/30 rounded px-1 text-xs"
                    data-testid={`widget-size-${widget.id}`}
                  >
                    <option value="small">S</option>
                    <option value="medium">M</option>
                    <option value="large">L</option>
                  </select>
                </div>
              </Reorder.Item>
            ))}
          </Reorder.Group>
        </motion.div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {enabledWidgets.map(widget => {
          const Component = WIDGET_COMPONENTS[widget.component];
          if (!Component) return null;

          return (
            <motion.div
              key={widget.id}
              layout
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className={getSizeClass(widget.size)}
              data-testid={`widget-container-${widget.id}`}
            >
              <Component />
            </motion.div>
          );
        })}
      </div>

      {enabledWidgets.length === 0 && (
        <div className="text-center py-20 text-green-400/50 font-mono">
          <div className="text-4xl mb-4">📦</div>
          <div>No hay widgets activos</div>
          <div className="text-sm mt-2">Haz clic en "Configurar" para añadir widgets</div>
        </div>
      )}
    </div>
  );
}
