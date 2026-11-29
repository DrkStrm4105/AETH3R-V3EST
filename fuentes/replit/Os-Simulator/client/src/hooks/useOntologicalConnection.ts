import { useCallback, useMemo } from 'react';
import { 
  ComponentId, 
  ONTOLOGICAL_GRAPH, 
  getConnections, 
  isConnected,
  getConnectionStrength,
  OntologicalNode
} from '@/lib/OmegaPoint';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

export interface ConnectionState {
  node: OntologicalNode;
  connections: OntologicalNode[];
  isOmegaPoint: boolean;
  activeConnections: ComponentId[];
  connectionStrengths: Map<ComponentId, number>;
}

export function useOntologicalConnection(componentId: ComponentId): ConnectionState {
  const { theme } = useEntropyTheme();
  
  const node = useMemo(() => ONTOLOGICAL_GRAPH[componentId], [componentId]);
  
  const connections = useMemo(() => getConnections(componentId), [componentId]);
  
  const connectionStrengths = useMemo(() => {
    const strengths = new Map<ComponentId, number>();
    node?.connections.forEach(connId => {
      const strength = getConnectionStrength(componentId, connId);
      const entropyMod = 1 + (theme.entropy / 100) * 0.3;
      strengths.set(connId, strength * entropyMod);
    });
    return strengths;
  }, [componentId, node, theme.entropy]);

  const activeConnections = useMemo(() => {
    return connections
      .filter(conn => connectionStrengths.get(conn.id)! > 0.5)
      .map(conn => conn.id);
  }, [connections, connectionStrengths]);

  return {
    node: node!,
    connections,
    isOmegaPoint: node?.isOmegaPoint ?? false,
    activeConnections,
    connectionStrengths
  };
}

export function useConnectionBetween(a: ComponentId, b: ComponentId) {
  const connected = useMemo(() => isConnected(a, b), [a, b]);
  const strength = useMemo(() => getConnectionStrength(a, b), [a, b]);
  
  return { connected, strength };
}
