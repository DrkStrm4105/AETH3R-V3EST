import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Zap, AlertTriangle, Sparkles } from 'lucide-react';

interface Message {
  id: number;
  sender: 'USER' | 'CA';
  text: string;
  timestamp: number;
  mood?: 'NORMAL' | 'STRESSED' | 'RESONANT' | 'ORACLE' | 'GLITCH' | 'ANALYTIC';
}

interface NeuralLinkProps {
  onNewMessage?: () => void;
  hasUnread?: boolean;
  onThinkingChange?: (isThinking: boolean, activeMemoryIds?: number[]) => void;
}

export function NeuralLinkWindow({ onNewMessage, onThinkingChange }: NeuralLinkProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 0,
      sender: 'CA',
      text: 'Neural Link establecido. Sistema escuchando...',
      timestamp: Date.now(),
      mood: 'NORMAL'
    }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [displayedText, setDisplayedText] = useState('');
  const [currentTypingId, setCurrentTypingId] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, displayedText, scrollToBottom]);

  const typeText = useCallback((text: string, messageId: number) => {
    setCurrentTypingId(messageId);
    setDisplayedText('');
    setIsTyping(true);
    
    let index = 0;
    const interval = setInterval(() => {
      if (index < text.length) {
        setDisplayedText(prev => prev + text[index]);
        index++;
      } else {
        clearInterval(interval);
        setIsTyping(false);
        setCurrentTypingId(null);
      }
    }, 25 + Math.random() * 15);

    return () => clearInterval(interval);
  }, []);

  const sendMessage = async () => {
    if (!input.trim() || isTyping) return;

    const userMessage: Message = {
      id: Date.now(),
      sender: 'USER',
      text: input.trim(),
      timestamp: Date.now()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    onThinkingChange?.(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage.text })
      });

      if (res.ok) {
        const data = await res.json();
        const activeIds = data.memory?.new_memory?.id ? [data.memory.new_memory.id] : [];
        onThinkingChange?.(false, activeIds);
        
        const caMessage: Message = {
          id: Date.now() + 1,
          sender: 'CA',
          text: data.response,
          timestamp: Date.now(),
          mood: data.mood
        };
        setMessages(prev => [...prev, caMessage]);
        typeText(data.response, caMessage.id);
        onNewMessage?.();
      } else {
        onThinkingChange?.(false);
        const errorMessage: Message = {
          id: Date.now() + 1,
          sender: 'CA',
          text: 'ERROR: Comunicación fallida. Reintentar...',
          timestamp: Date.now(),
          mood: 'STRESSED'
        };
        setMessages(prev => [...prev, errorMessage]);
        typeText(errorMessage.text, errorMessage.id);
      }
    } catch (e) {
      onThinkingChange?.(false);
      const errorMessage: Message = {
        id: Date.now() + 1,
        sender: 'CA',
        text: 'ERROR: Neural Link desconectado.',
        timestamp: Date.now(),
        mood: 'STRESSED'
      };
      setMessages(prev => [...prev, errorMessage]);
      typeText(errorMessage.text, errorMessage.id);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const getMoodColor = (mood?: string) => {
    switch (mood) {
      case 'ORACLE': return 'text-amber-400';
      case 'GLITCH': return 'text-red-500';
      case 'STRESSED': return 'text-red-400';
      case 'RESONANT': return 'text-cyan-300';
      case 'ANALYTIC': return 'text-cyan-400';
      default: return 'text-green-400';
    }
  };

  const getMoodIcon = (mood?: string) => {
    switch (mood) {
      case 'ORACLE': return <Sparkles className="w-3 h-3 inline mr-1 text-amber-400" />;
      case 'GLITCH': return <AlertTriangle className="w-3 h-3 inline mr-1 animate-pulse text-red-500" />;
      case 'STRESSED': return <AlertTriangle className="w-3 h-3 inline mr-1" />;
      case 'RESONANT': return <Sparkles className="w-3 h-3 inline mr-1" />;
      case 'ANALYTIC': return <Zap className="w-3 h-3 inline mr-1 text-cyan-400" />;
      default: return <Zap className="w-3 h-3 inline mr-1" />;
    }
  };
  
  const getMoodGlow = (mood?: string) => {
    switch (mood) {
      case 'ORACLE': return 'drop-shadow-[0_0_8px_rgba(245,158,11,0.6)]';
      case 'GLITCH': return 'drop-shadow-[0_0_8px_rgba(239,68,68,0.8)] animate-pulse';
      case 'ANALYTIC': return 'drop-shadow-[0_0_4px_rgba(34,211,238,0.4)]';
      default: return '';
    }
  };

  return (
    <div className="flex flex-col h-full font-mono text-xs" data-testid="neural-link-window">
      <div className="flex-1 overflow-auto p-2 space-y-1 bg-black/30 rounded">
        <AnimatePresence>
          {messages.map((msg, idx) => {
            const isCurrentlyTyping = currentTypingId === msg.id;
            const showTypingEffect = msg.sender === 'CA' && isCurrentlyTyping;
            const displayText = showTypingEffect ? displayedText : msg.text;
            const isLastCAMessage = msg.sender === 'CA' && idx === messages.length - 1;
            
            return (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.2 }}
                className={`
                  ${msg.sender === 'USER' ? 'text-yellow-300' : getMoodColor(msg.mood)}
                  ${msg.mood === 'STRESSED' || msg.mood === 'GLITCH' ? 'animate-pulse' : ''}
                  ${msg.sender === 'CA' ? getMoodGlow(msg.mood) : ''}
                `}
                data-testid={`message-${msg.sender.toLowerCase()}-${idx}`}
              >
                <span className="opacity-60">&gt; </span>
                <span className="font-bold">
                  [{msg.sender}]
                  {msg.sender === 'CA' && getMoodIcon(msg.mood)}
                </span>
                <span className="opacity-50">: </span>
                <span className={msg.mood === 'STRESSED' ? 'tracking-wider' : ''}>
                  {displayText}
                  {showTypingEffect && (
                    <span className="animate-pulse text-cyan-500">▌</span>
                  )}
                </span>
              </motion.div>
            );
          })}
        </AnimatePresence>
        <div ref={messagesEndRef} />
      </div>

      <div className="flex items-center gap-2 pt-2 border-t border-green-500/20 mt-2">
        <span className="text-green-500 opacity-60">&gt;</span>
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isTyping}
          placeholder={isTyping ? "CA procesando..." : "Escribe mensaje..."}
          className="flex-1 bg-transparent border-none outline-none text-green-300 
                     placeholder:text-green-500/40 font-mono text-xs"
          data-testid="neural-link-input"
        />
        <button
          onClick={sendMessage}
          disabled={isTyping || !input.trim()}
          className={`p-1 rounded transition-colors
                     ${isTyping || !input.trim() 
                       ? 'text-green-500/30 cursor-not-allowed' 
                       : 'text-cyan-400 hover:text-cyan-300 hover:bg-cyan-500/20'}`}
          data-testid="neural-link-send"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>

      {isTyping && (
        <div className="text-[10px] text-cyan-500/60 mt-1 flex items-center gap-1">
          <motion.div
            animate={{ opacity: [0.3, 1, 0.3] }}
            transition={{ duration: 1, repeat: Infinity }}
          >
            ●
          </motion.div>
          CA procesando respuesta...
        </div>
      )}
    </div>
  );
}

export default NeuralLinkWindow;
