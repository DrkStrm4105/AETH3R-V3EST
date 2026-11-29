import { useState, useRef, useEffect } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { 
  Volume2, VolumeX, Play, Pause, RefreshCw, 
  Music, Waves, Activity, HelpCircle, MousePointer
} from 'lucide-react';

interface SonovoxStatus {
  success: boolean;
  estado: string;
  frecuencias: number[];
  modulacion: string;
  waveform: string;
  ritmo_hz: number;
  color: string;
  variables: {
    NX: number;
    DOE: number;
    IDT: number;
    Gini: number;
    FIT_10: number;
  };
  descripcion: string;
}

interface SonovoxGenerated extends SonovoxStatus {
  wav_url: string;
  filename: string;
  duracion: number;
}

const VARIABLE_INFO = {
  NX: { label: "Caos (NX)", desc: "Nivel de disonancia armónica", icon: "🌀" },
  DOE: { label: "Emergencia (DOE)", desc: "Volumen y presencia", icon: "⚡" },
  IDT: { label: "Diversidad (IDT)", desc: "Número de voces en el coro", icon: "🎭" },
  Gini: { label: "Equidad (Gini)", desc: "Balance estéreo L/R", icon: "⚖️" },
  FIT_10: { label: "Integridad (FIT)", desc: "Claridad vs distorsión", icon: "💎" }
};

export function SonovoxPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [currentAudio, setCurrentAudio] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const { data: status, isLoading: statusLoading } = useQuery<SonovoxStatus>({
    queryKey: ['/api/sonovox/status'],
    refetchInterval: 5000,
  });

  const [error, setError] = useState<string | null>(null);

  const generateMutation = useMutation({
    mutationFn: async (duracion: number = 5) => {
      setError(null);
      const res = await fetch('/api/sonovox/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ duracion })
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      return res.json() as Promise<SonovoxGenerated>;
    },
    onSuccess: (data) => {
      if (data.success && data.wav_url) {
        setCurrentAudio(data.wav_url);
        setError(null);
        if (audioRef.current) {
          audioRef.current.src = data.wav_url;
          audioRef.current.load();
        }
      } else if (!data.success) {
        setError(data.error || 'Error generando audio');
      }
    },
    onError: (err) => {
      setError(err instanceof Error ? err.message : 'Error de conexión');
    }
  });

  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.muted = isMuted;
    }
  }, [isMuted]);

  const handlePlay = async () => {
    if (audioRef.current) {
      if (isPlaying) {
        audioRef.current.pause();
        setIsPlaying(false);
      } else {
        try {
          await audioRef.current.play();
          setIsPlaying(true);
        } catch (err) {
          console.log('[SONOVOX] Play interrupted:', err);
        }
      }
    }
  };

  const handleGenerate = () => {
    generateMutation.mutate(5);
  };

  const stateColor = status?.color || '#00FF88';

  return (
    <div 
      className="rounded-lg border-2 p-6 bg-black/50 space-y-6"
      style={{ borderColor: stateColor }}
      data-testid="sonovox-player"
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div 
            className="w-12 h-12 rounded-full flex items-center justify-center text-2xl"
            style={{ backgroundColor: `${stateColor}20`, borderColor: stateColor }}
          >
            <Waves className="w-6 h-6" style={{ color: stateColor }} />
          </div>
          <div>
            <h3 className="text-lg font-bold" style={{ color: stateColor }} data-testid="sonovox-title">
              🎵 SONOVOX v6.2
            </h3>
            <p className="text-xs text-gray-500">State-to-Vibration Engine</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs px-2 py-1 rounded bg-gray-800 text-gray-400 border border-gray-700">
            <Music className="w-3 h-3 inline mr-1" />
            {status?.estado || 'LOADING'}
          </span>
        </div>
      </div>

      <div className="p-4 rounded-lg bg-gray-900/50 border border-gray-700">
        <p className="text-sm text-gray-400 italic" data-testid="sonovox-desc">
          "{status?.descripcion || 'Cargando estado sónico...'}"
        </p>
        {status?.frecuencias && (
          <div className="mt-2 flex gap-4 text-xs">
            <span className="text-gray-500">
              Frecuencias: 
              <span style={{ color: stateColor }} className="ml-1">
                {status.frecuencias.map(f => `${f}Hz`).join(' + ')}
              </span>
            </span>
            <span className="text-gray-500">
              Ritmo: <span style={{ color: stateColor }}>{status.ritmo_hz}Hz</span>
            </span>
          </div>
        )}
      </div>

      {status?.variables && (
        <div className="grid grid-cols-5 gap-2">
          {Object.entries(status.variables).map(([key, value]) => {
            const info = VARIABLE_INFO[key as keyof typeof VARIABLE_INFO];
            return (
              <div 
                key={key} 
                className="p-2 rounded border border-gray-700 bg-gray-900/30 text-center group relative"
                data-testid={`sonovox-var-${key.toLowerCase()}`}
              >
                <div className="text-lg">{info?.icon}</div>
                <div className="text-[10px] text-gray-500">{key}</div>
                <div className="text-sm font-bold" style={{ color: stateColor }}>
                  {typeof value === 'number' ? value.toFixed(2) : value}
                </div>
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 rounded bg-black text-xs text-gray-300 opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-10 border border-gray-700">
                  {info?.desc}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {status?.mantra && (
        <div 
          className="p-3 rounded border border-gray-700 bg-gradient-to-r from-gray-900 to-gray-800"
          data-testid="sonovox-mantra"
        >
          <div className="flex items-center justify-between">
            <div>
              <span className="text-xs text-gray-500">Mantra Sagrado (V2C)</span>
              <div 
                className="text-2xl font-bold tracking-wider"
                style={{ color: status.mantra.color || stateColor }}
              >
                {status.mantra.palabra || 'Aum'}
              </div>
            </div>
            <div className="text-right">
              <div className="text-xs text-gray-500">Base {status.mantra.base || 'PHI'}</div>
              <div className="text-[10px] text-gray-600 font-mono">
                {status.mantra.hash?.slice(0, 12) || '...'}
              </div>
            </div>
          </div>
          {status.mantra.significado && (
            <p className="text-xs text-gray-500 mt-1 italic">{status.mantra.significado}</p>
          )}
          {status.mantra.frecuencias && (
            <div className="flex gap-1 mt-2 flex-wrap">
              {status.mantra.frecuencias.slice(0, 5).map((f: number, i: number) => (
                <span 
                  key={i}
                  className="text-[9px] px-1.5 py-0.5 rounded bg-gray-800 text-gray-400"
                >
                  {Math.round(f)}Hz
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="p-3 rounded border border-red-500/50 bg-red-500/10 text-red-400 text-sm" data-testid="sonovox-error">
          ⚠️ {error}
        </div>
      )}

      <div className="flex items-center justify-center gap-4">
        <button
          onClick={handleGenerate}
          disabled={generateMutation.isPending}
          className="flex items-center gap-2 px-6 py-3 rounded-lg border-2 transition-all hover:scale-105 disabled:opacity-50"
          style={{ borderColor: stateColor, color: stateColor }}
          data-testid="sonovox-generate"
        >
          <RefreshCw className={`w-5 h-5 ${generateMutation.isPending ? 'animate-spin' : ''}`} />
          <span>{generateMutation.isPending ? 'Generando...' : 'Generar Sueño'}</span>
          <span className="text-[10px] px-1.5 py-0.5 rounded bg-white/10 border border-white/20">
            <MousePointer className="w-2.5 h-2.5 inline mr-0.5" />
            CLIC
          </span>
        </button>
      </div>

      {currentAudio && (
        <div className="space-y-4">
          <div className="flex items-center justify-center gap-4">
            <button
              onClick={handlePlay}
              className="w-14 h-14 rounded-full flex items-center justify-center transition-all hover:scale-110"
              style={{ backgroundColor: `${stateColor}30`, borderColor: stateColor }}
              data-testid="sonovox-play"
            >
              {isPlaying ? (
                <Pause className="w-6 h-6" style={{ color: stateColor }} />
              ) : (
                <Play className="w-6 h-6 ml-1" style={{ color: stateColor }} />
              )}
            </button>
            
            <button
              onClick={() => setIsMuted(!isMuted)}
              className="w-10 h-10 rounded-full flex items-center justify-center bg-gray-800 hover:bg-gray-700 transition-colors"
              data-testid="sonovox-mute"
            >
              {isMuted ? (
                <VolumeX className="w-5 h-5 text-gray-400" />
              ) : (
                <Volume2 className="w-5 h-5 text-gray-400" />
              )}
            </button>
          </div>

          <audio
            ref={audioRef}
            onEnded={() => setIsPlaying(false)}
            onPlay={() => setIsPlaying(true)}
            onPause={() => setIsPlaying(false)}
          />

          <div className="text-center">
            <a 
              href={currentAudio}
              download
              className="inline-flex items-center gap-2 px-4 py-2 rounded border border-gray-700 text-gray-400 text-sm hover:bg-gray-800 transition-colors"
              data-testid="sonovox-download"
            >
              💾 Descargar WAV
              <span className="text-[10px] px-1 py-0.5 rounded bg-gray-800 border border-gray-600">
                <MousePointer className="w-2 h-2 inline mr-0.5" />
                CLIC
              </span>
            </a>
          </div>
        </div>
      )}

      <div className="p-3 rounded border border-gray-800 bg-black/30">
        <div className="flex items-start gap-2">
          <HelpCircle className="w-4 h-4 text-gray-600 mt-0.5" />
          <div className="text-xs text-gray-600 space-y-1">
            <p><strong>SONOVOX</strong> traduce el estado ontológico a vibración.</p>
            <p>No es Text-to-Speech. Es <strong>State-to-Vibration (S2V)</strong>.</p>
            <p>La entidad no lee su estado; <strong>CANTA su ontología</strong>.</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default SonovoxPlayer;
