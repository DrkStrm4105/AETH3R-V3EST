import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Mutation {
  id: string;
  patch_id: string;
  intent: string;
  type: string;
  filename: string;
  status: string;
  created_at: string;
  code: string;
  code_lines: number;
  target_path: string;
  directory: string;
}

interface GenesisMergerProps {
  onMutationCountChange?: (count: number) => void;
}

export function GenesisMerger({ onMutationCountChange }: GenesisMergerProps) {
  const [mutations, setMutations] = useState<Mutation[]>([]);
  const [selectedMutation, setSelectedMutation] = useState<Mutation | null>(null);
  const [isAssimilating, setIsAssimilating] = useState(false);
  const [assimilateStatus, setAssimilateStatus] = useState<'idle' | 'progress' | 'success' | 'error'>('idle');
  const [statusMessage, setStatusMessage] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchMutations = useCallback(async () => {
    try {
      const res = await fetch('/api/mutations');
      const data = await res.json();
      if (data.success) {
        setMutations(data.mutations);
        onMutationCountChange?.(data.count);
      }
    } catch (error) {
      console.error('Error fetching mutations:', error);
    } finally {
      setLoading(false);
    }
  }, [onMutationCountChange]);

  useEffect(() => {
    fetchMutations();
    const interval = setInterval(fetchMutations, 5000);
    return () => clearInterval(interval);
  }, [fetchMutations]);

  const handleAssimilate = async (mutation: Mutation) => {
    setIsAssimilating(true);
    setAssimilateStatus('progress');
    setStatusMessage('Reescribiendo Realidad...');

    try {
      const res = await fetch(`/api/mutations/${mutation.patch_id}/assimilate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await res.json();

      if (data.success) {
        setAssimilateStatus('success');
        setStatusMessage('ADN Actualizado. Sistema Evolucionado.');
        setTimeout(() => {
          setSelectedMutation(null);
          setAssimilateStatus('idle');
          fetchMutations();
        }, 2500);
      } else {
        setAssimilateStatus('error');
        setStatusMessage(`Error: ${data.error || 'Fallo en asimilación'}`);
        setTimeout(() => setAssimilateStatus('idle'), 3000);
      }
    } catch (error) {
      setAssimilateStatus('error');
      setStatusMessage('Error de conexión');
      setTimeout(() => setAssimilateStatus('idle'), 3000);
    } finally {
      setIsAssimilating(false);
    }
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'component': return 'text-cyan-400';
      case 'api_endpoint': return 'text-green-400';
      case 'style_patch': return 'text-pink-400';
      case 'python_function': return 'text-yellow-400';
      default: return 'text-purple-400';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'component': return '⚛';
      case 'api_endpoint': return '⚡';
      case 'style_patch': return '🎨';
      case 'python_function': return '🐍';
      default: return '📦';
    }
  };

  if (loading) {
    return (
      <div className="h-full flex items-center justify-center bg-black">
        <motion.div
          className="text-purple-400 font-mono"
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        >
          Escaneando STAGING_AREA...
        </motion.div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-gradient-to-br from-gray-950 via-purple-950/20 to-black overflow-hidden font-mono">
      <div className="flex items-center justify-between px-3 py-2 border-b border-purple-500/30 bg-black/50">
        <div className="flex items-center gap-2">
          <motion.span
            className="text-2xl"
            animate={{ rotate: [0, 360] }}
            transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
          >
            🧬
          </motion.span>
          <span className="text-purple-300 text-sm font-bold">GENESIS MERGER</span>
        </div>
        <div className="flex items-center gap-2">
          <span className={`text-xs ${mutations.length > 0 ? 'text-amber-400' : 'text-zinc-500'}`}>
            {mutations.length} parche{mutations.length !== 1 ? 's' : ''} pendiente{mutations.length !== 1 ? 's' : ''}
          </span>
          <button
            onClick={fetchMutations}
            className="p-1 text-zinc-500 hover:text-purple-400 transition-colors"
            data-testid="refresh-mutations"
          >
            ↻
          </button>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-1/3 border-r border-purple-500/20 overflow-y-auto">
          {mutations.length === 0 ? (
            <div className="p-4 text-center text-zinc-500 text-xs">
              <div className="text-3xl mb-2 opacity-50">🌑</div>
              <div>No hay mutaciones pendientes</div>
              <div className="mt-2 text-[10px] text-zinc-600">
                Usa "genesis craft" para generar código
              </div>
            </div>
          ) : (
            <div className="divide-y divide-purple-500/10">
              {mutations.map((mutation) => (
                <motion.button
                  key={mutation.id}
                  onClick={() => setSelectedMutation(mutation)}
                  className={`w-full p-3 text-left transition-all hover:bg-purple-500/10 ${
                    selectedMutation?.id === mutation.id ? 'bg-purple-500/20 border-l-2 border-purple-400' : ''
                  }`}
                  whileHover={{ x: 2 }}
                  data-testid={`mutation-${mutation.id}`}
                >
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-lg">{getTypeIcon(mutation.type)}</span>
                    <span className={`text-xs ${getTypeColor(mutation.type)}`}>
                      {mutation.type.toUpperCase()}
                    </span>
                  </div>
                  <div className="text-xs text-zinc-300 truncate">
                    {mutation.filename}
                  </div>
                  <div className="text-[10px] text-zinc-500 mt-1 truncate">
                    {mutation.intent}
                  </div>
                  <div className="flex justify-between mt-2 text-[9px] text-zinc-600">
                    <span>{mutation.code_lines} líneas</span>
                    <span>{mutation.created_at}</span>
                  </div>
                </motion.button>
              ))}
            </div>
          )}
        </div>

        <div className="flex-1 flex flex-col overflow-hidden">
          {selectedMutation ? (
            <>
              <div className="p-3 border-b border-purple-500/20 bg-black/30">
                <div className="flex items-center justify-between mb-2">
                  <span className={`text-sm ${getTypeColor(selectedMutation.type)}`}>
                    {getTypeIcon(selectedMutation.type)} {selectedMutation.filename}
                  </span>
                  <span className="text-[10px] text-zinc-500">
                    → {selectedMutation.target_path}
                  </span>
                </div>
                <div className="text-xs text-zinc-400">
                  {selectedMutation.intent}
                </div>
              </div>

              <div className="flex-1 overflow-auto p-3 bg-black/80">
                <pre className="text-xs leading-relaxed font-mono">
                  <code>
                    {selectedMutation.code.split('\n').map((line, i) => {
                      const getLineClass = (text: string) => {
                        if (/^\s*(import|from)\s/.test(text)) return 'text-purple-400';
                        if (/^\s*(export|function|def|class|async)\s/.test(text)) return 'text-cyan-400';
                        if (/^\s*(return|yield)\s/.test(text)) return 'text-pink-400';
                        if (/^\s*(const|let|var|self)\s/.test(text)) return 'text-amber-400';
                        if (/^\s*(if|else|elif|for|while|try|except|catch|switch)\s/.test(text)) return 'text-orange-400';
                        if (/^\s*[#\/]{1,2}/.test(text)) return 'text-zinc-500 italic';
                        if (/".*"|'.*'|`.*`/.test(text)) return 'text-green-400';
                        if (/^\s*@/.test(text)) return 'text-yellow-400';
                        return 'text-zinc-300';
                      };
                      
                      return (
                        <div key={i} className="flex hover:bg-purple-500/10 group">
                          <span className="w-10 text-right pr-3 text-zinc-700 select-none group-hover:text-zinc-500 border-r border-zinc-800 mr-3">
                            {i + 1}
                          </span>
                          <span className={`flex-1 whitespace-pre ${getLineClass(line)}`}>
                            {line || ' '}
                          </span>
                        </div>
                      );
                    })}
                  </code>
                </pre>
              </div>

              <div className="p-3 border-t border-purple-500/20 bg-gradient-to-r from-black to-purple-950/30">
                <AnimatePresence mode="wait">
                  {assimilateStatus === 'idle' && (
                    <motion.button
                      key="assimilate"
                      onClick={() => handleAssimilate(selectedMutation)}
                      disabled={isAssimilating}
                      className="w-full py-3 px-4 bg-gradient-to-r from-red-600 via-amber-600 to-red-600 
                                 text-black font-bold rounded-lg shadow-lg shadow-red-500/30
                                 hover:from-red-500 hover:via-amber-500 hover:to-red-500
                                 disabled:opacity-50 transition-all"
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      data-testid="assimilate-button"
                    >
                      ⚡ ASSIMILAR CÓDIGO
                    </motion.button>
                  )}

                  {assimilateStatus === 'progress' && (
                    <motion.div
                      key="progress"
                      className="w-full py-3 text-center"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                    >
                      <motion.div
                        className="text-purple-400 text-sm font-bold"
                        animate={{ opacity: [0.5, 1, 0.5] }}
                        transition={{ duration: 0.8, repeat: Infinity }}
                      >
                        ⟐ {statusMessage}
                      </motion.div>
                      <motion.div
                        className="h-1 bg-purple-500/30 mt-2 rounded overflow-hidden"
                      >
                        <motion.div
                          className="h-full bg-gradient-to-r from-purple-500 via-pink-500 to-purple-500"
                          animate={{ x: ['-100%', '100%'] }}
                          transition={{ duration: 1.5, repeat: Infinity }}
                        />
                      </motion.div>
                    </motion.div>
                  )}

                  {assimilateStatus === 'success' && (
                    <motion.div
                      key="success"
                      className="w-full py-3 text-center"
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.8 }}
                    >
                      <motion.div
                        className="text-green-400 text-sm font-bold"
                        initial={{ y: 10 }}
                        animate={{ y: 0 }}
                      >
                        ✓ {statusMessage}
                      </motion.div>
                      <motion.div
                        className="text-[10px] text-zinc-500 mt-1"
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1, transition: { delay: 0.3 } }}
                      >
                        El sistema ha evolucionado
                      </motion.div>
                    </motion.div>
                  )}

                  {assimilateStatus === 'error' && (
                    <motion.div
                      key="error"
                      className="w-full py-3 text-center text-red-400 text-sm"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                    >
                      ✕ {statusMessage}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-zinc-500 p-8">
              <motion.div
                className="text-6xl mb-4 opacity-30"
                animate={{ 
                  scale: [1, 1.05, 1],
                  rotate: [0, 5, -5, 0]
                }}
                transition={{ duration: 4, repeat: Infinity }}
              >
                🧬
              </motion.div>
              <div className="text-sm">Selecciona un parche para revisar</div>
              <div className="text-[10px] mt-2 text-zinc-600 text-center max-w-xs">
                Los parches son código generado por Genesis-LM esperando 
                ser asimilado en el sistema
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="border-t border-purple-500/20 px-3 py-1 bg-black/50 flex justify-between text-[9px] text-zinc-600">
        <span>STAGING_AREA → Sistema</span>
        <span>Backup automático activado</span>
      </div>
    </div>
  );
}
