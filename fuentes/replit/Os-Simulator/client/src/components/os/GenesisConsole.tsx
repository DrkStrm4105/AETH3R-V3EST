import { useState, useRef, useEffect } from 'react';
import { Terminal, FolderTree, FileCode, Play, Trash2, Download, History, AlertTriangle, Sparkles, Cpu } from 'lucide-react';

type Mode = 'CMD' | 'WRITE' | 'INSPECT' | 'DELETE' | 'TREE' | 'GENESIS';

interface HistoryEntry {
  action: string;
  path: string;
  success: boolean;
  details: string;
}

interface GenesisConsoleProps {
  onClose?: () => void;
}

export default function GenesisConsole({ onClose }: GenesisConsoleProps) {
  const [initialized, setInitialized] = useState(false);
  const [mode, setMode] = useState<Mode>('CMD');
  const [input, setInput] = useState('');
  const [output, setOutput] = useState<string[]>([
    '╔══════════════════════════════════════════════════════════╗',
    '║  GENESIS ARCHITECT v1.0 - Auto-DevOps Console           ║',
    '║  Sistema Autopoyético de Auto-Modificación              ║',
    '╚══════════════════════════════════════════════════════════╝',
    '',
    '> Awaiting initialization protocol...'
  ]);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [pendingAction, setPendingAction] = useState<{mode: Mode; input: string} | null>(null);
  const outputRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (outputRef.current) {
      outputRef.current.scrollTop = outputRef.current.scrollHeight;
    }
  }, [output]);

  const addOutput = (lines: string | string[]) => {
    const newLines = Array.isArray(lines) ? lines : [lines];
    setOutput(prev => [...prev, ...newLines]);
  };

  const fetchHistory = async () => {
    try {
      const res = await fetch('/api/architect/history');
      if (res.ok) {
        const data = await res.json();
        if (data.history) {
          setHistory(data.history);
        }
      }
    } catch (e) {
      console.error('Failed to fetch history:', e);
    }
  };

  const handleInitialize = () => {
    setInitialized(true);
    addOutput([
      '',
      '╔═══════════════════════════════════════════════════════════╗',
      '║  🔓 GOD MODE ACTIVATED                                    ║',
      '║  Full system access granted. No restrictions.            ║',
      '║                                                           ║',
      '║  MODES:                                                   ║',
      '║  [CMD]     Execute ANY shell command                     ║',
      '║  [WRITE]   Create/overwrite ANY file                     ║',
      '║  [INSPECT] Read file contents                            ║',
      '║  [TREE]    List directory structure                      ║',
      '║  [DELETE]  Remove files                                  ║',
      '╚═══════════════════════════════════════════════════════════╝',
      '',
      '> System ready. Type command and press Execute.',
      ''
    ]);
  };

  const requiresConfirmation = (m: Mode) => m === 'DELETE' || m === 'WRITE';

  const handleExecute = () => {
    if (!input.trim() || loading) return;
    
    if (requiresConfirmation(mode) && !pendingAction) {
      setPendingAction({ mode, input });
      addOutput([
        '',
        `⚠️  CONFIRMATION REQUIRED`,
        `Mode: ${mode}`,
        `Target: ${input.split('\n')[0]}`,
        `Click CONFIRM to proceed or CANCEL to abort.`,
        ''
      ]);
      return;
    }
    
    executeCommand();
  };

  const confirmAction = () => {
    if (pendingAction) {
      executeCommand();
      setPendingAction(null);
    }
  };

  const cancelAction = () => {
    if (pendingAction) {
      addOutput(['❌ Action cancelled by user.']);
      setPendingAction(null);
    }
  };

  const executeCommand = async () => {
    const currentInput = pendingAction?.input || input;
    const currentMode = pendingAction?.mode || mode;
    
    if (!currentInput.trim() || loading) return;

    setLoading(true);
    const timestamp = new Date().toLocaleTimeString();
    addOutput([`[${timestamp}] MODE:${currentMode} > ${currentInput.substring(0, 50)}${currentInput.length > 50 ? '...' : ''}`]);

    try {
      let endpoint = '';
      let body: Record<string, unknown> = {};

      switch (currentMode) {
        case 'CMD':
          endpoint = '/api/architect/shell';
          body = { command: currentInput, timeout: 30 };
          break;
        
        case 'WRITE': {
          const lines = currentInput.split('\n');
          const path = lines[0].trim();
          const content = lines.slice(1).join('\n');
          endpoint = '/api/architect/write';
          body = { path, content };
          break;
        }
        
        case 'INSPECT':
          endpoint = '/api/architect/read';
          body = { path: currentInput.trim() };
          break;
        
        case 'TREE':
          endpoint = '/api/architect/list';
          body = { path: currentInput.trim() || '.', max_depth: 3 };
          break;
        
        case 'DELETE':
          endpoint = '/api/architect/delete';
          body = { path: currentInput.trim() };
          break;
        
        case 'GENESIS': {
          endpoint = '/api/genesis/generate';
          body = { intent: currentInput.trim(), auto_save: true };
          break;
        }
      }

      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });

      if (!res.ok) {
        addOutput([`❌ HTTP ERROR: ${res.status} ${res.statusText}`]);
        setLoading(false);
        return;
      }

      const data = await res.json();

      if (data.error) {
        addOutput([`❌ ERROR: ${data.error}`]);
      } else {
        switch (currentMode) {
          case 'CMD':
            if (data.stdout) {
              addOutput(data.stdout.split('\n').map((l: string) => `  ${l}`));
            }
            if (data.stderr) {
              addOutput(['[STDERR]:', ...data.stderr.split('\n').map((l: string) => `  ${l}`)]);
            }
            addOutput([`✓ Exit code: ${data.return_code}`]);
            break;
          
          case 'WRITE':
            addOutput([
              `✓ File ${data.action}: ${data.path}`,
              `  Lines: ${data.lines} | Size: ${data.size} bytes`
            ]);
            break;
          
          case 'INSPECT':
            addOutput([
              `━━━ ${data.path} ━━━`,
              `Lines: ${data.lines} | Size: ${data.size} bytes`,
              '────────────────────────────────────────',
              ...data.content.split('\n').slice(0, 100).map((l: string) => `  ${l}`),
              data.lines > 100 ? `  ... (${data.lines - 100} more lines)` : '',
              '────────────────────────────────────────'
            ]);
            break;
          
          case 'TREE':
            addOutput([`📂 ${data.path}`, JSON.stringify(data.tree, null, 2)]);
            break;
          
          case 'DELETE':
            addOutput([`✓ Deleted: ${data.deleted}`]);
            break;
          
          case 'GENESIS':
            if (data.success) {
              addOutput([
                '╔══════════════════════════════════════════════════════════╗',
                '║  🧬 GENESIS AUTO-PROGRAMMING - CODE GENERATED            ║',
                '╚══════════════════════════════════════════════════════════╝',
                '',
                `✓ Skill Name: ${data.skill_name || 'generated_code'}`,
                `✓ Filepath: ${data.filepath || 'N/A'}`,
                '',
                '━━━ Generated Code ━━━',
                ...(data.code || '').split('\n').slice(0, 30).map((l: string) => `  ${l}`),
                (data.code || '').split('\n').length > 30 ? '  ... (truncated)' : '',
                '━━━━━━━━━━━━━━━━━━━━━━━',
                '',
                data.reply || 'Code generated successfully!'
              ]);
            } else {
              addOutput([
                '❌ GENESIS Error:',
                data.error || data.reply || 'Unknown error'
              ]);
            }
            break;
        }
      }

      fetchHistory();
    } catch (e) {
      addOutput([`❌ Network error: ${e}`]);
    }

    setLoading(false);
    setInput('');
  };

  const modeButtons: { mode: Mode; icon: React.ReactNode; label: string; color: string }[] = [
    { mode: 'GENESIS', icon: <Sparkles className="w-3 h-3" />, label: 'AI CODE', color: 'text-pink-400 border-pink-500/50' },
    { mode: 'CMD', icon: <Terminal className="w-3 h-3" />, label: 'CMD', color: 'text-green-400 border-green-500/50' },
    { mode: 'WRITE', icon: <FileCode className="w-3 h-3" />, label: 'WRITE', color: 'text-purple-400 border-purple-500/50' },
    { mode: 'INSPECT', icon: <FolderTree className="w-3 h-3" />, label: 'INSPECT', color: 'text-cyan-400 border-cyan-500/50' },
    { mode: 'TREE', icon: <FolderTree className="w-3 h-3" />, label: 'TREE', color: 'text-amber-400 border-amber-500/50' },
    { mode: 'DELETE', icon: <Trash2 className="w-3 h-3" />, label: 'DELETE', color: 'text-red-400 border-red-500/50' },
  ];

  if (!initialized) {
    return (
      <div className="h-full bg-black flex flex-col items-center justify-center p-8">
        <div className="text-center space-y-6">
          <div className="text-purple-500 animate-pulse">
            <AlertTriangle className="w-16 h-16 mx-auto" />
          </div>
          <h2 className="text-2xl font-mono text-purple-400">GENESIS ARCHITECT</h2>
          <p className="text-muted-foreground font-mono text-sm max-w-md">
            This console grants full system modification access.
            <br />
            Proceed with caution.
          </p>
          <button
            onClick={handleInitialize}
            className="px-6 py-3 border font-mono rounded transition-all cursor-pointer
                       bg-purple-600/20 border-purple-500 text-purple-400 
                       hover:bg-purple-600/40 hover:shadow-[0_0_20px_rgba(168,85,247,0.4)]
                       active:scale-95"
            data-testid="button-initialize-architect"
          >
            [ INITIALIZE PROTOCOL ]
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full bg-black flex flex-col font-mono text-sm">
      {/* Mode Selector */}
      <div className="flex items-center gap-1 p-2 border-b border-purple-500/30 bg-purple-900/10">
        {modeButtons.map(({ mode: m, icon, label, color }) => (
          <button
            key={m}
            onClick={() => setMode(m)}
            className={`flex items-center gap-1 px-2 py-1 rounded border transition-all
                       ${mode === m 
                         ? `${color} bg-purple-500/20` 
                         : 'text-muted-foreground border-transparent hover:border-purple-500/30'}`}
            data-testid={`button-mode-${m.toLowerCase()}`}
          >
            {icon}
            <span className="text-xs">{label}</span>
          </button>
        ))}
        <div className="flex-1" />
        <button
          onClick={() => addOutput(['', '> Output cleared.', ''])}
          className="text-muted-foreground hover:text-purple-400 px-2"
          title="Clear output"
        >
          <Trash2 className="w-3 h-3" />
        </button>
        <button
          onClick={() => fetchHistory()}
          className="text-muted-foreground hover:text-purple-400 px-2"
          title="Refresh history"
        >
          <History className="w-3 h-3" />
        </button>
      </div>

      {/* Output Area */}
      <div 
        ref={outputRef}
        className="flex-1 overflow-auto p-3 bg-black/90 text-green-400"
        style={{ minHeight: '200px' }}
      >
        {output.map((line, i) => (
          <div key={i} className="whitespace-pre-wrap break-all leading-relaxed">
            {line.startsWith('❌') ? (
              <span className="text-red-400">{line}</span>
            ) : line.startsWith('✓') ? (
              <span className="text-green-400">{line}</span>
            ) : line.startsWith('[') && line.includes('MODE:') ? (
              <span className="text-purple-400">{line}</span>
            ) : (
              <span className="text-green-300">{line}</span>
            )}
          </div>
        ))}
        {loading && (
          <div className="text-purple-400 animate-pulse">⏳ Processing...</div>
        )}
      </div>

      {/* Input Area */}
      <div className="border-t border-purple-500/30 bg-purple-900/10 p-2">
        <div className="flex items-center gap-2 mb-2">
          <span className={`text-xs px-2 py-0.5 rounded ${
            mode === 'GENESIS' ? 'bg-pink-500/20 text-pink-400' :
            mode === 'CMD' ? 'bg-green-500/20 text-green-400' :
            mode === 'WRITE' ? 'bg-purple-500/20 text-purple-400' :
            mode === 'INSPECT' ? 'bg-cyan-500/20 text-cyan-400' :
            mode === 'TREE' ? 'bg-amber-500/20 text-amber-400' :
            'bg-red-500/20 text-red-400'
          }`}>
            {mode}
          </span>
          <span className="text-muted-foreground text-xs">
            {mode === 'GENESIS' && 'Describe what you want to create in natural language'}
            {mode === 'CMD' && 'Enter shell command (ls, pip install, etc.)'}
            {mode === 'WRITE' && 'Line 1: filepath | Lines 2+: content'}
            {mode === 'INSPECT' && 'Enter file path to read'}
            {mode === 'TREE' && 'Enter directory path (default: .)'}
            {mode === 'DELETE' && 'Enter file path to delete'}
          </span>
        </div>
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && e.ctrlKey) {
                e.preventDefault();
                handleExecute();
              }
            }}
            className="flex-1 bg-black/80 border border-purple-500/30 rounded px-3 py-2
                       text-green-400 placeholder:text-muted-foreground resize-none
                       focus:outline-none focus:border-purple-500"
            rows={mode === 'WRITE' ? 6 : 2}
            placeholder={
              mode === 'WRITE' 
                ? 'aeth3r_os/test.py\nprint("Hello from Genesis!")\n...' 
                : 'Enter command...'
            }
            data-testid="textarea-architect-input"
          />
          {pendingAction ? (
            <>
              <button
                onClick={confirmAction}
                className="px-4 py-2 bg-green-600/30 border border-green-500 text-green-400
                           rounded hover:bg-green-600/50 transition-all self-end"
                data-testid="button-confirm-architect"
              >
                CONFIRM
              </button>
              <button
                onClick={cancelAction}
                className="px-4 py-2 bg-red-600/30 border border-red-500 text-red-400
                           rounded hover:bg-red-600/50 transition-all self-end"
                data-testid="button-cancel-architect"
              >
                CANCEL
              </button>
            </>
          ) : (
            <button
              onClick={handleExecute}
              disabled={loading || !input.trim()}
              className="px-4 py-2 bg-purple-600/30 border border-purple-500 text-purple-400
                         rounded hover:bg-purple-600/50 disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all self-end"
              data-testid="button-execute-architect"
            >
              <Play className="w-4 h-4" />
            </button>
          )}
        </div>
        <div className="text-xs text-muted-foreground mt-1">
          {pendingAction ? '⚠️ Awaiting confirmation for destructive action' : 'Ctrl+Enter to execute'}
        </div>
      </div>

      {/* Recent History */}
      {history.length > 0 && (
        <div className="border-t border-purple-500/20 p-2 bg-black/50 max-h-24 overflow-auto">
          <div className="text-xs text-muted-foreground mb-1">Recent:</div>
          <div className="flex flex-wrap gap-1">
            {history.slice(-5).map((h, i) => (
              <span 
                key={i}
                className={`text-xs px-1.5 py-0.5 rounded ${
                  h.success ? 'bg-green-500/10 text-green-400' : 'bg-red-500/10 text-red-400'
                }`}
              >
                {h.action}: {h.path.substring(0, 20)}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
