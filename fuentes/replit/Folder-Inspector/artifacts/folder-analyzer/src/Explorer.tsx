import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { formatSize, type FolderNode } from './folderTree';
import type { ExplorerEntry } from './explorerApi';

const MAX_TEXT_BYTES = 2 * 1024 * 1024;

function cleanErr(e: unknown): string {
  const msg = e instanceof Error ? e.message : String(e);
  const idx = msg.lastIndexOf('Error: ');
  return idx >= 0 ? msg.slice(idx + 'Error: '.length) : msg;
}

function sepOf(p: string) {
  return p.includes('\\') && !p.includes('/') ? '\\' : '/';
}
function joinPath(base: string, name: string) {
  const sep = sepOf(base);
  return base.endsWith('/') || base.endsWith('\\') ? base + name : base + sep + name;
}
function trimSep(p: string) {
  return p.length > 1 && /[\\/]$/.test(p) && !/^[A-Za-z]:[\\/]$/.test(p) ? p.slice(0, -1) : p;
}
function extOf(name: string) {
  const i = name.lastIndexOf('.');
  return i > 0 ? name.slice(i + 1).toLowerCase() : '';
}
function findNode(node: FolderNode, path: string): FolderNode | null {
  if (trimSep(node.path) === trimSep(path)) return node;
  for (const c of node.children) {
    const r = findNode(c, path);
    if (r) return r;
  }
  return null;
}
function invalidName(name: string): string | null {
  const n = name.trim();
  if (!n) return 'El nombre no puede estar vacío.';
  if (n === '.' || n === '..') return 'Nombre no válido.';
  if (/[\\/:*?"<>|\x00-\x1f]/.test(n)) return 'El nombre contiene caracteres no permitidos.';
  return null;
}

type SortKey = 'name' | 'size' | 'type';
type DialogState =
  | { mode: 'create'; kind: 'file' | 'directory' }
  | { mode: 'rename'; entry: ExplorerEntry }
  | null;

function NameDialog({
  title, label, initial, busy, error, onCancel, onSubmit,
}: {
  title: string; label: string; initial: string; busy: boolean; error: string | null;
  onCancel: () => void; onSubmit: (name: string) => void;
}) {
  const [value, setValue] = useState(initial);
  const [localErr, setLocalErr] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    el.focus();
    const dot = initial.lastIndexOf('.');
    el.setSelectionRange(0, dot > 0 ? dot : initial.length);
  }, [initial]);
  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const err = invalidName(value);
    setLocalErr(err);
    if (!err) onSubmit(value.trim());
  };
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
      onMouseDown={e => { if (e.target === e.currentTarget && !busy) onCancel(); }}
      onKeyDown={e => { if (e.key === 'Escape' && !busy) onCancel(); }}
    >
      <form
        role="dialog"
        aria-modal="true"
        aria-labelledby="explorer-dialog-title"
        onSubmit={submit}
        className="w-full max-w-sm rounded-lg bg-card border border-border p-4 shadow-xl"
      >
        <h2 id="explorer-dialog-title" className="text-sm font-semibold text-foreground mb-3">{title}</h2>
        <label htmlFor="explorer-dialog-input" className="block text-xs text-muted-foreground mb-1">{label}</label>
        <input
          id="explorer-dialog-input"
          data-testid="input-explorer-name"
          ref={inputRef}
          value={value}
          disabled={busy}
          onChange={e => { setValue(e.target.value); setLocalErr(null); }}
          aria-invalid={!!(localErr || error)}
          aria-describedby="explorer-dialog-error"
          className="w-full px-2.5 py-1.5 rounded-md bg-background border border-border text-sm text-foreground font-mono focus:outline-none focus:border-primary"
        />
        <p id="explorer-dialog-error" role="alert" className="min-h-4 mt-1.5 text-xs text-destructive">
          {localErr || error || ''}
        </p>
        <div className="mt-2 flex justify-end gap-2">
          <button
            type="button"
            onClick={onCancel}
            disabled={busy}
            className="text-xs px-2.5 py-1 rounded border border-border text-muted-foreground hover:text-foreground hover:border-white/30 transition-colors disabled:opacity-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            data-testid="button-explorer-dialog-submit"
            disabled={busy}
            className="text-xs px-3 py-1 rounded bg-primary text-primary-foreground font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {busy ? 'Guardando…' : 'Aceptar'}
          </button>
        </div>
      </form>
    </div>
  );
}

export function Explorer({
  root, editable, onDirtyChange, onRefreshAnalysis,
}: {
  root: FolderNode;
  editable: boolean;
  onDirtyChange: (dirty: boolean) => void;
  onRefreshAnalysis: () => Promise<void>;
}) {
  const rootPath = root.path;
  const [current, setCurrent] = useState(rootPath);
  const [history, setHistory] = useState<string[]>([]);
  const [entries, setEntries] = useState<ExplorerEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [listError, setListError] = useState<string | null>(null);
  const [sort, setSort] = useState<SortKey>('name');
  const [selected, setSelected] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [dialog, setDialog] = useState<DialogState>(null);
  const [dialogErr, setDialogErr] = useState<string | null>(null);
  const [doc, setDoc] = useState<{ path: string; name: string; revision: string; original: string } | null>(null);
  const [draft, setDraft] = useState('');
  const [editorErr, setEditorErr] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const dirty = !!doc && draft !== doc.original;
  const onDirtyRef = useRef(onDirtyChange);
  onDirtyRef.current = onDirtyChange;
  useEffect(() => { onDirtyRef.current(dirty); }, [dirty]);
  useEffect(() => () => onDirtyRef.current(false), []);

  const api = editable ? window.electronAPI : undefined;

  const load = useCallback(async (path: string) => {
    if (api) {
      setLoading(true);
      setListError(null);
      try {
        const listed = await api.listDirectory(path);
        const analyzed = findNode(root, path);
        const sizes = new Map(analyzed?.children.map(child => [child.path, child.totalSize]));
        setEntries(listed.map(entry => entry.kind === 'directory'
          ? { ...entry, size: sizes.get(entry.path) ?? entry.size } : entry));
      } catch (e) {
        setListError(cleanErr(e));
        setEntries([]);
      } finally {
        setLoading(false);
      }
    } else {
      const node = findNode(root, path);
      if (!node) { setListError('Carpeta no encontrada en el análisis.'); setEntries([]); return; }
      setListError(null);
      setEntries([
        ...node.children.map(c => ({ name: c.name, path: c.path, kind: 'directory' as const, size: c.totalSize })),
        ...node.files.map(f => ({ name: f.name, path: f.path, kind: 'file' as const, size: f.size })),
      ]);
    }
  }, [api, root]);

  useEffect(() => { load(current); }, [current, load]);

  const confirmDiscard = () => !dirty || window.confirm('Hay cambios sin guardar en el editor. ¿Descartarlos?');

  const go = (path: string) => {
    if (busy) return;
    if (path === current) return;
    setHistory(h => [...h, current]);
    setCurrent(path);
    setSelected(null);
  };
  const back = () => {
    if (busy) return;
    const prev = history[history.length - 1];
    if (prev === undefined) return;
    setHistory(h => h.slice(0, -1));
    setCurrent(prev);
    setSelected(null);
  };
  const atRoot = trimSep(current) === trimSep(rootPath);

  const crumbs = useMemo(() => {
    const list = [{ name: root.name || rootPath, path: rootPath }];
    const rel = trimSep(current).slice(trimSep(rootPath).length).split(/[\\/]/).filter(Boolean);
    let acc = rootPath;
    for (const seg of rel) {
      acc = joinPath(acc, seg);
      list.push({ name: seg, path: acc });
    }
    return list;
  }, [current, root.name, rootPath]);
  const up = () => { if (!atRoot) go(crumbs[crumbs.length - 2].path); };

  const sorted = useMemo(() => {
    const arr = [...entries];
    arr.sort((a, b) => {
      if (a.kind !== b.kind) return a.kind === 'directory' ? -1 : 1;
      if (sort === 'size') return b.size - a.size || a.name.localeCompare(b.name);
      if (sort === 'type') return extOf(a.name).localeCompare(extOf(b.name)) || a.name.localeCompare(b.name);
      return a.name.localeCompare(b.name, undefined, { numeric: true, sensitivity: 'base' });
    });
    return arr;
  }, [entries, sort]);

  const refreshAll = async () => {
    await load(current);
    try {
      await onRefreshAnalysis();
    } catch (e) {
      setNotice('No se pudo actualizar el análisis: ' + cleanErr(e));
    }
  };

  const openFile = async (entry: ExplorerEntry) => {
    if (!api || busy) return;
    if (doc?.path === entry.path) return;
    if (entry.size > MAX_TEXT_BYTES) {
      setEditorErr(`"${entry.name}" supera el límite de 2 MiB para el editor.`);
      return;
    }
    if (!confirmDiscard()) return;
    setBusy(true);
    setEditorErr(null);
    try {
      const d = await api.readText(entry.path);
      setDoc({ path: d.path, name: entry.name, revision: d.revision, original: d.text });
      setDraft(d.text);
    } catch (e) {
      setEditorErr(`No se pudo abrir "${entry.name}": ${cleanErr(e)}`);
    } finally {
      setBusy(false);
    }
  };

  const save = async () => {
    if (!api || !doc || busy) return;
    if (new TextEncoder().encode(draft).length > MAX_TEXT_BYTES) {
      setEditorErr('El texto supera el límite de 2 MiB. No se ha guardado.');
      return;
    }
    setBusy(true);
    setEditorErr(null);
    const text = draft;
    try {
      const d = await api.saveText(doc.path, text, doc.revision);
      setDoc(prev => (prev ? { ...prev, revision: d.revision, original: text } : prev));
      setNotice('Guardado.');
      await refreshAll();
    } catch (e) {
      setEditorErr('No se pudo guardar (tu texto se conserva): ' + cleanErr(e));
    } finally {
      setBusy(false);
    }
  };

  const closeDoc = () => {
    if (busy || !confirmDiscard()) return;
    setDoc(null);
    setDraft('');
    setEditorErr(null);
  };

  const submitDialog = async (name: string) => {
    if (!api || !dialog || busy) return;
    setBusy(true);
    setDialogErr(null);
    try {
      if (dialog.mode === 'create') {
        const p = await api.createEntry(current, name, dialog.kind);
        setSelected(p);
      } else {
        const oldPath = dialog.entry.path;
        const p = await api.renameEntry(oldPath, name);
        setSelected(p);
        if (doc && doc.path === oldPath) {
          setDoc(prev => (prev ? { ...prev, path: p, name } : prev));
        } else if (doc && doc.path.startsWith(oldPath + sepOf(oldPath))) {
          setDoc(prev => prev ? { ...prev, path: p + prev.path.slice(oldPath.length) } : prev);
        }
        setHistory(h => h.map(item => item === oldPath || item.startsWith(oldPath + sepOf(oldPath))
          ? p + item.slice(oldPath.length) : item));
      }
      setDialog(null);
      await refreshAll();
    } catch (e) {
      setDialogErr(cleanErr(e));
    } finally {
      setBusy(false);
    }
  };

  const selectedEntry = entries.find(e => e.path === selected) ?? null;
  const btn = 'text-xs px-2.5 py-1 rounded border border-border text-muted-foreground hover:text-foreground hover:border-white/30 transition-colors disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:text-muted-foreground disabled:hover:border-border';

  useEffect(() => {
    if (!notice) return;
    const t = setTimeout(() => setNotice(null), 3000);
    return () => clearTimeout(t);
  }, [notice]);

  return (
    <div data-testid="explorer" className="space-y-3">
      {!editable && (
        <div className="px-4 py-2 rounded-md bg-primary/10 border border-primary/30 text-xs text-foreground/80">
          Navegación de solo lectura basada en el análisis. Crear, renombrar y editar archivos solo está disponible en la app de escritorio con una carpeta real.
        </div>
      )}

      <div className="rounded-lg bg-card border border-border p-2">
        {/* Toolbar */}
        <div className="flex flex-wrap items-center gap-2 px-1 pb-2 border-b border-white/8">
          <button className={btn} onClick={back} disabled={history.length === 0} data-testid="button-explorer-back" aria-label="Atrás">‹ Atrás</button>
          <button className={btn} onClick={up} disabled={atRoot} data-testid="button-explorer-up" aria-label="Subir un nivel">↑ Subir</button>
          <button className={btn} onClick={() => load(current)} disabled={loading || busy} data-testid="button-explorer-refresh">Recargar</button>
          <div className="flex-1" />
          <label className="text-xs text-muted-foreground/60 flex items-center gap-1.5">
            Ordenar
            <select
              value={sort}
              onChange={e => setSort(e.target.value as SortKey)}
              data-testid="select-explorer-sort"
              className="text-xs px-1.5 py-1 rounded border border-border bg-background text-foreground"
            >
              <option value="name">Nombre</option>
              <option value="size">Tamaño</option>
              <option value="type">Tipo</option>
            </select>
          </label>
          <button className={btn} disabled={!editable || busy} onClick={() => { setDialogErr(null); setDialog({ mode: 'create', kind: 'file' }); }} data-testid="button-explorer-new-file">+ Archivo</button>
          <button className={btn} disabled={!editable || busy} onClick={() => { setDialogErr(null); setDialog({ mode: 'create', kind: 'directory' }); }} data-testid="button-explorer-new-folder">+ Carpeta</button>
          <button className={btn} disabled={!editable || busy || !selectedEntry} onClick={() => { if (selectedEntry) { setDialogErr(null); setDialog({ mode: 'rename', entry: selectedEntry }); } }} data-testid="button-explorer-rename">Renombrar</button>
        </div>

        {/* Breadcrumbs */}
        <nav aria-label="Ruta" className="flex flex-wrap items-center gap-1 px-2 py-2 text-xs font-mono">
          {crumbs.map((c, i) => (
            <span key={c.path} className="flex items-center gap-1 min-w-0">
              {i > 0 && <span className="text-white/25">/</span>}
              {i === crumbs.length - 1 ? (
                <span className="text-foreground truncate" aria-current="page">{c.name}</span>
              ) : (
                <button onClick={() => go(c.path)} className="text-primary hover:underline truncate">{c.name}</button>
              )}
            </span>
          ))}
        </nav>

        {listError && (
          <div className="mx-2 mb-2 px-3 py-2 rounded-md bg-destructive/15 border border-destructive/30 text-xs text-destructive-foreground flex items-center gap-2">
            <span className="flex-1">{listError}</span>
            <button onClick={() => load(current)} className="underline">Reintentar</button>
          </div>
        )}

        <div role="listbox" aria-label="Contenido de la carpeta" className="max-h-96 overflow-auto">
          {loading && entries.length === 0 ? (
            <div className="space-y-1 p-1">
              {[0, 1, 2, 3].map(i => <div key={i} className="h-7 rounded-md bg-white/5 animate-pulse" />)}
            </div>
          ) : sorted.length === 0 && !listError ? (
            <p className="text-xs text-muted-foreground/50 px-2 py-6 text-center">Esta carpeta está vacía.</p>
          ) : (
            sorted.map(entry => {
              const isSel = entry.path === selected;
              const isOpen = doc?.path === entry.path;
              return (
                <div
                  key={entry.path}
                  role="option"
                  aria-selected={isSel}
                  tabIndex={0}
                  data-testid={`row-explorer-${entry.name}`}
                  onClick={() => setSelected(entry.path)}
                  onDoubleClick={() => (entry.kind === 'directory' ? go(entry.path) : openFile(entry))}
                  onKeyDown={e => {
                    if (e.key === 'Enter') entry.kind === 'directory' ? go(entry.path) : openFile(entry);
                    if (e.key === 'F2' && editable && !busy) { setDialogErr(null); setDialog({ mode: 'rename', entry }); }
                  }}
                  className={`flex items-center gap-2 py-1.5 px-2 rounded-md cursor-pointer transition-colors outline-none focus-visible:ring-1 focus-visible:ring-primary ${isSel ? 'bg-primary/15' : 'hover:bg-white/5'}`}
                >
                  <span className="w-4 shrink-0 text-white/30 text-xs">{entry.kind === 'directory' ? '▸' : ''}</span>
                  <span className={`text-sm truncate flex-1 min-w-0 ${entry.kind === 'directory' ? 'font-medium text-white/90' : 'text-foreground/80'}`} title={entry.path}>
                    {entry.name}{entry.kind === 'directory' ? '/' : ''}
                  </span>
                  {isOpen && <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-primary/20 text-primary shrink-0">ABIERTO</span>}
                  <span className="text-xs font-mono text-muted-foreground/50 w-14 text-right shrink-0">{entry.kind === 'file' ? extOf(entry.name) : ''}</span>
                  <span className="text-sm font-mono text-white/70 w-20 text-right shrink-0">{formatSize(entry.size)}</span>
                  {entry.kind === 'file' && editable && (
                    <button
                      onClick={e => { e.stopPropagation(); openFile(entry); }}
                      disabled={busy}
                      className="text-xs px-1.5 py-0.5 rounded border border-white/15 text-white/40 hover:text-white/70 hover:border-white/30 transition-colors shrink-0 disabled:opacity-40"
                    >
                      editar
                    </button>
                  )}
                </div>
              );
            })
          )}
        </div>
      </div>

      {notice && <p role="status" className="text-xs text-muted-foreground px-1">{notice}</p>}
      {editorErr && !doc && (
        <div role="alert" className="px-4 py-2 rounded-md bg-destructive/15 border border-destructive/30 text-xs text-destructive-foreground">{editorErr}</div>
      )}

      {doc && (
        <div className="rounded-lg bg-card border border-border p-3" data-testid="explorer-editor">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-medium text-foreground truncate flex-1 min-w-0" title={doc.path}>
              {doc.name}
              {dirty && <span className="ml-2 text-xs text-amber-300/90" data-testid="status-editor-dirty">sin guardar</span>}
            </span>
            <span className="text-xs text-muted-foreground/50">UTF-8</span>
            <button onClick={save} disabled={busy || !dirty} data-testid="button-editor-save" className="text-xs px-3 py-1 rounded bg-primary text-primary-foreground font-medium hover:opacity-90 transition-opacity disabled:opacity-50">
              {busy ? 'Guardando…' : 'Guardar'}
            </button>
            <button onClick={closeDoc} disabled={busy} className={btn} data-testid="button-editor-close">Cerrar</button>
          </div>
          {editorErr && (
            <div role="alert" className="mb-2 px-3 py-2 rounded-md bg-destructive/15 border border-destructive/30 text-xs text-destructive-foreground">{editorErr}</div>
          )}
          <textarea
            value={draft}
            onChange={e => setDraft(doc.original.includes('\r\n')
              ? e.target.value.replace(/\r?\n/g, '\r\n') : e.target.value)}
            onKeyDown={e => { if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); save(); } }}
            readOnly={busy}
            spellCheck={false}
            aria-label={`Contenido de ${doc.name}`}
            data-testid="input-editor-text"
            className="w-full h-96 resize-y rounded-md bg-background border border-border p-3 text-xs font-mono text-foreground focus:outline-none focus:border-primary"
          />
        </div>
      )}

      {dialog && (
        <NameDialog
          title={dialog.mode === 'rename' ? 'Renombrar' : dialog.kind === 'file' ? 'Nuevo archivo vacío' : 'Nueva carpeta'}
          label="Nombre"
          initial={dialog.mode === 'rename' ? dialog.entry.name : ''}
          busy={busy}
          error={dialogErr}
          onCancel={() => setDialog(null)}
          onSubmit={submitDialog}
        />
      )}
    </div>
  );
}
