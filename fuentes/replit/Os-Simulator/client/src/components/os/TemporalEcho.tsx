import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { Clock, Rewind, FastForward, Play, Pause } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";

interface TemporalState {
  timestamp: number;
  tick: number;
  phase: string;
  ontology: string;
  coherence: number;
  energy: number;
  chaos: number;
}

export function TemporalEcho() {
  const [history, setHistory] = useState<TemporalState[]>([]);
  const [replayIndex, setReplayIndex] = useState<number | null>(null);
  const [isReplaying, setIsReplaying] = useState(false);
  const maxHistory = 100;

  const { data: currentState } = useQuery({
    queryKey: ["temporal-state"],
    queryFn: async () => {
      const [kronos, kernel] = await Promise.all([
        fetch("/api/kronos/tick").then(r => r.json()).catch(() => ({})),
        fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
      ]);
      return {
        timestamp: Date.now(),
        tick: kronos.current_tick || 0,
        phase: kronos.phase_name || "UNKNOWN",
        ontology: kernel.ontology || "NOMINAL",
        coherence: kernel.coherence || 1,
        energy: kernel.energy || 0.5,
        chaos: kernel.chaos || 0.5,
      };
    },
    refetchInterval: 1000,
  });

  useEffect(() => {
    if (currentState && !isReplaying) {
      setHistory(prev => {
        const newHistory = [...prev, currentState];
        if (newHistory.length > maxHistory) {
          return newHistory.slice(-maxHistory);
        }
        return newHistory;
      });
    }
  }, [currentState, isReplaying]);

  const startReplay = () => {
    if (history.length === 0) return;
    setReplayIndex(0);
    setIsReplaying(true);
  };

  const stopReplay = () => {
    setIsReplaying(false);
    setReplayIndex(null);
  };

  useEffect(() => {
    if (isReplaying && replayIndex !== null && replayIndex < history.length - 1) {
      const timer = setTimeout(() => {
        setReplayIndex(prev => (prev !== null ? prev + 1 : null));
      }, 200);
      return () => clearTimeout(timer);
    } else if (isReplaying && replayIndex === history.length - 1) {
      stopReplay();
    }
  }, [isReplaying, replayIndex, history.length]);

  const displayState = replayIndex !== null ? history[replayIndex] : currentState;
  const phaseColors: Record<string, string> = {
    "INFRASONIDO": "text-red-500",
    "ESTABILIDAD": "text-green-500",
    "CLARIDAD": "text-cyan-500",
    "PORTAL": "text-purple-500",
  };

  return (
    <motion.div 
      className="bg-gray-900/80 rounded-lg border border-purple-800/50 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="temporal-echo"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Clock className="w-4 h-4 text-purple-400" />
          <span className="text-sm text-purple-400 font-mono">TEMPORAL ECHO</span>
        </div>
        <div className="flex gap-1">
          <Button
            size="sm"
            variant="outline"
            onClick={isReplaying ? stopReplay : startReplay}
            className="h-6 px-2 border-purple-700"
            disabled={history.length === 0}
            data-testid="btn-replay"
          >
            {isReplaying ? <Pause className="w-3 h-3" /> : <Rewind className="w-3 h-3" />}
          </Button>
        </div>
      </div>

      <AnimatePresence mode="wait">
        {displayState && (
          <motion.div
            key={replayIndex || "current"}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="space-y-2"
          >
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="bg-black/30 p-2 rounded">
                <span className="text-gray-500">Tick:</span>
                <span className="ml-2 text-green-400">{displayState.tick}</span>
              </div>
              <div className="bg-black/30 p-2 rounded">
                <span className="text-gray-500">Phase:</span>
                <span className={`ml-2 ${phaseColors[displayState.phase] || 'text-gray-400'}`}>
                  {displayState.phase}
                </span>
              </div>
              <div className="bg-black/30 p-2 rounded">
                <span className="text-gray-500">Ontology:</span>
                <span className="ml-2 text-cyan-400">{displayState.ontology}</span>
              </div>
              <div className="bg-black/30 p-2 rounded">
                <span className="text-gray-500">Coherence:</span>
                <span className="ml-2 text-yellow-400">{(displayState.coherence * 100).toFixed(0)}%</span>
              </div>
            </div>

            <div className="h-1 bg-gray-800 rounded overflow-hidden">
              <motion.div
                className="h-full bg-gradient-to-r from-purple-600 to-cyan-400"
                initial={{ width: 0 }}
                animate={{ width: `${displayState.coherence * 100}%` }}
              />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {history.length > 0 && (
        <div className="mt-3">
          <Slider
            value={[replayIndex ?? history.length - 1]}
            onValueChange={([v]) => setReplayIndex(v)}
            max={history.length - 1}
            min={0}
            step={1}
            className="py-1"
            data-testid="slider-timeline"
          />
          <div className="flex justify-between text-xs text-gray-600 mt-1">
            <span>-{((history.length - 1) * 1).toFixed(0)}s</span>
            <span className="text-purple-500">{history.length} states</span>
            <span>Now</span>
          </div>
        </div>
      )}

      {isReplaying && (
        <div className="mt-2 text-center">
          <span className="text-xs text-purple-400 animate-pulse">
            ◉ REPLAYING TEMPORAL ECHO...
          </span>
        </div>
      )}
    </motion.div>
  );
}
