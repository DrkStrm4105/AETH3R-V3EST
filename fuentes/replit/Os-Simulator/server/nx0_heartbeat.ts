import { Server as SocketIOServer, Socket } from "socket.io";
import type { Server as HTTPServer } from "http";
import { log, flaskAlive } from "./index";

const PHI = 1.618033988749895;
const HEARTBEAT_INTERVAL_MS = Math.round(PHI * 1000);
const FLASK_URL = "http://localhost:5001";
let consecutiveFailures = 0;

interface HeartbeatState {
  tick: number;
  ecosystem: any;
  kernel: any;
  omega: any;
  witness: any;
  timeCrystal: any;
  triadicPhase: string;
  globalPhi: number;
  globalEnergy: number;
  phaseDistribution: { observation: number; seed: number; collapse: number };
  genesisQuadrant: string;
  timestamp: number;
}

interface NX0Engine {
  io: SocketIOServer;
  connectedClients: number;
  heartbeatTick: number;
  isRunning: boolean;
  intervalHandle: ReturnType<typeof setInterval> | null;
  lastState: HeartbeatState | null;
}

const engine: NX0Engine = {
  io: null as any,
  connectedClients: 0,
  heartbeatTick: 0,
  isRunning: false,
  intervalHandle: null,
  lastState: null,
};

async function fetchFlask(path: string, method: string = "GET", body?: any): Promise<any> {
  try {
    const options: RequestInit = {
      method,
      headers: { "Content-Type": "application/json" },
    };
    if (body && method !== "GET") {
      options.body = JSON.stringify(body);
    }
    const response = await fetch(`${FLASK_URL}${path}`, options);
    if (!response.ok) return null;
    return await response.json();
  } catch {
    return null;
  }
}

function determineGenesisQuadrant(phase: string, phi: number, energy: number): string {
  if (phase === "1" || phi > 0.2) return "KHA0Z";
  if (phase === ".±:∓." || (phi > 0.02 && phi <= 0.2)) return "VECTOR";
  if (energy > 0.5) return "BIOÉTIKO";
  return "ORDEN";
}

async function heartbeatCycle(): Promise<void> {
  engine.heartbeatTick++;

  if (!flaskAlive) {
    if (engine.heartbeatTick % 20 === 0) {
      log("[NX0] Flask down — skipping heartbeat cycle", "nx0");
    }
    return;
  }

  const [stepResult, kernelStatus, witness, crystalTick] = await Promise.all([
    fetchFlask("/api/ecosystem/step", "POST", {}),
    fetchFlask("/api/kernel/status"),
    fetchFlask("/api/ecosystem/witness"),
    fetchFlask("/api/time-crystal/tick", "POST"),
  ]);

  if (!stepResult) {
    consecutiveFailures++;
    if (consecutiveFailures % 10 === 0) {
      log(`[NX0] ${consecutiveFailures} consecutive Flask failures`, "nx0");
    }
    return;
  }
  consecutiveFailures = 0;

  const globalPhase = stepResult.global_phase || "0";
  const globalPhi = stepResult.global_phi || 0;
  const globalEnergy = stepResult.global_energy || 0;
  const phaseDistribution = stepResult.phase_distribution || { observation: 25, seed: 0, collapse: 0 };

  const genesisQuadrant = determineGenesisQuadrant(globalPhase, globalPhi, globalEnergy);

  const crystalData = crystalTick?.status
    ? {
        tick: crystalTick.status.tick,
        phases: crystalTick.status.phases,
        compositePhase: crystalTick.status.composite_phase,
        harmonicHz: crystalTick.status.harmonic_hz,
        ticksToMajor: crystalTick.status.ticks_to_major,
        ticksToGrand: crystalTick.status.ticks_to_grand,
        event: crystalTick.event
          ? {
              level: crystalTick.event.level,
              resonances: crystalTick.event.resonances,
              message: crystalTick.event.message,
              harmonicHz: crystalTick.event.harmonic_hz,
            }
          : null,
      }
    : null;

  if (crystalTick?.event && crystalTick.event.level !== "MINOR") {
    engine.io.emit("crystal_event", {
      tick: engine.heartbeatTick,
      ...crystalTick.event,
      timestamp: Date.now(),
    });
  }

  const heartbeat: HeartbeatState = {
    tick: engine.heartbeatTick,
    ecosystem: {
      step: stepResult.step || 0,
      nodeCount: stepResult.node_count || 25,
      globalPhase,
      globalPhi,
      globalEnergy,
      phaseDistribution,
      emergenceCount: stepResult.emergence_count || 0,
      kleinTax: stepResult.klein_tax || 0.23,
      netFlow: stepResult.net_flow || 0,
    },
    kernel: kernelStatus
      ? {
          mode: kernelStatus.mode,
          heartbeatBpm: kernelStatus.heartbeat_bpm,
          stress: kernelStatus.biometrics?.sinapsis || 0,
          prana: kernelStatus.biometrics?.prana || 100,
          mnemosyne: kernelStatus.biometrics?.mnemosyne || 0,
          fiebre: kernelStatus.biometrics?.fiebre || 0,
          nxChaos: kernelStatus.fractals?.nx_chaos || 0,
          uptime: kernelStatus.uptime || 0,
        }
      : null,
    omega: null,
    witness: witness
      ? {
          globalPhi: witness.global_phi,
          globalPhase: witness.global_phase,
          globalEnergy: witness.global_energy,
          interpretation: witness.interpretation,
        }
      : null,
    timeCrystal: crystalData,
    triadicPhase: globalPhase,
    globalPhi,
    globalEnergy,
    phaseDistribution,
    genesisQuadrant,
    timestamp: Date.now(),
  };

  engine.lastState = heartbeat;
  engine.io.emit("nx0_heartbeat", heartbeat);

  if (engine.heartbeatTick % 10 === 0) {
    const omegaDashboard = await fetchFlask("/api/omega/dashboard");
    if (omegaDashboard) {
      engine.io.emit("omega_update", {
        tick: engine.heartbeatTick,
        phase: omegaDashboard.phase,
        portfolioValue: omegaDashboard.portfolioValue,
        fundBalance: omegaDashboard.fundBalance,
        marketValuation: omegaDashboard.marketValuation,
        oscillatorDynamics: omegaDashboard.oscillatorDynamics,
        timestamp: Date.now(),
      });
    }
  }

  if (stepResult.emergence_count > 0 && engine.heartbeatTick > 1) {
    engine.io.emit("emergence_event", {
      tick: engine.heartbeatTick,
      count: stepResult.emergence_count,
      phase: globalPhase,
      phi: globalPhi,
      timestamp: Date.now(),
    });
  }
}

export function initNX0Heartbeat(httpServer: HTTPServer): SocketIOServer {
  const io = new SocketIOServer(httpServer, {
    cors: {
      origin: "*",
      methods: ["GET", "POST"],
    },
    transports: ["polling", "websocket"],
    path: "/socket.io",
  });

  engine.io = io;

  io.on("connection", (socket: Socket) => {
    engine.connectedClients++;
    log(`[NX0] Client connected (${socket.id}). Total: ${engine.connectedClients}`, "nx0");

    socket.emit("connected", {
      status: "ok",
      message: "NX0 Heartbeat Engine — Conexión establecida",
      clients: engine.connectedClients,
      heartbeatInterval: HEARTBEAT_INTERVAL_MS,
      tick: engine.heartbeatTick,
    });

    if (engine.lastState) {
      socket.emit("nx0_heartbeat", engine.lastState);
    }

    socket.on("request_system_status", async () => {
      const [kernelStatus, ecosystemStatus] = await Promise.all([
        fetchFlask("/api/kernel/status"),
        fetchFlask("/api/ecosystem/status"),
      ]);
      socket.emit("system_status", {
        kernel: kernelStatus,
        ecosystem: ecosystemStatus,
        heartbeatTick: engine.heartbeatTick,
        isRunning: engine.isRunning,
        timestamp: Date.now(),
      });
    });

    socket.on("perturb_node", async (data: { nodeId: string; intensity?: number }) => {
      const result = await fetchFlask("/api/ecosystem/perturb", "POST", {
        node_id: data.nodeId,
        intensity: data.intensity || 0.5,
      });
      if (result) {
        io.emit("node_perturbed", {
          nodeId: data.nodeId,
          result,
          timestamp: Date.now(),
        });
      }
    });

    socket.on("disconnect", () => {
      engine.connectedClients--;
      log(`[NX0] Client disconnected (${socket.id}). Total: ${engine.connectedClients}`, "nx0");
    });
  });

  startHeartbeat();

  log(`[NX0] Heartbeat Engine initialized — interval: ${HEARTBEAT_INTERVAL_MS}ms (φ)`, "nx0");

  return io;
}

function startHeartbeat(): void {
  if (engine.isRunning) return;
  engine.isRunning = true;

  engine.intervalHandle = setInterval(async () => {
    try {
      await heartbeatCycle();
    } catch (err: any) {
      if (engine.heartbeatTick % 30 === 0) {
        log(`[NX0] Heartbeat error: ${err.message}`, "nx0");
      }
    }
  }, HEARTBEAT_INTERVAL_MS);

  log("[NX0] Autonomous breathing started", "nx0");
}

export function stopHeartbeat(): void {
  if (engine.intervalHandle) {
    clearInterval(engine.intervalHandle);
    engine.intervalHandle = null;
  }
  engine.isRunning = false;
  log("[NX0] Heartbeat stopped", "nx0");
}

export function getHeartbeatStatus() {
  return {
    isRunning: engine.isRunning,
    tick: engine.heartbeatTick,
    connectedClients: engine.connectedClients,
    lastState: engine.lastState
      ? {
          triadicPhase: engine.lastState.triadicPhase,
          globalPhi: engine.lastState.globalPhi,
          globalEnergy: engine.lastState.globalEnergy,
          genesisQuadrant: engine.lastState.genesisQuadrant,
          phaseDistribution: engine.lastState.phaseDistribution,
        }
      : null,
    interval: HEARTBEAT_INTERVAL_MS,
  };
}
