import { useState, useCallback, useRef, useEffect, useMemo } from 'react';
import {
  buildTreeFromFiles,
  formatSize,
  type FolderNode,
  type FileTypeInfo,
  type FileEntry,
  type DeviceScan,
  type DriveType,
} from './folderTree';
import { Tour, DEMO_TREE, type TourStep } from './Tour';
import { FolderTreemap } from './FolderTreemap';
import { Explorer } from './Explorer';
import type { ExplorerAPI } from './explorerApi';

declare global {
  interface Window {
    electronAPI?: {
      selectFolder: () => Promise<string | null>;
      scanFolder: (folderPath: string) => Promise<FolderNode>;
      listDevices: () => Promise<DeviceScan>;
    } & ExplorerAPI;
  }
}

function cleanErr(e: unknown): string {
  const msg = e instanceof Error ? e.message : String(e);
  const idx = msg.lastIndexOf('Error: ');
  return idx >= 0 ? msg.slice(idx + 'Error: '.length) : msg;
}

function driveIcon(type: DriveType): string {
  switch (type) {
    case 'removable': return '🔌';
    case 'fixed': return '💽';
    case 'network': return '🌐';
    case 'cd': return '💿';
    case 'ram': return '⚡';
    default: return '📁';
  }
}

function driveTypeLabel(type: DriveType): string {
  switch (type) {
    case 'removable': return 'Unidad extraíble (USB/SD)';
    case 'fixed': return 'Disco local';
    case 'network': return 'Unidad de red';
    case 'cd': return 'Unidad óptica';
    case 'ram': return 'Disco RAM';
    default: return 'Unidad';
  }
}

const TOUR_STEPS: TourStep[] = [
  {
    selector: '[data-tour="select"]',
    title: 'Selecciona una carpeta',
    body: 'Empieza aquí: elige la carpeta que quieres analizar. La app revisará todo su contenido, incluidas las subcarpetas.',
  },
  {
    selector: '[data-tour="summary"]',
    title: 'Resumen general',
    body: 'De un vistazo ves el tamaño total de la carpeta, cuántas subcarpetas tiene y cuántos tipos de archivo distintos contiene.',
  },
  {
    selector: '[data-tour="folders"]',
    title: 'Explora carpeta por carpeta',
    body: 'Puedes ver tus carpetas de dos formas: como lista (cada carpeta con su peso y una barra comparativa) o como treemap, un mapa visual donde el tamaño de cada bloque es proporcional a su peso. Cambia entre ambas con los botones de arriba.',
  },
  {
    selector: '[data-tour="types"]',
    title: 'Tipos de archivo por carpeta',
    body: 'Pulsa el botón “tipos” de cualquier carpeta para ver qué tipos de archivo ocupan su espacio, contando también los de sus subcarpetas.',
  },
  {
    selector: '[data-tour="global-types"]',
    title: 'Tipos en toda la carpeta',
    body: 'Este panel resume todos los tipos de archivo de la carpeta completa, ordenados del que más pesa al que menos. Pulsa en cualquier tipo para desplegar los archivos concretos, con su nombre y su peso. ¡Listo! Ahora pruébalo tú con estos datos de ejemplo.',
  },
];

const TYPE_COLORS = [
  '#4d7eff', '#22c55e', '#f59e0b', '#a855f7', '#ef4444',
  '#06b6d4', '#f97316', '#ec4899', '#10b981', '#8b5cf6',
];

function getTypeColor(index: number) {
  return TYPE_COLORS[index % TYPE_COLORS.length];
}

function SizeBar({ size, maxSize, color = '#4d7eff' }: { size: number; maxSize: number; color?: string }) {
  const pct = maxSize > 0 ? Math.max(0.5, (size / maxSize) * 100) : 0;
  return (
    <div className="h-1.5 rounded-full bg-white/10 overflow-hidden flex-1 max-w-48 min-w-16">
      <div
        className="h-full rounded-full transition-all duration-300"
        style={{ width: `${pct}%`, backgroundColor: color }}
      />
    </div>
  );
}

function FileTypeBreakdown({ fileTypes, totalSize }: { fileTypes: FileTypeInfo[]; totalSize: number }) {
  if (fileTypes.length === 0) return null;
  return (
    <div className="mt-2 space-y-1 pl-2 border-l border-white/10">
      {fileTypes.map((ft, i) => (
        <div key={ft.ext} className="flex items-center gap-3 py-0.5">
          <span className="text-xs font-mono w-24 truncate shrink-0" style={{ color: getTypeColor(i) }}>
            {ft.ext}
          </span>
          <SizeBar size={ft.size} maxSize={totalSize} color={getTypeColor(i)} />
          <span className="text-xs font-mono text-white/50 w-20 text-right shrink-0">
            {formatSize(ft.size)}
          </span>
          <span className="text-xs text-white/30 w-16 text-right shrink-0">{ft.count} arch.</span>
        </div>
      ))}
    </div>
  );
}

function FolderNodeItem({ node, maxSize, depth }: { node: FolderNode; maxSize: number; depth: number }) {
  const [expanded, setExpanded] = useState(depth === 0);
  const [showTypes, setShowTypes] = useState(false);
  const hasChildren = node.children.length > 0;
  const hasTypes = node.fileTypes.length > 0;

  return (
    <div className={depth > 0 ? 'border-l border-white/8 pl-3 ml-2' : ''}>
      <div
        className="group flex items-center gap-2 py-1.5 px-2 rounded-md hover:bg-white/5 transition-colors cursor-pointer"
        onClick={() => hasChildren && setExpanded(e => !e)}
      >
        <span className="w-4 shrink-0 text-white/30 text-xs">
          {hasChildren ? (expanded ? '▾' : '▸') : ' '}
        </span>
        <span className="text-base shrink-0">{expanded ? '📂' : '📁'}</span>
        <span className="text-sm font-medium text-white/90 truncate flex-1 min-w-0" title={node.path}>
          {node.name}
        </span>
        <SizeBar size={node.totalSize} maxSize={maxSize} color="#4d7eff" />
        <span className="text-sm font-mono text-white/70 w-20 text-right shrink-0">
          {formatSize(node.totalSize)}
        </span>
        {hasTypes && (
          <button
            data-tour={depth === 0 ? 'types' : undefined}
            className="text-xs px-1.5 py-0.5 rounded border border-white/15 text-white/40 hover:text-white/70 hover:border-white/30 transition-colors shrink-0"
            onClick={e => { e.stopPropagation(); setShowTypes(v => !v); }}
          >
            {node.fileTypes.length} tipos
          </button>
        )}
      </div>

      {showTypes && (
        <div className="px-8 pb-1">
          <FileTypeBreakdown fileTypes={node.fileTypes} totalSize={node.totalSize} />
        </div>
      )}

      {expanded && hasChildren && (
        <div className="mt-0.5">
          {node.children.map(child => (
            <FolderNodeItem key={child.path} node={child} maxSize={node.totalSize} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  );
}

const FILES_SHOWN_LIMIT = 50;

function GlobalTypeRow({
  ft,
  index,
  totalSize,
  files,
}: {
  ft: FileTypeInfo;
  index: number;
  totalSize: number;
  files: FileEntry[];
}) {
  const [open, setOpen] = useState(false);
  const color = getTypeColor(index);
  const pct = totalSize > 0 ? (ft.size / totalSize) * 100 : 0;
  const shown = open ? files.slice(0, FILES_SHOWN_LIMIT) : [];

  return (
    <div>
      <div
        className="flex items-center gap-3 cursor-pointer rounded-md px-1 -mx-1 py-0.5 hover:bg-white/5 transition-colors"
        onClick={() => setOpen(o => !o)}
      >
        <span className="w-4 shrink-0 text-white/30 text-xs">{open ? '▾' : '▸'}</span>
        <span className="text-xs font-mono w-24 truncate shrink-0" style={{ color }}>
          {ft.ext}
        </span>
        <div className="flex-1 h-2 rounded-full bg-white/10 overflow-hidden">
          <div className="h-full rounded-full" style={{ width: `${pct}%`, backgroundColor: color }} />
        </div>
        <span className="text-xs font-mono text-muted-foreground w-20 text-right shrink-0">
          {formatSize(ft.size)}
        </span>
        <span className="text-xs text-muted-foreground/50 w-16 text-right shrink-0">{ft.count} arch.</span>
        <span className="text-xs text-muted-foreground/40 w-12 text-right shrink-0">{pct.toFixed(1)}%</span>
      </div>

      {open && (
        <div className="mt-1 mb-2 ml-7 pl-3 border-l border-white/10 space-y-0.5">
          {shown.map((f, idx) => (
            <div key={`${f.path}-${idx}`} className="flex items-center gap-3 py-0.5">
              <span className="text-xs text-white/25 w-7 text-right shrink-0 font-mono">{idx + 1}.</span>
              <span className="text-xs text-foreground/80 truncate flex-1 min-w-0" title={f.path}>
                {f.name}
              </span>
              <span className="text-xs font-mono text-muted-foreground/70 w-20 text-right shrink-0">
                {formatSize(f.size)}
              </span>
            </div>
          ))}
          {files.length > FILES_SHOWN_LIMIT && (
            <p className="text-xs text-muted-foreground/40 pt-1">
              …y {files.length - FILES_SHOWN_LIMIT} archivos más
            </p>
          )}
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [result, setResult] = useState<FolderNode | null>(null);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState('');
  const [tourActive, setTourActive] = useState(false);
  const [isDemo, setIsDemo] = useState(false);
  const [devices, setDevices] = useState<DeviceScan | null>(null);
  const [loadingDevices, setLoadingDevices] = useState(false);
  const [view, setView] = useState<'list' | 'treemap' | 'explorer'>('treemap');
  const inputRef = useRef<HTMLInputElement>(null);
  const editorDirtyRef = useRef(false);

  const handleEditorDirty = useCallback((dirty: boolean) => {
    editorDirtyRef.current = dirty;
    try { window.electronAPI?.setEditorDirty?.(dirty); } catch { /* ignore */ }
  }, []);

  const confirmDiscardEditor = useCallback(() => {
    if (!editorDirtyRef.current) return true;
    const ok = window.confirm('Hay cambios sin guardar en el editor. ¿Descartarlos?');
    return ok;
  }, [handleEditorDirty]);

  const isElectron = typeof window !== 'undefined' && !!window.electronAPI;
  const effectiveView = tourActive ? 'list' : view;

  const scanPath = useCallback(async (folderPath: string) => {
    if (!confirmDiscardEditor()) return;
    setError(null);
    setIsDemo(false);
    setResult(null);
    setScanning(true);
    setProgress(`Escaneando ${folderPath}…`);
    try {
      const data = await window.electronAPI!.scanFolder(folderPath);
      setResult(data);
    } catch (e) {
      setError(cleanErr(e));
    } finally {
      setScanning(false);
      setProgress('');
    }
  }, [confirmDiscardEditor]);

  const refreshAnalysis = useCallback(async () => {
    const root = result?.path;
    if (!root || !window.electronAPI) return;
    const data = await window.electronAPI.scanFolder(root);
    setResult(data);
  }, [result?.path]);

  const loadDevices = useCallback(async () => {
    if (!isElectron) return;
    setLoadingDevices(true);
    try {
      const d = await window.electronAPI!.listDevices();
      setDevices(d);
    } catch {
      setDevices({ drives: [], portableDevices: [], platform: '' });
    } finally {
      setLoadingDevices(false);
    }
  }, [isElectron]);

  const handleSelectFolder = useCallback(async () => {
    setError(null);
    setIsDemo(false);

    if (isElectron) {
      const folderPath = await window.electronAPI!.selectFolder();
      if (!folderPath) return;
      await scanPath(folderPath);
    } else {
      inputRef.current?.click();
    }
  }, [isElectron, scanPath, confirmDiscardEditor]);

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const fileList = e.target.files;
    if (!fileList || fileList.length === 0) return;
    if (!confirmDiscardEditor()) { if (inputRef.current) inputRef.current.value = ''; return; }

    setError(null);
    setResult(null);
    setIsDemo(false);
    setScanning(true);
    setProgress('Procesando archivos…');

    // Defer heavy work so the spinner can render
    setTimeout(() => {
      try {
        const files = Array.from(fileList);
        const tree = buildTreeFromFiles(files);
        if (!tree) {
          setError('La carpeta está vacía o no se pudo leer.');
        } else {
          setResult(tree);
        }
      } catch (err) {
        setError('Error al procesar la carpeta: ' + String(err));
      } finally {
        setScanning(false);
        setProgress('');
        if (inputRef.current) inputRef.current.value = '';
      }
    }, 50);
  }, [confirmDiscardEditor]);

  const startTour = useCallback(() => {
    setResult(prev => {
      if (!prev) {
        setIsDemo(true);
        return DEMO_TREE;
      }
      return prev;
    });
    setError(null);
    setTourActive(true);
  }, [confirmDiscardEditor]);

  const finishTour = useCallback(() => {
    setTourActive(false);
    try {
      localStorage.setItem('fa-tutorial-seen', '1');
    } catch {
      /* localStorage no disponible */
    }
  }, []);

  const exitDemo = useCallback(() => {
    if (!confirmDiscardEditor()) return;
    setIsDemo(false);
    setResult(null);
  }, [confirmDiscardEditor]);

  useEffect(() => {
    let seen = false;
    try {
      seen = localStorage.getItem('fa-tutorial-seen') === '1';
    } catch {
      /* localStorage no disponible */
    }
    if (!seen) {
      setResult(DEMO_TREE);
      setIsDemo(true);
      setTourActive(true);
    }
  }, []);

  useEffect(() => {
    if (isElectron) loadDevices();
  }, [isElectron, loadDevices]);

  const globalTypes = result ? result.fileTypes : [];

  const filesByType = useMemo(() => {
    const map: Record<string, FileEntry[]> = {};
    if (!result) return map;
    const walk = (node: FolderNode) => {
      for (const f of node.files) {
        (map[f.ext] ??= []).push(f);
      }
      for (const child of node.children) walk(child);
    };
    walk(result);
    for (const ext of Object.keys(map)) {
      map[ext].sort((a, b) => b.size - a.size);
    }
    return map;
  }, [result]);

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Hidden directory input for web mode */}
      <input
        ref={inputRef}
        type="file"
        /* @ts-expect-error non-standard directory attributes */
        webkitdirectory=""
        directory=""
        multiple
        className="hidden"
        onChange={handleFileInput}
      />

      {/* Header */}
      <header className="border-b border-border bg-card px-6 py-4 flex items-center gap-4 shrink-0">
        <div className="flex items-center gap-3 flex-1">
          <span className="text-2xl">🗂️</span>
          <div>
            <h1 className="text-base font-semibold text-foreground leading-none">
              Analizador de Carpetas
            </h1>
            <p className="text-xs text-muted-foreground mt-0.5">
              Peso de carpetas y tipos de archivo
            </p>
          </div>
        </div>

        <button
          onClick={startTour}
          className="flex items-center gap-1.5 px-3 py-2 rounded-md border border-border text-sm text-muted-foreground hover:text-foreground hover:border-white/30 transition-colors shrink-0"
        >
          <span>💡</span>
          <span className="hidden sm:inline">¿Cómo funciona?</span>
        </button>

        <button
          data-tour="select"
          onClick={handleSelectFolder}
          disabled={scanning}
          className="flex items-center gap-2 px-4 py-2 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 active:opacity-80 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {scanning ? (
            <>
              <span className="animate-spin inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full" />
              Escaneando…
            </>
          ) : (
            <>
              <span>📂</span>
              Seleccionar carpeta
            </>
          )}
        </button>
      </header>

      {/* Main */}
      <main className="flex-1 overflow-auto p-4">
        {isDemo && (
          <div className="mx-auto max-w-5xl mb-3 flex items-center gap-3 px-4 py-2 rounded-md bg-primary/10 border border-primary/30 text-sm">
            <span>🧪</span>
            <span className="flex-1 text-foreground/80">
              Estás viendo <strong className="font-semibold">datos de ejemplo</strong> para mostrar cómo funciona.
            </span>
            <button onClick={startTour} className="text-xs text-primary hover:underline shrink-0">
              Ver tutorial
            </button>
            <button onClick={exitDemo} className="text-xs text-muted-foreground hover:text-foreground shrink-0">
              Salir
            </button>
          </div>
        )}
        {scanning && progress && (
          <div className="text-sm text-muted-foreground text-center py-8 animate-pulse">{progress}</div>
        )}

        {error && (
          <div className="mx-auto max-w-xl mt-8 px-4 py-3 rounded-md bg-destructive/15 border border-destructive/30 text-sm text-destructive-foreground">
            {error}
          </div>
        )}

        {isElectron && !scanning && !result && (
          <div data-tour="devices" className="mx-auto max-w-2xl mt-4">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-sm font-semibold text-foreground flex items-center gap-2">
                <span>🔌</span> Dispositivos y unidades detectados
              </h2>
              <button
                onClick={loadDevices}
                disabled={loadingDevices}
                className="text-xs px-2.5 py-1 rounded border border-border text-muted-foreground hover:text-foreground hover:border-white/30 transition-colors disabled:opacity-50"
              >
                {loadingDevices ? 'Buscando…' : '🔄 Actualizar'}
              </button>
            </div>

            {devices && devices.drives.length > 0 ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {devices.drives.map(d => (
                  <button
                    key={d.path}
                    disabled={!d.readable}
                    onClick={() => scanPath(d.path)}
                    title={d.readable ? `Analizar ${d.path}` : 'No se puede leer esta unidad'}
                    className="flex items-center gap-3 px-3 py-2.5 rounded-lg border border-border bg-card text-left hover:border-primary/50 hover:bg-white/5 transition-colors disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:border-border disabled:hover:bg-card"
                  >
                    <span className="text-xl shrink-0">{driveIcon(d.type)}</span>
                    <div className="min-w-0 flex-1">
                      <div className="text-sm text-foreground truncate">{d.label}</div>
                      <div className="text-xs text-muted-foreground/60 truncate">
                        {driveTypeLabel(d.type)}
                        {typeof d.totalSize === 'number' ? ` · ${formatSize(d.totalSize)}` : ''}
                        {typeof d.freeSize === 'number' && typeof d.totalSize === 'number'
                          ? ` · ${formatSize(d.freeSize)} libres`
                          : ''}
                      </div>
                    </div>
                    {d.type === 'removable' && (
                      <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-primary/20 text-primary shrink-0">
                        USB
                      </span>
                    )}
                  </button>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground/60 px-1 py-2">
                {loadingDevices
                  ? 'Buscando dispositivos…'
                  : 'No se detectaron unidades extraíbles. Conecta un USB o una tarjeta SD y pulsa Actualizar.'}
              </p>
            )}

            {devices && devices.portableDevices.length > 0 && (
              <div className="mt-4 px-3 py-3 rounded-lg border border-amber-500/30 bg-amber-500/10">
                <div className="text-xs font-medium text-amber-200/90 mb-1.5 flex items-center gap-2">
                  <span>📱</span> Dispositivos portátiles detectados (no accesibles directamente)
                </div>
                <ul className="text-xs text-muted-foreground/80 space-y-0.5 mb-2">
                  {devices.portableDevices.map((p, i) => (
                    <li key={i} className="truncate">• {p.name}</li>
                  ))}
                </ul>
                <p className="text-xs text-muted-foreground/60 leading-relaxed">
                  Los móviles y cámaras usan el protocolo <strong>MTP</strong> y no aparecen como una
                  unidad con letra, así que no se pueden leer directamente. Para analizarlos, copia la
                  carpeta al PC, o saca la tarjeta SD y conéctala con un lector (aparecerá arriba como
                  unidad USB).
                </p>
              </div>
            )}

            <div className="mt-5 text-center">
              <span className="text-xs text-muted-foreground/50">o </span>
              <button onClick={handleSelectFolder} className="text-xs text-primary hover:underline">
                elige una carpeta manualmente
              </button>
            </div>
          </div>
        )}

        {!isElectron && !scanning && !result && !error && (
          <div className="flex flex-col items-center justify-center h-96 text-center gap-4">
            <span className="text-6xl opacity-30">📁</span>
            <div>
              <p className="text-muted-foreground text-sm">
                Selecciona una carpeta para analizar su contenido
              </p>
              <p className="text-muted-foreground/50 text-xs mt-1">
                Muestra el peso total, subcarpetas y tipos de archivo
              </p>
            </div>
            <p className="text-muted-foreground/40 text-xs max-w-sm leading-relaxed">
              Nota: un móvil conectado por USB (MTP) no se puede leer desde el navegador. La app de
              escritorio detecta automáticamente las unidades USB y tarjetas SD conectadas.
            </p>
          </div>
        )}

        {result && !scanning && (
          <div className="max-w-5xl mx-auto">
            {/* Summary */}
            <div data-tour="summary" className="mb-4 px-4 py-3 rounded-lg bg-card border border-border flex flex-wrap items-center gap-6">
              <div>
                <div className="text-xs text-muted-foreground uppercase tracking-wide font-medium">
                  Tamaño total
                </div>
                <div className="text-2xl font-bold text-primary font-mono">
                  {formatSize(result.totalSize)}
                </div>
              </div>
              <div>
                <div className="text-xs text-muted-foreground uppercase tracking-wide font-medium">
                  Subcarpetas
                </div>
                <div className="text-xl font-semibold text-foreground font-mono">
                  {result.children.length}
                </div>
              </div>
              <div>
                <div className="text-xs text-muted-foreground uppercase tracking-wide font-medium">
                  Tipos de archivo
                </div>
                <div className="text-xl font-semibold text-foreground font-mono">
                  {globalTypes.length}
                </div>
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-xs text-muted-foreground font-mono truncate" title={result.path}>
                  {result.path}
                </div>
              </div>
            </div>

            {/* View toggle */}
            <div className="mb-3 flex items-center gap-2">
              <div className="inline-flex rounded-lg border border-border bg-card p-0.5">
                <button
                  onClick={() => setView('treemap')}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    effectiveView === 'treemap'
                      ? 'bg-primary text-primary-foreground'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  🗺️ Treemap
                </button>
                <button
                  onClick={() => setView('list')}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    effectiveView === 'list'
                      ? 'bg-primary text-primary-foreground'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  📋 Lista
                </button>
                <button
                  data-testid="button-view-explorer"
                  onClick={() => setView('explorer')}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    effectiveView === 'explorer'
                      ? 'bg-primary text-primary-foreground'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  Explorador
                </button>
              </div>
            </div>

            <div className={effectiveView === 'explorer' ? '' : 'hidden'}>
              <Explorer
                key={result.path + (isDemo ? ':demo' : '')}
                root={result}
                editable={isElectron && !isDemo}
                onDirtyChange={handleEditorDirty}
                onRefreshAnalysis={refreshAnalysis}
              />
            </div>

            <div data-tour="folders" className={effectiveView === 'explorer' ? 'hidden' : ''}>
              {effectiveView === 'explorer' ? null : effectiveView === 'treemap' ? (
                <FolderTreemap root={result} />
              ) : (
                <>
                  {/* Legend */}
                  <div className="mb-2 flex items-center gap-6 px-2 text-xs text-muted-foreground/60">
                    <span className="w-4" />
                    <span className="w-5" />
                    <span className="flex-1">Nombre</span>
                    <span className="flex-1 max-w-48 min-w-16">Tamaño relativo</span>
                    <span className="w-20 text-right">Tamaño</span>
                    <span className="w-16 text-right" />
                  </div>

                  {/* Tree */}
                  <div className="rounded-lg bg-card border border-border p-2">
                    <FolderNodeItem node={result} maxSize={result.totalSize} depth={0} />
                  </div>
                </>
              )}
            </div>

            {/* Global file type summary */}
            {globalTypes.length > 0 && (
              <div data-tour="global-types" className="mt-4 rounded-lg bg-card border border-border p-4">
                <h2 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                  <span>📊</span>
                  Tipos de archivo en toda la carpeta
                </h2>
                <p className="text-xs text-muted-foreground/50 mb-2">
                  Pulsa un tipo para ver los archivos que contiene.
                </p>
                <div className="space-y-1">
                  {globalTypes.slice(0, 20).map((ft, i) => (
                    <GlobalTypeRow
                      key={ft.ext}
                      ft={ft}
                      index={i}
                      totalSize={result.totalSize}
                      files={filesByType[ft.ext] ?? []}
                    />
                  ))}
                  {globalTypes.length > 20 && (
                    <p className="text-xs text-muted-foreground/40 text-center pt-1">
                      …y {globalTypes.length - 20} tipos más
                    </p>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-border px-6 py-2 flex items-center justify-between shrink-0">
        <span className="text-xs text-muted-foreground/40">
          {isElectron ? 'Modo escritorio' : 'Modo web'}
        </span>
        {result && (
          <button
            onClick={exitDemo}
            className="text-xs text-muted-foreground/50 hover:text-muted-foreground transition-colors"
          >
            Limpiar
          </button>
        )}
      </footer>

      {tourActive && <Tour steps={TOUR_STEPS} onFinish={finishTour} />}
    </div>
  );
}
