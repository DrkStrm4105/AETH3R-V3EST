import { useState, useRef, useEffect } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Bot, Send, Loader2, Sparkles } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export function QuantumChatbot() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Hola, soy el asistente cuántico de SistemaGPT. Puedo responder preguntas sobre computación cuántica, sistemas operativos, el Protocolo Kha0z, lógica ternaria y más. ¿En qué puedo ayudarte?"
    }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTop = scrollContainerRef.current.scrollHeight;
    }
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput("");
    
    const newUserMessage: Message = { role: "user", content: userMessage };
    const updatedHistory = [...messages, newUserMessage];
    setMessages(updatedHistory);
    setIsLoading(true);

    try {
      const response = await fetch("/api/quantum-chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage, history: messages })
      });

      if (!response.ok) throw new Error("Chat failed");

      const reader = response.body?.getReader();
      if (!reader) throw new Error("No reader");

      const decoder = new TextDecoder();
      let assistantMessage = "";

      setMessages(prev => [...prev, { role: "assistant", content: "" }]);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split("\n");
        
        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.content) {
                assistantMessage += data.content;
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = {
                    role: "assistant",
                    content: assistantMessage
                  };
                  return newMessages;
                });
              }
            } catch {}
          }
        }
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages(prev => [...prev, { 
        role: "assistant", 
        content: "Error de conexión. Intenta de nuevo." 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button
          variant="outline"
          size="sm"
          className="h-6 text-[9px] font-mono gap-0.5 px-1.5 text-purple-400 border-purple-400/30 hover:bg-purple-400/10"
          data-testid="button-quantum-chat"
        >
          <Bot className="w-2.5 h-2.5" />
          AI
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl h-[70vh] bg-background/95 backdrop-blur border-purple-500/20 flex flex-col p-0">
        <DialogHeader className="p-4 pb-2 border-b border-purple-500/20">
          <DialogTitle className="font-mono text-purple-400 flex items-center gap-2">
            <Sparkles className="w-5 h-5" />
            Quantum Chatbot - Asistente IA
          </DialogTitle>
        </DialogHeader>
        
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-4" ref={scrollContainerRef}>
            {messages.map((msg, i) => (
              <div
                key={i}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[80%] p-3 rounded-lg text-sm font-mono ${
                    msg.role === "user"
                      ? "bg-primary/20 text-primary border border-primary/30"
                      : "bg-purple-500/10 text-purple-200 border border-purple-500/30"
                  }`}
                >
                  {msg.role === "assistant" && (
                    <div className="flex items-center gap-1 mb-1 text-[10px] text-purple-400/70">
                      <Bot className="w-3 h-3" />
                      QUANTUM AI
                    </div>
                  )}
                  <div className="whitespace-pre-wrap">{msg.content}</div>
                </div>
              </div>
            ))}
            {isLoading && messages[messages.length - 1]?.role === "user" && (
              <div className="flex justify-start">
                <div className="bg-purple-500/10 p-3 rounded-lg border border-purple-500/30">
                  <Loader2 className="w-4 h-4 animate-spin text-purple-400" />
                </div>
              </div>
            )}
          </div>
        </ScrollArea>

        <div className="p-4 pt-2 border-t border-purple-500/20">
          <div className="flex gap-2">
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Pregunta sobre computación cuántica, SO, Kha0z..."
              className="flex-1 font-mono text-sm bg-background/50 border-purple-500/30 focus:border-purple-500"
              disabled={isLoading}
              data-testid="input-quantum-chat"
            />
            <Button
              onClick={sendMessage}
              disabled={!input.trim() || isLoading}
              className="bg-purple-500/20 hover:bg-purple-500/30 text-purple-400 border border-purple-500/30"
              data-testid="button-send-chat"
            >
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </Button>
          </div>
          <div className="mt-2 text-[10px] text-muted-foreground font-mono text-center">
            Pregunta sobre: Qubits, Superposición, Entrelazamiento, Algoritmos Cuánticos, Kha0z, Æth3R-OS, GENESIS...
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
