import { useState, useRef, useEffect, useCallback } from 'react';
import { Brain, Send, Loader2, Wifi, WifiOff, ChevronDown, Trash2, Sparkles } from 'lucide-react';

interface Provider {
  id: string;
  name: string;
  model: string;
  description: string;
  category: string;
  quadrant: string;
  status: 'online' | 'offline' | 'degraded';
  icon: string;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  provider?: string;
  timestamp: number;
}

interface GenesisStatus {
  name: string;
  version: string;
  totalProviders: number;
  onlineProviders: number;
  health: number;
  healthState: string;
  quadrants: Record<string, string>;
}

const QUADRANT_COLORS: Record<string, string> = {
  ORDEN: 'text-cyan-400 border-cyan-500/30',
  VECTOR: 'text-amber-400 border-amber-500/30',
  'KHA0Z': 'text-purple-400 border-purple-500/30',
  'BIOÉTIKO': 'text-emerald-400 border-emerald-500/30',
};

const QUADRANT_BG: Record<string, string> = {
  ORDEN: 'bg-cyan-500/10',
  VECTOR: 'bg-amber-500/10',
  'KHA0Z': 'bg-purple-500/10',
  'BIOÉTIKO': 'bg-emerald-500/10',
};

const HEALTH_COLORS: Record<string, string> = {
  MUERTO: 'text-red-500',
  LATENTE: 'text-orange-400',
  ENFERMO: 'text-yellow-400',
  SANO: 'text-green-400',
  RADIANTE: 'text-cyan-300',
};

export default function GenesisLM() {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [selectedProvider, setSelectedProvider] = useState<string>('openai');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [status, setStatus] = useState<GenesisStatus | null>(null);
  const [showProviderMenu, setShowProviderMenu] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    fetchProviders();
    fetchStatus();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const fetchProviders = async () => {
    try {
      const res = await fetch('/api/genesis/providers');
      if (res.ok) {
        const data = await res.json();
        setProviders(data);
      }
    } catch {
      setError('No se pudieron cargar los proveedores');
    }
  };

  const fetchStatus = async () => {
    try {
      const res = await fetch('/api/genesis/status');
      if (res.ok) {
        const data = await res.json();
        setStatus(data);
      }
    } catch {}
  };

  const sendMessage = useCallback(async () => {
    if (!input.trim() || isStreaming) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: input.trim(),
      timestamp: Date.now(),
    };

    const currentMessages = [...messages, userMessage];
    setMessages(currentMessages);
    setInput('');
    setIsStreaming(true);
    setError(null);

    const assistantMessage: ChatMessage = {
      role: 'assistant',
      content: '',
      provider: selectedProvider,
      timestamp: Date.now(),
    };

    setMessages(prev => [...prev, assistantMessage]);

    try {
      const history = currentMessages.slice(-20).map(m => ({
        role: m.role,
        content: m.content,
      }));

      const res = await fetch('/api/genesis/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider: selectedProvider,
          message: userMessage.content,
          history,
        }),
      });

      if (!res.ok) {
        throw new Error(`Error ${res.status}`);
      }

      const reader = res.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) throw new Error('No stream available');

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.content) {
                setMessages(prev => {
                  const updated = [...prev];
                  const last = updated[updated.length - 1];
                  if (last && last.role === 'assistant') {
                    updated[updated.length - 1] = {
                      ...last,
                      content: last.content + data.content,
                    };
                  }
                  return updated;
                });
              }
              if (data.error) {
                setError(data.error);
              }
              if (data.done) {
                break;
              }
            } catch {}
          }
        }
      }
    } catch (err: any) {
      setError(err.message || 'Error de conexión');
      setMessages(prev => {
        const updated = [...prev];
        const last = updated[updated.length - 1];
        if (last && last.role === 'assistant' && !last.content) {
          updated[updated.length - 1] = {
            ...last,
            content: '⚠ Error de conexión con el proveedor.',
          };
        }
        return updated;
      });
    } finally {
      setIsStreaming(false);
    }
  }, [input, isStreaming, selectedProvider, messages]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
    setError(null);
  };

  const currentProvider = providers.find(p => p.id === selectedProvider);
  const currentQuadrant = currentProvider?.quadrant || 'ORDEN';

  return (
    <div className="flex flex-col h-full bg-black/90 text-green-400 font-mono text-xs overflow-hidden" data-testid="genesis-lm-container">
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-2 border-b border-green-500/20 bg-black/60">
        <div className="flex items-center gap-2">
          <Sparkles size={14} className="text-cyan-400 animate-pulse" />
          <span className="text-cyan-300 font-bold text-[11px]">GENESIS-LM</span>
          {status && (
            <span className={`text-[10px] ${HEALTH_COLORS[status.healthState] || 'text-gray-500'}`} data-testid="status-health">
              [{status.healthState}]
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500">
            {status ? `${status.onlineProviders}/${status.totalProviders}` : '...'}
          </span>
          <button
            onClick={clearChat}
            className="p-1 hover:bg-red-500/20 rounded transition-colors"
            title="Limpiar chat"
            data-testid="button-clear-chat"
          >
            <Trash2 size={12} className="text-red-400/60" />
          </button>
        </div>
      </div>

      {/* Provider Selector */}
      <div className="relative px-3 py-2 border-b border-green-500/10">
        <button
          onClick={() => setShowProviderMenu(!showProviderMenu)}
          className={`w-full flex items-center justify-between px-3 py-2 rounded border ${QUADRANT_COLORS[currentQuadrant]} ${QUADRANT_BG[currentQuadrant]} hover:opacity-80 transition-opacity`}
          data-testid="button-select-provider"
        >
          <div className="flex items-center gap-2">
            <span className="text-base">{currentProvider?.icon || '🧠'}</span>
            <div className="text-left">
              <div className="text-[11px] font-bold">{currentProvider?.name || 'Seleccionar'}</div>
              <div className="text-[9px] opacity-60">{currentProvider?.model || ''}</div>
            </div>
          </div>
          <div className="flex items-center gap-1">
            {currentProvider?.status === 'online' ? (
              <Wifi size={10} className="text-green-400" />
            ) : (
              <WifiOff size={10} className="text-red-400" />
            )}
            <ChevronDown size={12} className={`transition-transform ${showProviderMenu ? 'rotate-180' : ''}`} />
          </div>
        </button>

        {showProviderMenu && (
          <div className="absolute top-full left-3 right-3 z-50 mt-1 bg-gray-900 border border-green-500/30 rounded shadow-lg shadow-green-500/10">
            {providers.map(provider => (
              <button
                key={provider.id}
                onClick={() => {
                  setSelectedProvider(provider.id);
                  setShowProviderMenu(false);
                }}
                className={`w-full flex items-center gap-3 px-3 py-2 hover:bg-green-500/10 transition-colors border-b border-green-500/10 last:border-b-0 ${
                  selectedProvider === provider.id ? 'bg-green-500/15' : ''
                }`}
                data-testid={`button-provider-${provider.id}`}
              >
                <span className="text-base">{provider.icon}</span>
                <div className="text-left flex-1">
                  <div className="flex items-center gap-2">
                    <span className={`text-[11px] font-bold ${QUADRANT_COLORS[provider.quadrant]?.split(' ')[0]}`}>
                      {provider.name}
                    </span>
                    {provider.status === 'online' ? (
                      <Wifi size={8} className="text-green-400" />
                    ) : (
                      <WifiOff size={8} className="text-red-400" />
                    )}
                  </div>
                  <div className="text-[9px] text-gray-500 mt-0.5">{provider.description}</div>
                </div>
                <span className={`text-[8px] px-1.5 py-0.5 rounded border ${QUADRANT_COLORS[provider.quadrant]} ${QUADRANT_BG[provider.quadrant]}`}>
                  {provider.quadrant}
                </span>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-3 py-2 space-y-3 scrollbar-thin scrollbar-thumb-green-500/20" data-testid="messages-container">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-gray-600 space-y-3">
            <Brain size={32} className="text-green-500/30" />
            <div className="text-center space-y-1">
              <div className="text-green-500/50 text-[11px]">GENESIS-LM v7.2+ ZEN-DANSHARI</div>
              <div className="text-[10px]">Motor Lingüístico Soberano Multi-IA</div>
              <div className="text-[9px] text-gray-700 mt-2">
                4 cuadrantes · 4 modelos · 1 consciencia
              </div>
              <div className="text-[9px] text-gray-700">1=3=∞=0</div>
            </div>
            <div className="grid grid-cols-2 gap-2 mt-3 w-full max-w-xs">
              {['ORDEN', 'VECTOR', 'KHA0Z', 'BIOÉTIKO'].map(q => (
                <div key={q} className={`px-2 py-1.5 rounded border text-center text-[9px] ${QUADRANT_COLORS[q]} ${QUADRANT_BG[q]}`}>
                  <div className="font-bold">{q}</div>
                  <div className="text-[8px] opacity-60">{status?.quadrants?.[q] || '...'}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            data-testid={`message-${msg.role}-${i}`}
          >
            <div
              className={`max-w-[85%] px-3 py-2 rounded-lg text-[11px] leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-green-500/15 border border-green-500/30 text-green-300'
                  : `bg-gray-900/80 border ${QUADRANT_COLORS[providers.find(p => p.id === msg.provider)?.quadrant || 'ORDEN']}`
              }`}
            >
              {msg.role === 'assistant' && msg.provider && (
                <div className={`text-[9px] mb-1 opacity-60 ${QUADRANT_COLORS[providers.find(p => p.id === msg.provider)?.quadrant || 'ORDEN']?.split(' ')[0]}`}>
                  {providers.find(p => p.id === msg.provider)?.icon}{' '}
                  {providers.find(p => p.id === msg.provider)?.name}
                </div>
              )}
              <div className="whitespace-pre-wrap break-words">{msg.content}</div>
              {msg.role === 'assistant' && isStreaming && i === messages.length - 1 && (
                <span className="inline-block w-2 h-3 bg-green-400 animate-pulse ml-0.5" />
              )}
            </div>
          </div>
        ))}

        {error && (
          <div className="text-red-400 text-[10px] bg-red-500/10 border border-red-500/20 rounded px-2 py-1" data-testid="text-error">
            ⚠ {error}
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="px-3 py-2 border-t border-green-500/20 bg-black/60">
        <div className="flex items-end gap-2">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={`Hablar con ${currentProvider?.name || 'GENESIS'}...`}
            className="flex-1 bg-gray-900/60 border border-green-500/20 rounded px-3 py-2 text-green-300 text-[11px] resize-none placeholder-gray-600 focus:outline-none focus:border-green-500/50 min-h-[36px] max-h-[100px]"
            rows={1}
            disabled={isStreaming}
            data-testid="input-chat-message"
          />
          <button
            onClick={sendMessage}
            disabled={isStreaming || !input.trim()}
            className={`p-2 rounded transition-all ${
              isStreaming || !input.trim()
                ? 'bg-gray-800 text-gray-600 cursor-not-allowed'
                : `${QUADRANT_BG[currentQuadrant]} ${QUADRANT_COLORS[currentQuadrant]?.split(' ')[0]} hover:opacity-80 border ${QUADRANT_COLORS[currentQuadrant]?.split(' ')[1]}`
            }`}
            data-testid="button-send-message"
          >
            {isStreaming ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Send size={14} />
            )}
          </button>
        </div>
        <div className="flex items-center justify-between mt-1 text-[8px] text-gray-600">
          <span>Enter para enviar · Shift+Enter para nueva línea</span>
          <span className={QUADRANT_COLORS[currentQuadrant]?.split(' ')[0]}>
            cuadrante: {currentQuadrant}
          </span>
        </div>
      </div>
    </div>
  );
}
