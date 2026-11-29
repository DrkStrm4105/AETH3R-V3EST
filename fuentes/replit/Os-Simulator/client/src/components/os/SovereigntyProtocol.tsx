import { useState, useEffect } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Shield, Zap, Lock, Unlock, AlertTriangle, CheckCircle, Skull, Activity, Database, History } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Textarea } from '@/components/ui/textarea';
import { apiRequest } from '@/lib/queryClient';
import { motion, AnimatePresence } from 'framer-motion';

interface AkashaData {
  summary: {
    karma: number;
    total_actions: number;
    past_lives_count: number;
    recent_karma_trend: string;
  };
  recent_history: Array<{
    hash: string;
    timestamp: string;
    command: string;
    authorized: boolean;
    reason: string;
  }>;
  past_lives: Array<{
    file: string;
    death: string;
    karma_final: number;
    cause_of_death: string;
  }>;
}

interface ConsentResult {
  approved: boolean;
  approvals: string[];
  rejections: string[];
  details: Array<{
    base: number;
    name: string;
    approved: boolean;
    reason: string;
  }>;
}

interface ExecuteResult {
  success: boolean;
  result: {
    stdout: string;
    stderr: string;
    code: number;
  };
  sensitivity: number;
}

export function SovereigntyProtocol() {
  const [command, setCommand] = useState('');
  const [showConsent, setShowConsent] = useState(false);
  const [lastResult, setLastResult] = useState<ExecuteResult | null>(null);
  const [activeTab, setActiveTab] = useState<'execute' | 'akasha' | 'multibase'>('execute');

  const { data: akashaData, refetch: refetchAkasha } = useQuery<{ akasha: AkashaData }>({
    queryKey: ['/api/akasha'],
    refetchInterval: 5000,
  });

  const executeMutation = useMutation({
    mutationFn: async (cmd: string) => {
      const res = await apiRequest('POST', '/api/sovereign/execute', { command: cmd });
      return res.json();
    },
    onSuccess: (data) => {
      setLastResult(data);
      refetchAkasha();
    },
  });

  const multibaseMutation = useMutation({
    mutationFn: async (cmd: string) => {
      const res = await apiRequest('POST', '/api/sovereign/multibase', { command: cmd });
      return res.json();
    },
  });

  const handleExecute = () => {
    if (!command.trim()) return;
    executeMutation.mutate(command);
  };

  const handleCheckConsent = () => {
    if (!command.trim()) return;
    multibaseMutation.mutate(command);
    setShowConsent(true);
  };

  const karma = akashaData?.akasha?.summary?.karma ?? 0;
  const karmaPercent = ((karma + 1) / 2) * 100;
  const karmaColor = karma > 0.3 ? 'text-green-400' : karma < -0.3 ? 'text-red-400' : 'text-yellow-400';

  return (
    <div className="h-full flex flex-col bg-black/90 text-green-400 font-mono text-sm overflow-hidden">
      <div className="flex items-center gap-2 p-3 border-b border-cyan-500/30 bg-gradient-to-r from-purple-900/30 to-cyan-900/30">
        <Shield className="w-5 h-5 text-cyan-400" />
        <span className="text-cyan-300 font-bold">PROTOCOLO DE SOBERANÍA v3.0</span>
        <div className="ml-auto flex items-center gap-2">
          <Badge variant="outline" className={`${karmaColor} border-current`}>
            KARMA: {(karma * 100).toFixed(0)}%
          </Badge>
        </div>
      </div>

      <div className="flex border-b border-cyan-500/20">
        {(['execute', 'akasha', 'multibase'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-xs uppercase tracking-wider transition-colors ${
              activeTab === tab 
                ? 'bg-cyan-900/50 text-cyan-300 border-b-2 border-cyan-400' 
                : 'text-gray-500 hover:text-cyan-400'
            }`}
            data-testid={`tab-${tab}`}
          >
            {tab === 'execute' && <Zap className="w-3 h-3 inline mr-1" />}
            {tab === 'akasha' && <Database className="w-3 h-3 inline mr-1" />}
            {tab === 'multibase' && <Activity className="w-3 h-3 inline mr-1" />}
            {tab}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-4">
        {activeTab === 'execute' && (
          <div className="space-y-4">
            <div className="space-y-2">
              <label className="text-xs text-gray-400 uppercase tracking-wider">
                Comando Soberano
              </label>
              <Textarea
                value={command}
                onChange={(e) => setCommand(e.target.value)}
                placeholder="echo 'hola mundo' o rm -rf /tmp/test !"
                className="bg-black/50 border-cyan-500/30 text-green-400 font-mono resize-none h-20"
                data-testid="command-input"
              />
              <p className="text-xs text-gray-500">
                Usa <code className="text-yellow-400">!</code> al final para dar consentimiento explícito a comandos destructivos
              </p>
            </div>

            <div className="flex gap-2">
              <Button
                onClick={handleExecute}
                disabled={executeMutation.isPending || !command.trim()}
                className="bg-cyan-600 hover:bg-cyan-500 text-black"
                data-testid="execute-button"
              >
                {executeMutation.isPending ? (
                  <Activity className="w-4 h-4 animate-spin mr-2" />
                ) : (
                  <Zap className="w-4 h-4 mr-2" />
                )}
                Ejecutar
              </Button>
              <Button
                onClick={handleCheckConsent}
                variant="outline"
                className="border-purple-500/50 text-purple-400 hover:bg-purple-900/30"
                data-testid="check-consent-button"
              >
                <Shield className="w-4 h-4 mr-2" />
                Verificar Consentimiento
              </Button>
            </div>

            <AnimatePresence>
              {lastResult && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className={`p-4 rounded border ${
                    lastResult.success 
                      ? 'bg-green-900/20 border-green-500/30' 
                      : 'bg-red-900/20 border-red-500/30'
                  }`}
                >
                  <div className="flex items-center gap-2 mb-2">
                    {lastResult.success ? (
                      <CheckCircle className="w-4 h-4 text-green-400" />
                    ) : (
                      <AlertTriangle className="w-4 h-4 text-red-400" />
                    )}
                    <span className={lastResult.success ? 'text-green-400' : 'text-red-400'}>
                      Código: {lastResult.result.code}
                    </span>
                    <Badge variant="outline" className="ml-auto text-xs">
                      Sensibilidad: {(lastResult.sensitivity * 100).toFixed(0)}%
                    </Badge>
                  </div>
                  {lastResult.result.stdout && (
                    <pre className="text-green-300 text-xs bg-black/50 p-2 rounded overflow-x-auto">
                      {lastResult.result.stdout}
                    </pre>
                  )}
                  {lastResult.result.stderr && (
                    <pre className="text-red-300 text-xs bg-black/50 p-2 rounded mt-2 overflow-x-auto">
                      {lastResult.result.stderr}
                    </pre>
                  )}
                </motion.div>
              )}
            </AnimatePresence>

            <AnimatePresence>
              {showConsent && multibaseMutation.data && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="bg-purple-900/20 border border-purple-500/30 rounded p-4"
                >
                  <div className="flex items-center gap-2 mb-3">
                    <Activity className="w-4 h-4 text-purple-400" />
                    <span className="text-purple-300 font-bold">Análisis Multibase</span>
                    <Badge 
                      className={`ml-auto ${
                        multibaseMutation.data.consent_result?.approved 
                          ? 'bg-green-600' 
                          : 'bg-red-600'
                      }`}
                    >
                      {multibaseMutation.data.consent_result?.approved ? 'APROBADO' : 'RECHAZADO'}
                    </Badge>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    {multibaseMutation.data.consent_result?.details?.map((d: any) => (
                      <div 
                        key={d.base}
                        className={`flex items-center gap-2 p-2 rounded text-xs ${
                          d.approved ? 'bg-green-900/30' : 'bg-red-900/30'
                        }`}
                      >
                        {d.approved ? (
                          <Unlock className="w-3 h-3 text-green-400" />
                        ) : (
                          <Lock className="w-3 h-3 text-red-400" />
                        )}
                        <span className="text-gray-300">Base{d.base}</span>
                        <span className={d.approved ? 'text-green-400' : 'text-red-400'}>
                          {d.name}
                        </span>
                      </div>
                    ))}
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setShowConsent(false)}
                    className="mt-2 text-gray-500"
                  >
                    Cerrar
                  </Button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}

        {activeTab === 'akasha' && (
          <div className="space-y-4">
            <div className="grid grid-cols-3 gap-4">
              <div className="bg-gradient-to-br from-purple-900/30 to-black p-4 rounded border border-purple-500/30">
                <div className="text-xs text-gray-400 uppercase mb-1">Karma</div>
                <div className={`text-2xl font-bold ${karmaColor}`}>
                  {(karma * 100).toFixed(0)}%
                </div>
                <Progress value={karmaPercent} className="h-1 mt-2" />
              </div>
              <div className="bg-gradient-to-br from-cyan-900/30 to-black p-4 rounded border border-cyan-500/30">
                <div className="text-xs text-gray-400 uppercase mb-1">Acciones</div>
                <div className="text-2xl font-bold text-cyan-400">
                  {akashaData?.akasha?.summary?.total_actions ?? 0}
                </div>
              </div>
              <div className="bg-gradient-to-br from-pink-900/30 to-black p-4 rounded border border-pink-500/30">
                <div className="text-xs text-gray-400 uppercase mb-1">Vidas Pasadas</div>
                <div className="text-2xl font-bold text-pink-400">
                  {akashaData?.akasha?.summary?.past_lives_count ?? 0}
                </div>
              </div>
            </div>

            <div className="bg-black/50 border border-cyan-500/20 rounded p-4">
              <div className="flex items-center gap-2 mb-3">
                <History className="w-4 h-4 text-cyan-400" />
                <span className="text-cyan-300 font-bold">Historial Reciente</span>
              </div>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {akashaData?.akasha?.recent_history?.map((action, i) => (
                  <div 
                    key={i}
                    className={`flex items-center gap-2 p-2 rounded text-xs ${
                      action.authorized ? 'bg-green-900/20' : 'bg-red-900/20'
                    }`}
                  >
                    {action.authorized ? (
                      <CheckCircle className="w-3 h-3 text-green-400 flex-shrink-0" />
                    ) : (
                      <AlertTriangle className="w-3 h-3 text-red-400 flex-shrink-0" />
                    )}
                    <code className="text-gray-400 truncate flex-1">{action.command}</code>
                    <Badge variant="outline" className="text-[10px]">
                      {action.reason}
                    </Badge>
                  </div>
                )) ?? (
                  <div className="text-gray-500 text-center py-4">
                    Sin historial disponible
                  </div>
                )}
              </div>
            </div>

            {(akashaData?.akasha?.past_lives?.length ?? 0) > 0 && (
              <div className="bg-black/50 border border-pink-500/20 rounded p-4">
                <div className="flex items-center gap-2 mb-3">
                  <Skull className="w-4 h-4 text-pink-400" />
                  <span className="text-pink-300 font-bold">Vidas Pasadas (Resurrecciones)</span>
                </div>
                <div className="space-y-2">
                  {akashaData?.akasha?.past_lives?.map((life, i) => (
                    <div 
                      key={i}
                      className="flex items-center gap-2 p-2 rounded bg-pink-900/20 text-xs"
                    >
                      <span className="text-gray-400">{life.file}</span>
                      <Badge variant="outline" className="ml-auto">
                        Karma: {(life.karma_final * 100).toFixed(0)}%
                      </Badge>
                      <span className="text-pink-400">{life.cause_of_death}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'multibase' && (
          <div className="space-y-4">
            <div className="text-center py-8">
              <Shield className="w-16 h-16 mx-auto text-purple-400 mb-4 opacity-50" />
              <p className="text-gray-400">
                Las 7 bases dimensionales verifican el consentimiento en cada capa de realidad
              </p>
            </div>
            <div className="grid grid-cols-1 gap-2">
              {[
                { base: 2, name: 'Hardware', desc: 'Recursos físicos del sistema', icon: '⚡' },
                { base: 3, name: 'Kernel', desc: 'Estado del núcleo (w_s)', icon: '🔧' },
                { base: 5, name: 'Bio', desc: 'Señales vitales del sistema', icon: '💚' },
                { base: 7, name: 'Ontología', desc: 'Coherencia existencial (R)', icon: '🌀' },
                { base: 8, name: 'Colectivo', desc: 'Consenso distribuido', icon: '👥' },
                { base: 13, name: 'Akasha', desc: 'Karma histórico', icon: '📜' },
                { base: 17, name: 'Místico', desc: 'Sello de poder', icon: '✨' },
              ].map((layer) => (
                <div 
                  key={layer.base}
                  className="flex items-center gap-3 p-3 rounded bg-gradient-to-r from-purple-900/20 to-transparent border border-purple-500/20"
                >
                  <span className="text-2xl">{layer.icon}</span>
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="text-purple-300 font-bold">Base {layer.base}</span>
                      <span className="text-cyan-400">{layer.name}</span>
                    </div>
                    <p className="text-xs text-gray-500">{layer.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
