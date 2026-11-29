import { useState, useRef, useCallback, useEffect } from "react";
import { KernelState } from "@/lib/os/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Folder, FileText, FolderOpen, Plus, Upload, Loader2, Check, X } from "lucide-react";
import { cn } from "@/lib/utils";

interface UploadedDoc {
  name: string;
  size: number;
}

export function FileSystem({ kernel }: { kernel: KernelState }) {
  const { fs } = kernel;
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [documents, setDocuments] = useState<UploadedDoc[]>([]);
  const [lastMessage, setLastMessage] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const currentFiles = Object.values(fs.files).filter(f => f.parentId === fs.currentDirId);
  const currentDir = fs.files[fs.currentDirId];

  const fetchDocuments = useCallback(async () => {
    try {
      const response = await fetch('/api/documents');
      if (response.ok) {
        const data = await response.json();
        setDocuments(data.documents || []);
      }
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const uploadFile = async (file: File) => {
    if (!file.name.endsWith('.txt') && !file.name.endsWith('.md')) {
      setUploadStatus('error');
      setLastMessage('Solo archivos .txt y .md');
      setTimeout(() => setUploadStatus('idle'), 3000);
      return;
    }

    setIsUploading(true);
    setUploadStatus('idle');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();

      if (response.ok) {
        setUploadStatus('success');
        setLastMessage(data.message || `Archivo ${file.name} subido`);
        fetchDocuments();
      } else {
        setUploadStatus('error');
        setLastMessage(data.error || 'Error al subir');
      }
    } catch (error) {
      setUploadStatus('error');
      setLastMessage('Error de conexión');
    } finally {
      setIsUploading(false);
      setTimeout(() => setUploadStatus('idle'), 4000);
    }
  };

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      uploadFile(files[0]);
    }
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      uploadFile(files[0]);
    }
    e.target.value = '';
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes}b`;
    return `${(bytes / 1024).toFixed(1)}kb`;
  };

  return (
    <Card 
      className={cn(
        "h-full flex flex-col bg-card/50 backdrop-blur-sm transition-all duration-200",
        isDragging && "ring-2 ring-cyan-400 bg-cyan-500/10"
      )}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      <CardHeader className="py-3 px-4 border-b border-border">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center gap-2">
          <FolderOpen className="w-4 h-4 text-primary" />
          VFS Explorer
          {documents.length > 0 && (
            <span className="text-xs text-muted-foreground ml-auto">
              {documents.length} docs
            </span>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-4 flex flex-col min-h-0">
        <div className="text-xs text-muted-foreground mb-3 font-mono bg-muted/20 p-1.5 rounded border border-border/50 truncate">
          /home/{currentDir.name}
        </div>
        
        <div className="space-y-1 flex-1 overflow-y-auto">
          {documents.length > 0 && (
            <>
              <div className="text-[10px] text-cyan-400 font-mono mb-1 uppercase tracking-wider">
                📚 Conocimiento Externo
              </div>
              {documents.map(doc => (
                <div 
                  key={doc.name} 
                  className="flex items-center gap-2 p-2 rounded bg-cyan-500/5 border border-cyan-500/20 hover:bg-cyan-500/10 transition-colors cursor-default group"
                  data-testid={`doc-${doc.name}`}
                >
                  <FileText className="w-4 h-4 text-cyan-400" />
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-mono text-cyan-300 truncate">{doc.name}</div>
                    <div className="text-[10px] text-muted-foreground">
                      {formatSize(doc.size)}
                    </div>
                  </div>
                </div>
              ))}
              <div className="border-t border-border/30 my-2" />
            </>
          )}
          
          {currentFiles.length === 0 && documents.length === 0 ? (
            <div className="text-xs text-muted-foreground italic p-2">Empty Directory</div>
          ) : (
            currentFiles.map(file => (
              <div key={file.id} className="flex items-center gap-2 p-2 rounded hover:bg-white/5 transition-colors cursor-default group">
                {file.type === 'DIR' ? (
                  <Folder className="w-4 h-4 text-blue-400" />
                ) : (
                  <FileText className="w-4 h-4 text-slate-400" />
                )}
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-mono text-foreground truncate">{file.name}</div>
                  <div className="text-[10px] text-muted-foreground flex justify-between">
                     <span>{file.type}</span>
                     <span>{file.size}b</span>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
        
        {isDragging && (
          <div className="absolute inset-0 flex items-center justify-center bg-cyan-500/20 backdrop-blur-sm rounded-lg z-10">
            <div className="text-center">
              <Upload className="w-8 h-8 text-cyan-400 mx-auto mb-2 animate-bounce" />
              <p className="text-sm text-cyan-300 font-mono">Suelta el archivo aquí</p>
            </div>
          </div>
        )}
        
        <div className="mt-4 pt-3 border-t border-border/50">
          <input
            ref={fileInputRef}
            type="file"
            accept=".txt,.md"
            onChange={handleFileSelect}
            className="hidden"
            data-testid="input-file-upload"
          />
          <Button 
            variant="outline" 
            size="sm" 
            className={cn(
              "w-full text-xs font-mono transition-all",
              uploadStatus === 'success' && "border-green-500 text-green-400",
              uploadStatus === 'error' && "border-red-500 text-red-400"
            )}
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            data-testid="button-ingest-data"
          >
            {isUploading ? (
              <>
                <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                Subiendo...
              </>
            ) : uploadStatus === 'success' ? (
              <>
                <Check className="w-3 h-3 mr-1" />
                Listo
              </>
            ) : uploadStatus === 'error' ? (
              <>
                <X className="w-3 h-3 mr-1" />
                Error
              </>
            ) : (
              <>
                <Plus className="w-3 h-3 mr-1" />
                <Upload className="w-3 h-3 mr-1" />
                INGEST DATA
              </>
            )}
          </Button>
          {lastMessage && (
            <p className={cn(
              "text-[10px] text-center mt-1 font-mono",
              uploadStatus === 'success' && "text-cyan-400",
              uploadStatus === 'error' && "text-red-400",
              uploadStatus === 'idle' && "text-muted-foreground"
            )}>
              {lastMessage}
            </p>
          )}
          {!lastMessage && (
            <p className="text-[10px] text-muted-foreground text-center mt-1 opacity-50">
              Arrastra .txt o .md aquí
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
