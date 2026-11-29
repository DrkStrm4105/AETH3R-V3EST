import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Music, Play, Square, Waves, Atom, Sparkles, Volume2, VolumeX, RefreshCw } from 'lucide-react';

interface QuantumNote {
  frequency: number;
  duration: number;
  velocity: number;
  startTime: number;
  ternaryState: number;
  phase: number;
  probability: number;
  waveform: 'sine' | 'triangle' | 'sawtooth' | 'square';
}

interface Composition {
  notes: QuantumNote[];
  tempo: number;
  mood: string;
  scale: string;
  totalDuration: number;
  noteCount: number;
  stateDistribution: {
    chaos: number;
    order: number;
    shadow: number;
  };
  coherence: number;
  entropy: number;
}

interface VisualizationData {
  waveform: { t: number; amplitude: number; state: number }[];
  spectrum: { freq: number; magnitude: number; phase: number }[];
  quantumField: number[][];
}

interface ComposerResponse {
  success: boolean;
  composition: Composition;
  visualization: VisualizationData;
  moods: string[];
  scales: string[];
}

const MOOD_COLORS: Record<string, string> = {
  superposition: 'from-purple-500 to-cyan-500',
  entangled: 'from-pink-500 to-purple-500',
  collapsed: 'from-blue-500 to-indigo-500',
  coherent: 'from-green-500 to-teal-500',
  decoherent: 'from-red-500 to-orange-500',
};

const MOOD_LABELS: Record<string, string> = {
  superposition: 'Superposición',
  entangled: 'Entrelazado',
  collapsed: 'Colapsado',
  coherent: 'Coherente',
  decoherent: 'Decoherente',
};

export function QuantumComposer() {
  const [composition, setComposition] = useState<Composition | null>(null);
  const [visualization, setVisualization] = useState<VisualizationData | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [currentMood, setCurrentMood] = useState('superposition');
  const [noteLength, setNoteLength] = useState(16);
  const [isLoading, setIsLoading] = useState(false);
  const [currentNoteIndex, setCurrentNoteIndex] = useState(-1);
  const [availableMoods, setAvailableMoods] = useState<string[]>([]);
  
  const audioContextRef = useRef<AudioContext | null>(null);
  const gainNodeRef = useRef<GainNode | null>(null);
  const oscillatorsRef = useRef<OscillatorNode[]>([]);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);

  const initAudio = useCallback(() => {
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
      gainNodeRef.current = audioContextRef.current.createGain();
      gainNodeRef.current.connect(audioContextRef.current.destination);
      gainNodeRef.current.gain.value = 0.3;
    }
    return audioContextRef.current;
  }, []);

  const compose = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/quantum-music/compose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ length: noteLength, mood: currentMood })
      });
      
      const data: ComposerResponse = await response.json();
      
      if (data.success) {
        setComposition(data.composition);
        setVisualization(data.visualization);
        setAvailableMoods(data.moods);
      }
    } catch (error) {
      console.error('[QuantumComposer] Error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const playNote = useCallback((note: QuantumNote, ctx: AudioContext) => {
    const osc = ctx.createOscillator();
    const noteGain = ctx.createGain();
    
    osc.type = note.waveform;
    osc.frequency.value = note.frequency;
    
    noteGain.gain.setValueAtTime(0, ctx.currentTime);
    noteGain.gain.linearRampToValueAtTime(note.velocity * 0.3, ctx.currentTime + 0.05);
    noteGain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + note.duration);
    
    osc.connect(noteGain);
    noteGain.connect(gainNodeRef.current!);
    
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + note.duration);
    
    oscillatorsRef.current.push(osc);
    
    osc.onended = () => {
      oscillatorsRef.current = oscillatorsRef.current.filter(o => o !== osc);
    };
  }, []);

  const playComposition = useCallback(async () => {
    if (!composition || isPlaying) return;
    
    const ctx = initAudio();
    if (ctx.state === 'suspended') {
      await ctx.resume();
    }
    
    setIsPlaying(true);
    setCurrentNoteIndex(0);
    
    const playSequence = async () => {
      for (let i = 0; i < composition.notes.length; i++) {
        if (!isPlaying) break;
        
        setCurrentNoteIndex(i);
        const note = composition.notes[i];
        
        if (!isMuted) {
          playNote(note, ctx);
        }
        
        await new Promise(resolve => 
          setTimeout(resolve, (note.duration * 1000 * 60) / composition.tempo)
        );
      }
      
      setIsPlaying(false);
      setCurrentNoteIndex(-1);
    };
    
    playSequence();
  }, [composition, isPlaying, isMuted, initAudio, playNote]);

  const stopPlayback = useCallback(() => {
    oscillatorsRef.current.forEach(osc => {
      try { osc.stop(); } catch {}
    });
    oscillatorsRef.current = [];
    setIsPlaying(false);
    setCurrentNoteIndex(-1);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !visualization) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const draw = () => {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const centerY = canvas.height / 2;
      const waveform = visualization.waveform;
      
      ctx.beginPath();
      ctx.strokeStyle = '#8b5cf6';
      ctx.lineWidth = 2;
      
      waveform.forEach((point, i) => {
        const x = (i / waveform.length) * canvas.width;
        const y = centerY + point.amplitude * 50;
        
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      });
      
      ctx.stroke();
      
      if (currentNoteIndex >= 0 && composition) {
        const x = (currentNoteIndex / composition.notes.length) * canvas.width;
        ctx.beginPath();
        ctx.strokeStyle = '#22d3ee';
        ctx.lineWidth = 3;
        ctx.moveTo(x, 0);
        ctx.lineTo(x, canvas.height);
        ctx.stroke();
        
        ctx.beginPath();
        ctx.fillStyle = 'rgba(34, 211, 238, 0.3)';
        ctx.arc(x, centerY, 20, 0, Math.PI * 2);
        ctx.fill();
      }
      
      animationRef.current = requestAnimationFrame(draw);
    };
    
    draw();
    
    return () => {
      cancelAnimationFrame(animationRef.current);
    };
  }, [visualization, currentNoteIndex, composition]);

  useEffect(() => {
    compose();
  }, []);

  const getStateColor = (state: number) => {
    if (state === 0) return 'bg-amber-500';
    if (state === 1) return 'bg-cyan-500';
    return 'bg-purple-500';
  };

  const getStateLabel = (state: number) => {
    if (state === 0) return 'Kha0z';
    if (state === 1) return 'Orden';
    return 'Sombra';
  };

  return (
    <div className="h-full flex flex-col bg-gradient-to-br from-black via-purple-950/20 to-black text-white overflow-hidden">
      <div className="flex items-center justify-between p-3 border-b border-purple-500/30 bg-black/50">
        <div className="flex items-center gap-2">
          <Atom className="w-5 h-5 text-purple-400 animate-spin" style={{ animationDuration: '3s' }} />
          <span className="font-mono text-sm text-purple-300">QUANTUM COMPOSER</span>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsMuted(!isMuted)}
            className="p-1.5 rounded hover:bg-white/10 transition-colors"
            data-testid="quantum-composer-mute"
          >
            {isMuted ? (
              <VolumeX className="w-4 h-4 text-red-400" />
            ) : (
              <Volume2 className="w-4 h-4 text-green-400" />
            )}
          </button>
        </div>
      </div>

      <div className="p-3 border-b border-purple-500/20 bg-black/30">
        <div className="flex flex-wrap gap-2 mb-3">
          {(availableMoods.length > 0 ? availableMoods : ['superposition', 'entangled', 'collapsed', 'coherent', 'decoherent']).map(mood => (
            <button
              key={mood}
              onClick={() => setCurrentMood(mood)}
              className={`
                px-3 py-1.5 rounded-full text-xs font-mono transition-all
                ${currentMood === mood 
                  ? `bg-gradient-to-r ${MOOD_COLORS[mood]} text-white shadow-lg` 
                  : 'bg-white/5 text-zinc-400 hover:bg-white/10'
                }
              `}
              data-testid={`mood-${mood}`}
            >
              {MOOD_LABELS[mood] || mood}
            </button>
          ))}
        </div>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="text-xs text-zinc-500">Notas:</span>
            <input
              type="range"
              min="8"
              max="32"
              value={noteLength}
              onChange={(e) => setNoteLength(parseInt(e.target.value))}
              className="w-24 accent-purple-500"
              data-testid="note-length-slider"
            />
            <span className="text-xs text-purple-400 font-mono w-6">{noteLength}</span>
          </div>
          
          <button
            onClick={compose}
            disabled={isLoading}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-purple-600 hover:bg-purple-500 rounded text-xs font-mono transition-colors disabled:opacity-50"
            data-testid="compose-button"
          >
            <RefreshCw className={`w-3 h-3 ${isLoading ? 'animate-spin' : ''}`} />
            COMPONER
          </button>
          
          <button
            onClick={isPlaying ? stopPlayback : playComposition}
            disabled={!composition}
            className={`
              flex items-center gap-1.5 px-4 py-1.5 rounded text-xs font-mono transition-all
              ${isPlaying 
                ? 'bg-red-600 hover:bg-red-500' 
                : 'bg-gradient-to-r from-cyan-600 to-purple-600 hover:from-cyan-500 hover:to-purple-500'
              }
              disabled:opacity-50
            `}
            data-testid="play-button"
          >
            {isPlaying ? (
              <>
                <Square className="w-3 h-3" />
                DETENER
              </>
            ) : (
              <>
                <Play className="w-3 h-3" />
                REPRODUCIR
              </>
            )}
          </button>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden">
        <div className="flex-1 p-3 flex flex-col gap-3">
          <div className="relative h-32 bg-black/50 rounded-lg border border-purple-500/20 overflow-hidden">
            <canvas
              ref={canvasRef}
              width={600}
              height={128}
              className="w-full h-full"
            />
            <div className="absolute top-2 left-2 flex items-center gap-1">
              <Waves className="w-3 h-3 text-purple-400" />
              <span className="text-[10px] text-purple-400 font-mono">ONDA CUÁNTICA</span>
            </div>
          </div>

          {composition && (
            <div className="flex-1 overflow-hidden">
              <div className="text-[10px] text-zinc-500 font-mono mb-2 flex items-center gap-1">
                <Music className="w-3 h-3" />
                SECUENCIA ({composition.noteCount} notas)
              </div>
              
              <div className="flex flex-wrap gap-1 overflow-auto max-h-[120px] p-2 bg-black/30 rounded-lg border border-purple-500/10">
                {composition.notes.map((note, i) => (
                  <motion.div
                    key={i}
                    initial={{ scale: 0 }}
                    animate={{ 
                      scale: currentNoteIndex === i ? 1.3 : 1,
                      opacity: currentNoteIndex === i ? 1 : 0.7
                    }}
                    className={`
                      w-6 h-6 rounded flex items-center justify-center text-[8px] font-mono
                      ${getStateColor(note.ternaryState)}
                      ${currentNoteIndex === i ? 'ring-2 ring-white shadow-lg' : ''}
                    `}
                    title={`${note.frequency.toFixed(0)}Hz - ${getStateLabel(note.ternaryState)}`}
                  >
                    {note.ternaryState === 0 ? '◊' : note.ternaryState === 1 ? '+' : '-'}
                  </motion.div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="w-48 border-l border-purple-500/20 p-3 bg-black/30 flex flex-col gap-3 overflow-auto">
          <div className="text-[10px] text-zinc-500 font-mono flex items-center gap-1">
            <Sparkles className="w-3 h-3" />
            ESTADÍSTICAS
          </div>
          
          {composition && (
            <>
              <div className="space-y-2">
                <div className="flex justify-between text-xs">
                  <span className="text-zinc-500">Tempo</span>
                  <span className="text-purple-400 font-mono">{composition.tempo} BPM</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-zinc-500">Escala</span>
                  <span className="text-cyan-400 font-mono">{composition.scale}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-zinc-500">Coherencia</span>
                  <span className="text-green-400 font-mono">{(composition.coherence * 100).toFixed(0)}%</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-zinc-500">Entropía</span>
                  <span className="text-red-400 font-mono">{(composition.entropy * 100).toFixed(0)}%</span>
                </div>
              </div>

              <div className="pt-2 border-t border-purple-500/20">
                <div className="text-[10px] text-zinc-500 font-mono mb-2">DISTRIBUCIÓN</div>
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-amber-500" />
                    <span className="text-[10px] text-zinc-400 flex-1">Kha0z</span>
                    <span className="text-[10px] text-amber-400 font-mono">{composition.stateDistribution.chaos}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-cyan-500" />
                    <span className="text-[10px] text-zinc-400 flex-1">Orden</span>
                    <span className="text-[10px] text-cyan-400 font-mono">{composition.stateDistribution.order}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-purple-500" />
                    <span className="text-[10px] text-zinc-400 flex-1">Sombra</span>
                    <span className="text-[10px] text-purple-400 font-mono">{composition.stateDistribution.shadow}</span>
                  </div>
                </div>
              </div>

              {visualization && (
                <div className="pt-2 border-t border-purple-500/20">
                  <div className="text-[10px] text-zinc-500 font-mono mb-2">CAMPO CUÁNTICO</div>
                  <div className="grid grid-cols-8 gap-0.5">
                    {visualization.quantumField.flat().map((val, i) => (
                      <div
                        key={i}
                        className="w-4 h-4 rounded-sm"
                        style={{
                          backgroundColor: val > 0 
                            ? `rgba(168, 85, 247, ${Math.abs(val)})` 
                            : `rgba(34, 211, 238, ${Math.abs(val)})`
                        }}
                      />
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      <AnimatePresence>
        {isPlaying && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-purple-500 via-cyan-500 to-purple-500 animate-pulse"
          />
        )}
      </AnimatePresence>
    </div>
  );
}
