import { useState, useEffect, useCallback, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Download, Radio, Zap, Orbit, Loader2, CheckCircle2, XCircle, Package, ArrowUpRight, ArrowDownLeft } from 'lucide-react';

interface TransferPacket {
  id: string;
  direction: 'send' | 'receive';
  data: string;
  size: number;
  status: 'pending' | 'transferring' | 'complete' | 'failed';
  progress: number;
  timestamp: number;
  frequency: number;
}

interface SubspacePortalProps {
  onTransfer?: (data: string, direction: 'send' | 'receive') => void;
}

export function SubspacePortal({ onTransfer }: SubspacePortalProps) {
  const [packets, setPackets] = useState<TransferPacket[]>([]);
  const [inputData, setInputData] = useState('');
  const [isPortalActive, setIsPortalActive] = useState(true);
  const [portalFrequency, setPortalFrequency] = useState(432);
  const [wavePhase, setWavePhase] = useState(0);
  const [totalTransferred, setTotalTransferred] = useState({ sent: 0, received: 0 });

  useEffect(() => {
    const interval = setInterval(() => {
      setWavePhase(prev => (prev + 3) % 360);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      setPackets(prev => prev.map(packet => {
        if (packet.status === 'transferring' && packet.progress < 100) {
          const newProgress = Math.min(100, packet.progress + Math.random() * 15 + 5);
          if (newProgress >= 100) {
            setTotalTransferred(t => ({
              ...t,
              [packet.direction === 'send' ? 'sent' : 'received']: 
                t[packet.direction === 'send' ? 'sent' : 'received'] + packet.size
            }));
            return { ...packet, progress: 100, status: 'complete' };
          }
          return { ...packet, progress: newProgress };
        }
        return packet;
      }));
    }, 200);
    return () => clearInterval(interval);
  }, []);

  const initiateTransfer = useCallback((direction: 'send' | 'receive', data?: string) => {
    const packetData = direction === 'send' ? inputData : `INCOMING_${Date.now().toString(36).toUpperCase()}`;
    if (direction === 'send' && !inputData.trim()) return;

    const newPacket: TransferPacket = {
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      direction,
      data: packetData,
      size: packetData.length * 8,
      status: 'pending',
      progress: 0,
      timestamp: Date.now(),
      frequency: portalFrequency + (Math.random() - 0.5) * 20
    };

    setPackets(prev => [newPacket, ...prev].slice(0, 10));

    setTimeout(() => {
      setPackets(prev => prev.map(p => 
        p.id === newPacket.id ? { ...p, status: 'transferring' } : p
      ));
    }, 300);

    if (direction === 'send') {
      setInputData('');
      onTransfer?.(packetData, direction);
    }
  }, [inputData, portalFrequency, onTransfer]);

  const simulateIncoming = useCallback(() => {
    initiateTransfer('receive');
  }, [initiateTransfer]);

  const waveformPath = useMemo(() => {
    const points = [];
    for (let i = 0; i < 100; i++) {
      const x = i * 3;
      const y = 25 + Math.sin((i + wavePhase) * 0.1) * 15 * (isPortalActive ? 1 : 0.2);
      points.push(`${i === 0 ? 'M' : 'L'} ${x} ${y}`);
    }
    return points.join(' ');
  }, [wavePhase, isPortalActive]);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending': return <Loader2 className="w-3 h-3 animate-spin text-yellow-400" />;
      case 'transferring': return <Radio className="w-3 h-3 text-cyan-400 animate-pulse" />;
      case 'complete': return <CheckCircle2 className="w-3 h-3 text-green-400" />;
      case 'failed': return <XCircle className="w-3 h-3 text-red-400" />;
      default: return null;
    }
  };

  return (
    <div className="h-full flex flex-col bg-black/90 text-cyan-400 font-mono p-3 overflow-hidden">
      <div className="flex items-center justify-between mb-3 border-b border-cyan-900/50 pb-2">
        <div className="flex items-center gap-2">
          <Orbit className="w-5 h-5" />
          <span className="text-sm font-bold tracking-wider">SUBSPACE PORTAL</span>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            onClick={() => setIsPortalActive(!isPortalActive)}
            className={`px-2 py-1 text-xs rounded border ${
              isPortalActive 
                ? 'border-cyan-400 bg-cyan-900/30 text-cyan-300' 
                : 'border-red-500 bg-red-900/30 text-red-400'
            }`}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            data-testid="portal-toggle"
          >
            {isPortalActive ? 'ACTIVO' : 'INACTIVO'}
          </motion.button>
        </div>
      </div>

      <div className="bg-black/50 rounded border border-cyan-900/30 p-2 mb-3">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-cyan-600">ONDA SUBESPACIO</span>
          <span className="text-xs text-purple-400">{portalFrequency.toFixed(1)} Hz</span>
        </div>
        <svg viewBox="0 0 300 50" className="w-full h-10">
          <defs>
            <linearGradient id="waveGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#00F0FF" stopOpacity="0.2" />
              <stop offset="50%" stopColor="#8B5CF6" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#00F0FF" stopOpacity="0.2" />
            </linearGradient>
          </defs>
          <motion.path
            d={waveformPath}
            fill="none"
            stroke="url(#waveGradient)"
            strokeWidth="2"
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 1 }}
          />
          {isPortalActive && (
            <motion.circle
              cx={150}
              cy={25}
              r={4}
              fill="#00F0FF"
              animate={{ 
                cx: [50, 250, 50],
                opacity: [0.5, 1, 0.5]
              }}
              transition={{ duration: 3, repeat: Infinity, ease: "linear" }}
            />
          )}
        </svg>
        <input
          type="range"
          min="100"
          max="1000"
          value={portalFrequency}
          onChange={(e) => setPortalFrequency(Number(e.target.value))}
          className="w-full h-1 bg-cyan-900/30 rounded appearance-none cursor-pointer"
          data-testid="frequency-slider"
        />
      </div>

      <div className="flex gap-2 mb-3">
        <input
          type="text"
          value={inputData}
          onChange={(e) => setInputData(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && initiateTransfer('send')}
          placeholder="Datos para transmitir..."
          className="flex-1 bg-black/50 border border-cyan-900/50 rounded px-2 py-1.5 text-xs text-cyan-300 placeholder-cyan-700 focus:outline-none focus:border-cyan-500"
          disabled={!isPortalActive}
          data-testid="input-data"
        />
        <motion.button
          onClick={() => initiateTransfer('send')}
          disabled={!isPortalActive || !inputData.trim()}
          className="px-3 py-1.5 bg-cyan-900/30 border border-cyan-500 rounded text-xs flex items-center gap-1 disabled:opacity-40 disabled:cursor-not-allowed"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          data-testid="send-button"
        >
          <Send className="w-3 h-3" /> ENVIAR
        </motion.button>
        <motion.button
          onClick={simulateIncoming}
          disabled={!isPortalActive}
          className="px-3 py-1.5 bg-purple-900/30 border border-purple-500 rounded text-xs flex items-center gap-1 disabled:opacity-40 disabled:cursor-not-allowed text-purple-300"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          data-testid="receive-button"
        >
          <Download className="w-3 h-3" /> RECIBIR
        </motion.button>
      </div>

      <div className="flex-1 bg-black/50 rounded border border-cyan-900/30 p-2 overflow-auto">
        <div className="text-xs text-cyan-600 mb-2 flex items-center justify-between">
          <span className="flex items-center gap-1"><Package className="w-3 h-3" /> PAQUETES</span>
          <div className="flex gap-3">
            <span className="text-green-400">↑ {totalTransferred.sent} bits</span>
            <span className="text-purple-400">↓ {totalTransferred.received} bits</span>
          </div>
        </div>
        <AnimatePresence mode="popLayout">
          {packets.length === 0 ? (
            <div className="text-center text-cyan-700 text-xs py-4">
              No hay transferencias activas
            </div>
          ) : (
            <div className="space-y-2">
              {packets.map(packet => (
                <motion.div
                  key={packet.id}
                  layout
                  initial={{ opacity: 0, x: packet.direction === 'send' ? 50 : -50 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, scale: 0.8 }}
                  className={`p-2 rounded border ${
                    packet.direction === 'send' 
                      ? 'border-green-900/50 bg-green-900/10' 
                      : 'border-purple-900/50 bg-purple-900/10'
                  }`}
                  data-testid={`packet-${packet.id}`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <div className="flex items-center gap-2">
                      {packet.direction === 'send' 
                        ? <ArrowUpRight className="w-3 h-3 text-green-400" />
                        : <ArrowDownLeft className="w-3 h-3 text-purple-400" />
                      }
                      <span className="text-xs truncate max-w-[120px]" title={packet.data}>
                        {packet.data}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-gray-500">{packet.size} bits</span>
                      {getStatusIcon(packet.status)}
                    </div>
                  </div>
                  {packet.status === 'transferring' && (
                    <div className="h-1 bg-black/50 rounded overflow-hidden">
                      <motion.div
                        className={`h-full rounded ${
                          packet.direction === 'send' ? 'bg-green-400' : 'bg-purple-400'
                        }`}
                        initial={{ width: 0 }}
                        animate={{ width: `${packet.progress}%` }}
                      />
                    </div>
                  )}
                </motion.div>
              ))}
            </div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
