import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";

interface SwarmParticle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  role: "leader" | "follower" | "scout";
  energy: number;
}

interface SentientSwarmUIProps {
  width?: number;
  height?: number;
  particleCount?: number;
}

export function SentientSwarmUI({ width = 300, height = 200, particleCount = 30 }: SentientSwarmUIProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const [mousePos, setMousePos] = useState<{ x: number; y: number } | null>(null);
  const [swarmMood, setSwarmMood] = useState<"calm" | "curious" | "excited" | "alarmed">("calm");
  const particlesRef = useRef<SwarmParticle[]>([]);

  const { data: kernelStatus } = useQuery({
    queryKey: ["swarm-kernel"],
    queryFn: () => fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 3000,
  });

  useEffect(() => {
    const particles: SwarmParticle[] = [];
    for (let i = 0; i < particleCount; i++) {
      particles.push({
        id: i,
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 2,
        vy: (Math.random() - 0.5) * 2,
        role: i === 0 ? "leader" : i < 5 ? "scout" : "follower",
        energy: 0.5 + Math.random() * 0.5,
      });
    }
    particlesRef.current = particles;
  }, [width, height, particleCount]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    
    canvas.width = width;
    canvas.height = height;

    const moodColors = {
      calm: { primary: "#00ff88", secondary: "#008844", glow: "rgba(0,255,136,0.3)" },
      curious: { primary: "#00ffff", secondary: "#0088ff", glow: "rgba(0,255,255,0.3)" },
      excited: { primary: "#ffff00", secondary: "#ff8800", glow: "rgba(255,255,0,0.3)" },
      alarmed: { primary: "#ff0044", secondary: "#880022", glow: "rgba(255,0,68,0.3)" },
    };

    const animate = () => {
      ctx.fillStyle = "rgba(0, 0, 0, 0.15)";
      ctx.fillRect(0, 0, width, height);
      
      const particles = particlesRef.current;
      const colors = moodColors[swarmMood];
      
      const centerX = particles.reduce((acc, p) => acc + p.x, 0) / particles.length;
      const centerY = particles.reduce((acc, p) => acc + p.y, 0) / particles.length;
      
      particles.forEach((p, i) => {
        let targetX = centerX;
        let targetY = centerY;
        
        if (mousePos && swarmMood !== "alarmed") {
          const distToMouse = Math.hypot(p.x - mousePos.x, p.y - mousePos.y);
          if (distToMouse < 100) {
            targetX = mousePos.x;
            targetY = mousePos.y;
          }
        }
        
        if (mousePos && swarmMood === "alarmed") {
          const distToMouse = Math.hypot(p.x - mousePos.x, p.y - mousePos.y);
          if (distToMouse < 80) {
            targetX = p.x + (p.x - mousePos.x) * 2;
            targetY = p.y + (p.y - mousePos.y) * 2;
          }
        }
        
        particles.forEach((other, j) => {
          if (i === j) return;
          const dist = Math.hypot(p.x - other.x, p.y - other.y);
          if (dist < 20 && dist > 0) {
            p.vx += (p.x - other.x) / dist * 0.5;
            p.vy += (p.y - other.y) / dist * 0.5;
          }
          if (dist < 50 && dist > 20) {
            p.vx += (other.vx - p.vx) * 0.05;
            p.vy += (other.vy - p.vy) * 0.05;
          }
        });
        
        const cohesionStrength = p.role === "leader" ? 0.005 : p.role === "scout" ? 0.01 : 0.02;
        p.vx += (targetX - p.x) * cohesionStrength;
        p.vy += (targetY - p.y) * cohesionStrength;
        
        const speed = Math.hypot(p.vx, p.vy);
        const maxSpeed = p.role === "scout" ? 3 : 2;
        if (speed > maxSpeed) {
          p.vx = (p.vx / speed) * maxSpeed;
          p.vy = (p.vy / speed) * maxSpeed;
        }
        
        p.x += p.vx;
        p.y += p.vy;
        
        if (p.x < 10) { p.x = 10; p.vx *= -0.5; }
        if (p.x > width - 10) { p.x = width - 10; p.vx *= -0.5; }
        if (p.y < 10) { p.y = 10; p.vy *= -0.5; }
        if (p.y > height - 10) { p.y = height - 10; p.vy *= -0.5; }
        
        particles.forEach((other, j) => {
          if (j <= i) return;
          const dist = Math.hypot(p.x - other.x, p.y - other.y);
          if (dist < 40) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(other.x, other.y);
            ctx.strokeStyle = `rgba(${colors.primary.replace('#', '').match(/.{2}/g)?.map(h => parseInt(h, 16)).join(',')}, ${(40 - dist) / 40 * 0.3})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        });
        
        const size = p.role === "leader" ? 6 : p.role === "scout" ? 4 : 3;
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, size + 5, 0, Math.PI * 2);
        ctx.fillStyle = colors.glow;
        ctx.fill();
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, size, 0, Math.PI * 2);
        ctx.fillStyle = p.role === "leader" ? "#ffffff" : p.role === "scout" ? colors.primary : colors.secondary;
        ctx.fill();
      });
      
      animationRef.current = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [width, height, mousePos, swarmMood]);

  useEffect(() => {
    if (kernelStatus?.chaos > 0.7) {
      setSwarmMood("alarmed");
    } else if (kernelStatus?.energy > 0.7) {
      setSwarmMood("excited");
    } else if (mousePos) {
      setSwarmMood("curious");
    } else {
      setSwarmMood("calm");
    }
  }, [kernelStatus, mousePos]);

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setMousePos({
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
    });
  };

  const handleMouseLeave = () => {
    setMousePos(null);
  };

  const moodLabels = {
    calm: { text: "CALM", color: "text-green-400" },
    curious: { text: "CURIOUS", color: "text-cyan-400" },
    excited: { text: "EXCITED", color: "text-yellow-400" },
    alarmed: { text: "ALARMED", color: "text-red-400" },
  };

  return (
    <motion.div 
      className="bg-gray-900/80 rounded-lg border border-cyan-800/50 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="sentient-swarm-ui"
    >
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm text-cyan-400 font-mono">SENTIENT SWARM UI</span>
        <span className={`text-xs ${moodLabels[swarmMood].color}`}>
          ● {moodLabels[swarmMood].text}
        </span>
      </div>
      
      <canvas
        ref={canvasRef}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        className="w-full rounded bg-black/50 cursor-crosshair"
        style={{ minHeight: `${height}px` }}
      />
      
      <div className="mt-2 text-xs text-gray-500 text-center">
        Interact with the swarm consciousness
      </div>
    </motion.div>
  );
}
