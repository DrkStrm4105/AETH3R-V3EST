import { useState, useMemo, useRef, useEffect, useCallback } from 'react';
import { Treemap, ResponsiveContainer } from 'recharts';
import { formatSize, type FolderNode } from './folderTree';

const PALETTE = [
  '#4d7eff', '#22c55e', '#f59e0b', '#a855f7', '#ef4444',
  '#06b6d4', '#f97316', '#ec4899', '#10b981', '#8b5cf6',
  '#eab308', '#3b82f6', '#14b8a6', '#f43f5e', '#84cc16',
];

const FOLDER_FILL = '#1f6feb';
const ITEM_CAP = 80;

function colorFor(key: string): string {
  let h = 0;
  for (let i = 0; i < key.length; i++) h = (h * 31 + key.charCodeAt(i)) >>> 0;
  return PALETTE[h % PALETTE.length];
}

function truncate(s: string, max: number): string {
  if (max <= 1) return '';
  return s.length > max ? s.slice(0, Math.max(1, max - 1)) + '…' : s;
}

interface Datum {
  name: string;
  size: number;
  kind: 'folder' | 'file';
  ext?: string;
  folderIdx?: number;
}

interface CellProps {
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  depth?: number;
  name?: string;
  size?: number;
  kind?: 'folder' | 'file';
  ext?: string;
  folderIdx?: number;
  onDrill: (idx: number) => void;
}

function TreemapCell(props: CellProps) {
  const { x = 0, y = 0, width = 0, height = 0, depth = 1, name = '', size = 0, kind, ext, folderIdx, onDrill } = props;
  if (depth !== 1 || width <= 0 || height <= 0) return null;

  const isFolder = kind === 'folder';
  const fill = isFolder ? FOLDER_FILL : colorFor(ext || name);
  const clickable = isFolder && typeof folderIdx === 'number';
  const showLabel = width > 50 && height > 28;

  return (
    <g
      onClick={clickable ? () => onDrill(folderIdx!) : undefined}
      style={{ cursor: clickable ? 'pointer' : 'default' }}
    >
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        fill={fill}
        fillOpacity={isFolder ? 0.9 : 0.7}
        stroke="#0b0f17"
        strokeWidth={1}
        rx={2}
      />
      {showLabel && (
        <>
          <text x={x + 6} y={y + 16} fill="#ffffff" fontSize={11} fontWeight={isFolder ? 600 : 400} style={{ pointerEvents: 'none' }}>
            {(isFolder ? '📁 ' : '') + truncate(name, Math.floor(width / 7))}
          </text>
          <text x={x + 6} y={y + 30} fill="rgba(255,255,255,0.8)" fontSize={10} style={{ pointerEvents: 'none' }}>
            {formatSize(size)}
          </text>
        </>
      )}
    </g>
  );
}

export function FolderTreemap({ root }: { root: FolderNode }) {
  const [path, setPath] = useState<FolderNode[]>([root]);
  const folderMapRef = useRef<Record<number, FolderNode>>({});

  useEffect(() => {
    setPath([root]);
  }, [root]);

  const current = path[path.length - 1] ?? root;

  const data = useMemo<Datum[]>(() => {
    const map: Record<number, FolderNode> = {};
    const folders: Datum[] = current.children
      .filter(c => c.totalSize > 0)
      .map((c, i) => {
        map[i] = c;
        return { name: c.name, size: c.totalSize, kind: 'folder' as const, folderIdx: i };
      });
    folderMapRef.current = map;

    const files: Datum[] = current.files
      .filter(f => f.size > 0)
      .map(f => ({ name: f.name, size: f.size, kind: 'file' as const, ext: f.ext }));

    const all = [...folders, ...files].sort((a, b) => b.size - a.size);
    if (all.length <= ITEM_CAP) return all;

    const top = all.slice(0, ITEM_CAP);
    const restSize = all.slice(ITEM_CAP).reduce((s, d) => s + d.size, 0);
    if (restSize > 0) {
      top.push({ name: `… ${all.length - ITEM_CAP} elementos más`, size: restSize, kind: 'file', ext: '' });
    }
    return top;
  }, [current]);

  const drillTo = useCallback((idx: number) => {
    const folder = folderMapRef.current[idx];
    if (folder) setPath(p => [...p, folder]);
  }, []);

  const goToCrumb = useCallback((index: number) => {
    setPath(p => p.slice(0, index + 1));
  }, []);

  return (
    <div>
      {/* Breadcrumb */}
      <div className="flex items-center gap-1 flex-wrap text-xs text-muted-foreground mb-2 px-1">
        {path.map((node, i) => {
          const isLast = i === path.length - 1;
          return (
            <span key={i} className="flex items-center gap-1">
              {i > 0 && <span className="text-muted-foreground/40">/</span>}
              <button
                onClick={() => goToCrumb(i)}
                disabled={isLast}
                className={
                  isLast
                    ? 'font-medium text-foreground cursor-default'
                    : 'text-primary hover:underline'
                }
              >
                {i === 0 ? '🏠 Inicio' : node.name}
              </button>
            </span>
          );
        })}
        <span className="ml-auto text-muted-foreground/50 font-mono">{formatSize(current.totalSize)}</span>
      </div>

      <p className="text-xs text-muted-foreground/50 mb-2 px-1">
        Cada rectángulo es una carpeta o archivo; su tamaño es proporcional al peso. Pulsa una carpeta
        para entrar y usa las migas de arriba para volver.
      </p>

      {data.length > 0 ? (
        <div className="w-full h-[60vh] min-h-[20rem] rounded-lg overflow-hidden border border-border bg-card">
          <ResponsiveContainer width="100%" height="100%">
            <Treemap
              data={data}
              dataKey="size"
              stroke="#0b0f17"
              isAnimationActive={false}
              content={<TreemapCell onDrill={drillTo} />}
            />
          </ResponsiveContainer>
        </div>
      ) : (
        <div className="w-full h-48 rounded-lg border border-border bg-card flex items-center justify-center text-sm text-muted-foreground/60">
          Esta carpeta está vacía.
        </div>
      )}
    </div>
  );
}
