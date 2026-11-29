import { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Music, Play, Square, Volume2, Activity } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  initAudioContext,
  setMasterVolume,
  quantumStateToNote,
  playNote,
  startQuantumSequence,
  stopQuantumSequence,
  generateSequence,
  QuantumNote
} from '@/lib/audio/quantumAudio';

interface QuantumMusicComposerProps {
  bus: number[];
  entropy: number;
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number };
  isActive?: boolean;
}

export function QuantumMusicComposer({ 
  bus, 
  entropy, 
  resonance,
  isActive = true 
}: QuantumMusicComposerProps) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [volume, setVolume] = useState(30);
  const [bpm, setBpm] = useState(120);
  const [currentNote, setCurrentNote] = useState<QuantumNote | null>(null);
  const [sequence, setSequence] = useState<QuantumNote[]>([]);
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const newSequence = generateSequence(bus, entropy, resonance, 8);
    setSequence(newSequence);
  }, [bus, entropy, resonance]);

  useEffect(() => {
    setMasterVolume(volume / 100);
  }, [volume]);

  const handlePlayPause = useCallback(() => {
    initAudioContext();
    
    if (isPlaying) {
      stopQuantumSequence();
      setIsPlaying(false);
    } else {
      startQuantumSequence(bus, entropy, resonance, bpm);
      setIsPlaying(true);
    }
  }, [isPlaying, bus, entropy, resonance, bpm]);

  const handlePlayOnce = useCallback(() => {
    initAudioContext();
    const note = quantumStateToNote(bus, entropy, resonance);
    setCurrentNote(note);
    playNote(note);
  }, [bus, entropy, resonance]);

  useEffect(() => {
    if (!isPlaying || sequence.length === 0) return;
    
    const interval = (60 / bpm) * 1000;
    const timer = setInterval(() => {
      setActiveIndex(prev => (prev + 1) % Math.max(1, sequence.length));
    }, interval);
    
    return () => clearInterval(timer);
  }, [isPlaying, bpm, sequence.length]);

  useEffect(() => {
    return () => {
      stopQuantumSequence();
    };
  }, []);

  const getSpinColor = (spin: number) => {
    if (spin < 0) return 'bg-purple-500';
    if (spin > 0) return 'bg-cyan-500';
    return 'bg-yellow-500';
  };

  const getWaveformIcon = (waveform: string) => {
    switch (waveform) {
      case 'sine': return '∿';
      case 'triangle': return '△';
      case 'square': return '□';
      case 'sawtooth': return '⊿';
      default: return '~';
    }
  };

  if (!isActive) return null;

  return (
    <Card className="bg-card/50 border-border backdrop-blur-sm" data-testid="quantum-music-composer">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-mono flex items-center gap-2">
          <Music className="w-4 h-4 text-primary" />
          QUANTUM COMPOSER
          {isPlaying && (
            <motion.span
              animate={{ opacity: [1, 0.5, 1] }}
              transition={{ repeat: Infinity, duration: 0.5 }}
              className="text-green-500 text-xs"
            >
              ● PLAYING
            </motion.span>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="flex gap-2">
          <Button
            size="sm"
            variant={isPlaying ? "destructive" : "default"}
            onClick={handlePlayPause}
            className="flex-1 gap-1"
            data-testid="music-play-pause"
          >
            {isPlaying ? <Square className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            {isPlaying ? 'STOP' : 'LOOP'}
          </Button>
          <Button
            size="sm"
            variant="outline"
            onClick={handlePlayOnce}
            className="gap-1"
            data-testid="music-play-once"
          >
            <Activity className="w-3 h-3" />
            PULSE
          </Button>
        </div>

        <div className="flex flex-wrap gap-1 p-2 bg-background/50 rounded-lg min-h-[40px]" data-testid="music-sequence">
          <AnimatePresence>
            {sequence.map((note, i) => (
              <motion.div
                key={i}
                initial={{ scale: 0 }}
                animate={{ 
                  scale: activeIndex === i && isPlaying ? 1.3 : 1,
                  opacity: activeIndex === i && isPlaying ? 1 : 0.6
                }}
                className={`w-6 h-6 rounded flex items-center justify-center text-[10px] font-mono ${getSpinColor(note.spin)} ${activeIndex === i && isPlaying ? 'ring-2 ring-white' : ''}`}
                title={`${Math.round(note.frequency)}Hz`}
              >
                {getWaveformIcon(note.waveform)}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>

        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <Volume2 className="w-3 h-3 text-muted-foreground" />
            <Slider
              value={[volume]}
              onValueChange={([v]) => setVolume(v)}
              max={100}
              step={1}
              className="flex-1"
              data-testid="music-volume"
            />
            <span className="text-[10px] font-mono text-muted-foreground w-8">{volume}%</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-mono text-muted-foreground">BPM</span>
            <Slider
              value={[bpm]}
              onValueChange={([v]) => setBpm(v)}
              min={60}
              max={200}
              step={10}
              className="flex-1"
              data-testid="music-bpm"
            />
            <span className="text-[10px] font-mono text-muted-foreground w-8">{bpm}</span>
          </div>
        </div>

        {currentNote && (
          <div className="text-[10px] font-mono text-muted-foreground space-y-1 p-2 bg-background/30 rounded">
            <div className="flex justify-between">
              <span>Freq:</span>
              <span className="text-primary">{Math.round(currentNote.frequency)}Hz</span>
            </div>
            <div className="flex justify-between">
              <span>Wave:</span>
              <span className="text-primary">{currentNote.waveform}</span>
            </div>
            <div className="flex justify-between">
              <span>Spin:</span>
              <span className={currentNote.spin < 0 ? 'text-purple-400' : currentNote.spin > 0 ? 'text-cyan-400' : 'text-yellow-400'}>
                {currentNote.spin < 0 ? 'Shadow' : currentNote.spin > 0 ? 'Order' : 'Kha0z'}
              </span>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
