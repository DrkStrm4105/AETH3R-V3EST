import { useState, useRef, useEffect } from "react";
import { Command, Mic, MicOff } from "lucide-react";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";
import { speakLog, updateVoiceState } from "@/lib/audio/systemAudio";
import { useListen } from "@/hooks/useListen";

interface SystemVoiceState {
  resonance?: number;
  entropy?: number;
  stress?: number;
  glitch?: boolean;
  annihilation?: boolean;
}

interface TerminalProps {
  onCommand: (cmd: string, apiResponse?: any) => void;
  logs: string[];
  className?: string;
  systemState?: SystemVoiceState;
}

export function Terminal({ onCommand, logs, className, systemState }: TerminalProps) {
  const [input, setInput] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const formRef = useRef<HTMLFormElement>(null);
  const pendingSubmitRef = useRef<string | null>(null);
  
  const { 
    isListening, 
    isProcessing: isVoiceProcessing, 
    transcript, 
    isSupported: isVoiceSupported,
    startListening,
    stopListening,
    resetTranscript
  } = useListen();
  
  useEffect(() => {
    if (systemState) {
      updateVoiceState(systemState);
    }
  }, [systemState]);

  // Auto-scroll to bottom on new logs
  useEffect(() => {
    if (scrollRef.current) {
      const scrollable = scrollRef.current.querySelector('[data-radix-scroll-area-viewport]');
      if (scrollable) {
         scrollable.scrollTop = scrollable.scrollHeight;
      }
    }
  }, [logs]);
  
  // Normalize transcript: remove punctuation, extra whitespace
  const normalizeTranscript = (text: string): string => {
    return text
      .replace(/[.,!?;:]+$/g, '') // Remove trailing punctuation
      .replace(/\s+/g, ' ') // Collapse whitespace
      .trim();
  };
  
  // Check for auto-submit keywords at end
  const checkAutoSubmit = (text: string): { shouldSubmit: boolean; command: string } => {
    const normalized = normalizeTranscript(text).toLowerCase();
    const autoSubmitKeywords = ['ejecutar', 'ejecuta', 'enviar', 'enter', 'run', 'execute'];
    
    for (const keyword of autoSubmitKeywords) {
      // Match keyword at end with possible word boundary
      const regex = new RegExp(`\\s${keyword}$|^${keyword}$`);
      if (regex.test(normalized)) {
        const command = text.replace(new RegExp(`\\s*${keyword}[.,!?;:]*\\s*$`, 'i'), '').trim();
        return { shouldSubmit: true, command: normalizeTranscript(command) };
      }
    }
    
    return { shouldSubmit: false, command: normalizeTranscript(text) };
  };
  
  // Submit command programmatically
  const submitCommand = async (command: string) => {
    if (!command.trim() || isProcessing) return;
    
    setInput("");
    setIsProcessing(true);
    
    try {
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command })
      });
      
      if (!response.ok) throw new Error(`API error: ${response.status}`);
      
      const data = await response.json();
      if (data.reply) {
        speakLog(data.reply, {
          ...systemState,
          glitch: data.glitch,
          annihilation: data.reply?.includes('ANIQUILACIÓN') || data.reply?.includes('ANNIHIL')
        });
      }
      onCommand(command, data);
    } catch (error) {
      console.error('Terminal API error:', error);
      onCommand(command, {
        reply: `[ERROR] Failed to reach backend: ${error}`,
        glitch: true,
        quantumState: { bus: [0,0,0], entropy: 0, particles: [] },
        logs: []
      });
    } finally {
      setIsProcessing(false);
    }
  };
  
  // Handle voice transcript - inject into input and auto-submit on "ejecutar"
  useEffect(() => {
    if (transcript) {
      const { shouldSubmit, command } = checkAutoSubmit(transcript);
      
      setInput(command);
      
      if (shouldSubmit && command && !isProcessing) {
        stopListening();
        pendingSubmitRef.current = command;
      }
    }
  }, [transcript, stopListening, isProcessing]);
  
  // Execute pending voice command after listening stops
  useEffect(() => {
    if (!isListening && pendingSubmitRef.current) {
      const command = pendingSubmitRef.current;
      pendingSubmitRef.current = null;
      submitCommand(command);
    }
  }, [isListening]);
  
  // Click to toggle listening
  const handleMicClick = () => {
    if (isListening) {
      stopListening();
    } else {
      resetTranscript();
      startListening();
    }
  };
  
  // Hold-to-talk handlers
  const handleMicMouseDown = () => {
    if (!isListening) {
      resetTranscript();
      startListening();
    }
  };
  
  const handleMicMouseUp = () => {
    if (isListening) {
      stopListening();
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isProcessing) return;
    
    const command = input;
    setInput("");
    setIsProcessing(true);
    
    try {
      // POST to Flask backend API
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ command })
      });
      
      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }
      
      const data = await response.json();
      
      // Speak important responses via TTS with reactive voice modulation
      if (data.reply) {
        speakLog(data.reply, {
          ...systemState,
          glitch: data.glitch,
          annihilation: data.reply?.includes('ANIQUILACIÓN') || data.reply?.includes('ANNIHIL')
        });
      }
      
      // Pass response to parent component
      onCommand(command, data);
      
    } catch (error) {
      console.error('Terminal API error:', error);
      onCommand(command, {
        reply: `[ERROR] Failed to reach backend: ${error}`,
        glitch: true,
        quantumState: { bus: [0,0,0], entropy: 0, particles: [] },
        logs: []
      });
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className={cn("flex flex-col h-full bg-black/40 border border-border rounded-lg overflow-hidden font-mono text-sm", className)}>
      <div className="bg-muted/30 px-4 py-2 border-b border-border flex items-center gap-2 text-xs text-muted-foreground uppercase tracking-wider">
        <Command className="w-3 h-3" />
        <span>Terminal Interface</span>
      </div>
      
      <ScrollArea ref={scrollRef} className="flex-1 p-4">
        <div className="space-y-1">
          {logs.map((log, i) => {
            const isOracle = log.includes('[ORÁCULO]') || log.includes('[GENESIS]');
            const isError = log.includes('[ERROR]') || log.includes('⚠');
            const isSuccess = log.includes('✓') || log.includes('🧬');
            
            return (
              <div 
                key={i} 
                className={cn(
                  "break-all font-mono",
                  isOracle && "text-cyan-400 bg-gradient-to-r from-cyan-500/10 to-purple-500/10 px-2 py-1 rounded border-l-2 border-cyan-400",
                  isError && "text-red-400",
                  isSuccess && !isOracle && "text-green-400",
                  !isOracle && !isError && !isSuccess && "text-primary/80"
                )}
              >
                <span className={cn("mr-2", isOracle ? "text-purple-400" : "opacity-50")}>
                  {isOracle ? '◈' : '>'}
                </span>
                {log}
              </div>
            );
          })}
        </div>
      </ScrollArea>

      <form onSubmit={handleSubmit} className="p-2 bg-muted/10 border-t border-border flex items-center gap-2">
        <span className={`text-primary font-bold pl-2 ${isProcessing ? 'animate-pulse' : ''}`}>$</span>
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isProcessing || isListening}
          className="flex-1 bg-transparent border-none outline-none text-foreground placeholder:text-muted-foreground/50 h-8 font-mono disabled:opacity-50"
          placeholder={
            isListening 
              ? (isVoiceProcessing ? "Procesando..." : "🎙️ Escuchando... (di 'ejecutar' al final)")
              : isProcessing 
                ? "Processing..." 
                : "Enter command (try 'help')..."
          }
          autoFocus
          data-testid="input-terminal"
        />
        {isVoiceSupported && (
          <button
            type="button"
            onClick={handleMicClick}
            onMouseDown={handleMicMouseDown}
            onMouseUp={handleMicMouseUp}
            onMouseLeave={handleMicMouseUp}
            onTouchStart={handleMicMouseDown}
            onTouchEnd={handleMicMouseUp}
            className={cn(
              "p-2 rounded-md transition-all duration-200 select-none",
              isListening 
                ? "bg-red-500/20 text-red-500 animate-pulse" 
                : "bg-muted/30 text-muted-foreground hover:text-primary hover:bg-muted/50"
            )}
            title={isListening ? "Suelta para enviar" : "Mantén pulsado para hablar"}
            data-testid="button-mic"
          >
            {isListening ? (
              <Mic className="w-4 h-4" />
            ) : (
              <MicOff className="w-4 h-4" />
            )}
          </button>
        )}
      </form>
    </div>
  );
}
