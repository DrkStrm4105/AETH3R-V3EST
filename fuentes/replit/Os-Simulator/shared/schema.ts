import { sql } from "drizzle-orm";
import { pgTable, text, varchar, serial, integer, timestamp } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

export const users = pgTable("users", {
  id: varchar("id").primaryKey().default(sql`gen_random_uuid()`),
  username: text("username").notNull().unique(),
  password: text("password").notNull(),
});

export const insertUserSchema = createInsertSchema(users).pick({
  username: true,
  password: true,
});

export type InsertUser = z.infer<typeof insertUserSchema>;
export type User = typeof users.$inferSelect;

export const conversations = pgTable("conversations", {
  id: serial("id").primaryKey(),
  title: text("title").notNull(),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const messages = pgTable("messages", {
  id: serial("id").primaryKey(),
  conversationId: integer("conversation_id").notNull().references(() => conversations.id, { onDelete: "cascade" }),
  role: text("role").notNull(),
  content: text("content").notNull(),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const insertConversationSchema = createInsertSchema(conversations).omit({
  id: true,
  createdAt: true,
});

export const insertMessageSchema = createInsertSchema(messages).omit({
  id: true,
  createdAt: true,
});

export type Conversation = typeof conversations.$inferSelect;
export type InsertConversation = z.infer<typeof insertConversationSchema>;
export type Message = typeof messages.$inferSelect;
export type InsertMessage = z.infer<typeof insertMessageSchema>;

export const quantumAlgorithms = pgTable("quantum_algorithms", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  description: text("description").notNull(),
  category: text("category").notNull(),
  complexity: text("complexity").notNull(),
  qubits: integer("qubits").notNull(),
  code: text("code").notNull(),
  author: text("author").notNull(),
  downloads: integer("downloads").default(0).notNull(),
  rating: integer("rating").default(0).notNull(),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const insertQuantumAlgorithmSchema = createInsertSchema(quantumAlgorithms).omit({
  id: true,
  downloads: true,
  rating: true,
  createdAt: true,
});

export type QuantumAlgorithm = typeof quantumAlgorithms.$inferSelect;
export type InsertQuantumAlgorithm = z.infer<typeof insertQuantumAlgorithmSchema>;

export const ecosystemSnapshots = pgTable("ecosystem_snapshots", {
  id: serial("id").primaryKey(),
  tick: integer("tick").notNull(),
  globalPhi: text("global_phi").notNull(),
  globalEnergy: text("global_energy").notNull(),
  triadicPhase: text("triadic_phase").notNull(),
  oscillatorData: text("oscillator_data").notNull(),
  resonanceMatrix: text("resonance_matrix").notNull(),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const crystalTicks = pgTable("crystal_ticks", {
  id: serial("id").primaryKey(),
  tick: integer("tick").notNull(),
  phaseMind: text("phase_mind").notNull(),
  phaseEarth: text("phase_earth").notNull(),
  phaseSpirit: text("phase_spirit").notNull(),
  phaseMaster: text("phase_master").notNull(),
  compositePhase: text("composite_phase").notNull(),
  harmonicHz: text("harmonic_hz").notNull(),
  eventLevel: text("event_level"),
  eventMessage: text("event_message"),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const datakaiEvents = pgTable("datakai_events", {
  id: serial("id").primaryKey(),
  requestPath: text("request_path").notNull(),
  requestMethod: text("request_method").notNull(),
  pipelineStage: text("pipeline_stage").notNull(),
  action: text("action").notNull(),
  riskScore: text("risk_score").notNull(),
  contractId: text("contract_id"),
  metadata: text("metadata"),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const kernelStateLog = pgTable("kernel_state_log", {
  id: serial("id").primaryKey(),
  tick: integer("tick").notNull(),
  entropy: text("entropy").notNull(),
  phase: text("phase").notNull(),
  busState: text("bus_state").notNull(),
  processCount: integer("process_count").notNull().default(0),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const emergenceEvents = pgTable("emergence_events", {
  id: serial("id").primaryKey(),
  tick: integer("tick").notNull(),
  eventType: text("event_type").notNull(),
  source: text("source").notNull(),
  description: text("description").notNull(),
  phi: text("phi").notNull(),
  energy: text("energy").notNull(),
  metadata: text("metadata"),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const systemAuthTokens = pgTable("system_auth_tokens", {
  id: serial("id").primaryKey(),
  token: text("token").notNull().unique(),
  label: text("label").notNull(),
  permissions: text("permissions").notNull().default("read"),
  active: integer("active").notNull().default(1),
  createdAt: timestamp("created_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const selfNetworkPeers = pgTable("self_network_peers", {
  id: serial("id").primaryKey(),
  nodeId: text("node_id").notNull().unique(),
  name: text("name").notNull(),
  resonance: text("resonance").notNull(),
  capabilities: text("capabilities").notNull(),
  energy: text("energy").notNull(),
  encounterState: text("encounter_state").notNull().default("seed"),
  birthTime: text("birth_time").notNull(),
  messageCount: integer("message_count").notNull().default(0),
  isLocal: integer("is_local").notNull().default(0),
  updatedAt: timestamp("updated_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const selfTrustVectors = pgTable("self_trust_vectors", {
  id: serial("id").primaryKey(),
  peerNodeId: text("peer_node_id").notNull().unique(),
  cooperation: text("cooperation").notNull(),
  predictability: text("predictability").notNull(),
  capability: text("capability").notNull(),
  energySynergy: text("energy_synergy").notNull(),
  updatedAt: timestamp("updated_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});

export const selfEthicalContracts = pgTable("self_ethical_contracts", {
  id: serial("id").primaryKey(),
  contractId: text("contract_id").notNull().unique(),
  party1: text("party1").notNull(),
  party2: text("party2").notNull(),
  allowedDomains: text("allowed_domains").notNull(),
  createdAtTs: text("created_at_ts").notNull(),
  expiresAtTs: text("expires_at_ts").notNull(),
  active: integer("active").notNull().default(1),
  violations: integer("violations").notNull().default(0),
  savedAt: timestamp("saved_at").default(sql`CURRENT_TIMESTAMP`).notNull(),
});
