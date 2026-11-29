import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Code, Sparkles, Loader2, CheckCircle, XCircle, FileCode, Terminal, Copy, Download, Wand2 } from 'lucide-react';

interface GeneratedCode {
  id: number;
  intent: string;
  code?: string;
  skillName?: string;
  status: 'pending' | 'generating' | 'success' | 'error';
  error?: string;
  reply?: string;
  isConversation?: boolean;
  timestamp: number;
}

interface GenesisAutoProgrammingProps {
  onClose?: () => void;
}

const EXAMPLE_PROMPTS = [
  'Crea un comando PING que devuelva PONG',
  'Genera una función que calcule la entropía del sistema',
  'Haz un skill que liste todos los procesos activos',
  '¿Qué eres?',
  '¿Cómo funciona el sistema?'
];

export function GenesisAutoProgramming({ onClose }: GenesisAutoProgrammingProps) {
  const [input, setInput] = useState('');
  const [history, setHistory] = useState<GeneratedCode[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [history, scrollToBottom]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleGenerate = async () => {
    if (!input.trim() || isGenerating) return;

    const intent = input.trim();
    const entryId = Date.now();
    
    setHistory(prev => [...prev, {
      id: entryId,
      intent,
      status: 'generating',
      timestamp: Date.now()
    }]);
    setInput('');
    setIsGenerating(true);

    try {
      const res = await fetch('/api/genesis/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ intent })
      });

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }

      const data = await res.json();

      setHistory(prev => prev.map(item => 
        item.id === entryId 
          ? {
              ...item,
              status: data.success ? 'success' : 'error',
              code: data.code,
              skillName: data.skill_name,
              reply: data.reply,
              error: data.error,
              isConversation: data.is_conversation || data.oracle_response
            }
          : item
      ));
    } catch (error) {
      setHistory(prev => prev.map(item =>
        item.id === entryId
          ? {
              ...item,
              status: 'error',
              error: 'Error de conexión con GENESIS'
            }
          : item
      ));
    } finally {
      setIsGenerating(false);
    }
  };

  const copyToClipboard = (code: string, id: number) => {
    navigator.clipboard.writeText(code);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const downloadCode = (code: string, skillName: string) => {
    const blob = new Blob([code], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${skillName || 'genesis_skill'}.py`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExampleClick = (example: string) => {
    setInput(example);
    inputRef.current?.focus();
  };

  return (
    <div className="h-full flex flex-col bg-gradient-to-br from-gray-900 via-black to-gray-900 text-white font-mono" data-testid="genesis-auto-programming">
      <header className="p-3 border-b border-purple-500/30 bg-black/50 backdrop-blur-sm">
        <div className="flex items-center gap-2">
          <motion.div
            animate={{ rotate: isGenerating ? 360 : 0 }}
            transition={{ duration: 2, repeat: isGenerating ? Infinity : 0, ease: "linear" }}
          >
            <Wand2 className="w-5 h-5 text-purple-400" />
          </motion.div>
          <h2 className="text-lg font-bold bg-gradient-to-r from-purple-400 to-cyan-400 bg-clip-text text-transparent">
            GENESIS Auto-Programming
          </h2>
          <span className="text-xs text-gray-500 ml-auto">AI-Driven Code Generation</span>
        </div>
      </header>

      <div className="flex-1 overflow-auto p-3 space-y-4">
        {history.length === 0 && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-8"
          >
            <Sparkles className="w-12 h-12 text-purple-400/50 mx-auto mb-4" />
            <p className="text-gray-400 mb-2">Describe lo que quieres crear</p>
            <p className="text-gray-500 text-sm mb-6">
              GENESIS convertirá tu lenguaje natural en código funcional
            </p>
            
            <div className="grid grid-cols-1 gap-2 max-w-md mx-auto">
              {EXAMPLE_PROMPTS.map((example, i) => (
                <button
                  key={i}
                  onClick={() => handleExampleClick(example)}
                  className="text-left px-3 py-2 rounded-lg bg-purple-500/10 border border-purple-500/20 hover:border-purple-500/40 hover:bg-purple-500/20 transition-all text-sm text-gray-300"
                  data-testid={`genesis-example-${i}`}
                >
                  <span className="text-purple-400 mr-2">→</span>
                  {example}
                </button>
              ))}
            </div>
          </motion.div>
        )}

        <AnimatePresence>
          {history.map((item) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-2"
            >
              <div className="flex items-start gap-2">
                <Terminal className="w-4 h-4 text-cyan-400 mt-1 shrink-0" />
                <div className="flex-1">
                  <p className="text-cyan-400 text-sm">{item.intent}</p>
                </div>
              </div>

              {item.status === 'generating' && (
                <div className="flex items-center gap-2 text-purple-400 text-sm pl-6">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="animate-pulse">Generando con IA...</span>
                </div>
              )}

              {item.status === 'success' && item.isConversation && item.reply && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="pl-6 p-3 rounded-lg bg-purple-500/10 border border-purple-500/30"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <Sparkles className="w-4 h-4 text-purple-400" />
                    <span className="text-purple-400 text-xs font-bold">ORÁCULO</span>
                  </div>
                  <p className="text-gray-300 text-sm leading-relaxed">{item.reply}</p>
                </motion.div>
              )}

              {item.status === 'success' && item.code && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="pl-6"
                >
                  <div className="rounded-lg border border-green-500/30 bg-black/50 overflow-hidden">
                    <div className="flex items-center justify-between px-3 py-2 bg-green-500/10 border-b border-green-500/30">
                      <div className="flex items-center gap-2">
                        <CheckCircle className="w-4 h-4 text-green-400" />
                        <span className="text-green-400 text-xs font-bold">
                          {item.skillName || 'skill'}.py
                        </span>
                      </div>
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => copyToClipboard(item.code!, item.id)}
                          className="p-1.5 rounded hover:bg-white/10 transition-colors"
                          title="Copiar código"
                          data-testid={`genesis-copy-${item.id}`}
                        >
                          {copiedId === item.id ? (
                            <CheckCircle className="w-4 h-4 text-green-400" />
                          ) : (
                            <Copy className="w-4 h-4 text-gray-400" />
                          )}
                        </button>
                        <button
                          onClick={() => downloadCode(item.code!, item.skillName || 'skill')}
                          className="p-1.5 rounded hover:bg-white/10 transition-colors"
                          title="Descargar archivo"
                          data-testid={`genesis-download-${item.id}`}
                        >
                          <Download className="w-4 h-4 text-gray-400" />
                        </button>
                      </div>
                    </div>
                    <pre className="p-3 text-xs text-gray-300 overflow-auto max-h-64">
                      <code>{item.code}</code>
                    </pre>
                  </div>
                  {item.reply && (
                    <p className="text-gray-400 text-xs mt-2 pl-2">{item.reply}</p>
                  )}
                </motion.div>
              )}

              {item.status === 'error' && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="pl-6 flex items-center gap-2 text-red-400 text-sm"
                >
                  <XCircle className="w-4 h-4" />
                  <span>{item.error || item.reply || 'Error desconocido'}</span>
                </motion.div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={messagesEndRef} />
      </div>

      <div className="p-3 border-t border-purple-500/30 bg-black/50">
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleGenerate()}
            placeholder="Describe qué quieres crear..."
            className="flex-1 bg-black/50 border border-purple-500/30 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:border-purple-500/60 transition-colors placeholder-gray-500"
            disabled={isGenerating}
            data-testid="genesis-input"
          />
          <button
            onClick={handleGenerate}
            disabled={!input.trim() || isGenerating}
            className="px-4 py-2.5 bg-purple-500/20 border border-purple-500/40 rounded-lg hover:bg-purple-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center gap-2"
            data-testid="genesis-generate-btn"
          >
            {isGenerating ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Code className="w-4 h-4" />
            )}
            <span className="text-sm">Generar</span>
          </button>
        </div>
        <p className="text-[10px] text-gray-600 mt-2 text-center">
          Poder Probabilístico → Código Determinista | LEY: Sin improvisación en ejecución
        </p>
      </div>
    </div>
  );
}

export default GenesisAutoProgramming;
