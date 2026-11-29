import { useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Loader2, Upload, X, Code, MessageSquare } from 'lucide-react';

interface VorticeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (result: VorticeResult) => void;
}

interface VorticeResult {
  success: boolean;
  reply: string;
  type: 'skill' | 'oracle' | 'error';
  skill_name?: string;
  error?: string;
}

export function VorticeModal({ isOpen, onClose, onSubmit }: VorticeModalProps) {
  const [text, setText] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const detectType = (input: string): 'code' | 'text' => {
    const codePatterns = [
      /```python/i,
      /def\s+execute\s*\(/,
      /def\s+register\s*\(/,
      /^import\s+/m,
      /^from\s+\w+\s+import/m,
      /SKILL_NAME\s*=/
    ];
    return codePatterns.some(p => p.test(input)) ? 'code' : 'text';
  };

  const inputType = detectType(text);

  const handleSubmit = async () => {
    if (!text.trim()) return;
    
    setIsSubmitting(true);
    setError(null);
    
    try {
      const response = await fetch('/api/vortice', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        setError(data.error || 'Error en la transmisión');
        return;
      }
      
      onSubmit({
        success: data.success,
        reply: data.reply,
        type: data.type,
        skill_name: data.skill_name,
        error: data.error
      });
      
      if (data.success) {
        setText('');
        onClose();
      } else {
        setError(data.error || 'Error desconocido');
      }
    } catch (err) {
      setError('Error de conexión con el servidor');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="max-w-2xl bg-black/95 border-purple-500/50 text-white">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-purple-400 font-mono">
            <div className="w-3 h-3 rounded-full bg-purple-500 animate-pulse" />
            VÓRTICE - Ingesta Directa
          </DialogTitle>
          <DialogDescription className="text-gray-400 font-mono text-xs">
            Pega código Python para crear Skills automáticamente, o texto para el Oráculo.
          </DialogDescription>
        </DialogHeader>
        
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-gray-500">Estado: ESPERANDO TRANSMISIÓN</span>
            <span className={`flex items-center gap-1 ${inputType === 'code' ? 'text-green-400' : 'text-cyan-400'}`}>
              {inputType === 'code' ? (
                <>
                  <Code className="w-3 h-3" />
                  Código Python detectado
                </>
              ) : (
                <>
                  <MessageSquare className="w-3 h-3" />
                  Texto para Oráculo
                </>
              )}
            </span>
          </div>
          
          <Textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder={`Pega aquí tu código o texto...

Para Skills automáticos, incluye:
  def execute(args, kernel):
      # Tu lógica aquí
      return "resultado"
  
  def register(kernel):
      kernel.register_command('mi_comando', execute)

O simplemente escribe texto para enviarlo al Oráculo.`}
            className="min-h-[300px] bg-gray-900/50 border-purple-500/30 text-gray-100 font-mono text-sm resize-none"
            disabled={isSubmitting}
          />
          
          {error && (
            <div className="bg-red-900/20 border border-red-500/30 rounded p-2 text-red-400 text-xs font-mono">
              ⚠ {error}
            </div>
          )}
          
          <div className="flex items-center justify-between">
            <div className="text-xs text-gray-500 font-mono">
              {text.length} caracteres | {text.split('\n').length} líneas
            </div>
            
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={onClose}
                disabled={isSubmitting}
                className="border-gray-600 text-gray-400 hover:bg-gray-800"
              >
                <X className="w-3 h-3 mr-1" />
                Cancelar
              </Button>
              
              <Button
                size="sm"
                onClick={handleSubmit}
                disabled={!text.trim() || isSubmitting}
                className={`${inputType === 'code' 
                  ? 'bg-green-600 hover:bg-green-700' 
                  : 'bg-purple-600 hover:bg-purple-700'
                }`}
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                    Procesando...
                  </>
                ) : (
                  <>
                    <Upload className="w-3 h-3 mr-1" />
                    {inputType === 'code' ? 'Absorber Skill' : 'Enviar al Oráculo'}
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
