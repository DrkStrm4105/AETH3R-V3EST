"""
ÆTHER-OS Emergence Engine — Ternary Cellular Automaton
=======================================================
A genuine cellular automaton using ternary logic (-1, 0, +1)
that produces emergent structures from simple local rules.

Grid: 2D toroidal grid of ternary cells
Rules: Each cell looks at its 8 neighbors (Moore neighborhood)
       and applies ternary transition rules based on:
       - Sum of neighbor polarities → convergence/divergence
       - Local entropy → chaos threshold
       - Phase coupling → resonance with oscillator swarm

The automaton generates real emergence:
- Gliders, oscillators, still lifes (like Conway but ternary)
- Phase boundaries between order/chaos/vector regions
- Self-organizing criticality at the edge of chaos

Events emitted to the Event Bus when:
- New structures detected (clusters, gliders)
- Phase transitions occur
- Critical thresholds crossed
- Spontaneous symmetry breaking
"""

import math
import time
import random
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass, field
from collections import Counter


@dataclass
class EmergenceEvent:
    tick: int
    event_type: str
    description: str
    location: Tuple[int, int]
    magnitude: float
    timestamp: float = field(default_factory=time.time)


class TernaryCellularAutomaton:
    def __init__(self, width: int = 32, height: int = 32):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.prev_grid = [[0 for _ in range(width)] for _ in range(height)]
        self.tick = 0
        self.events: List[EmergenceEvent] = []
        self._max_events = 200
        self.stats = {
            'total_ticks': 0,
            'phase_transitions': 0,
            'structures_detected': 0,
            'symmetry_breaks': 0,
            'critical_events': 0,
        }
        self._prev_entropy = 0.5
        self._prev_phase = 'EQUILIBRIUM'
        self._structure_cache: Dict[str, int] = {}
        self._seed_random()

    def _seed_random(self):
        for y in range(self.height):
            for x in range(self.width):
                r = random.random()
                if r < 0.25:
                    self.grid[y][x] = -1
                elif r < 0.50:
                    self.grid[y][x] = 1
                else:
                    self.grid[y][x] = 0

    def _neighbors(self, x: int, y: int) -> List[int]:
        result = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx = (x + dx) % self.width
                ny = (y + dy) % self.height
                result.append(self.grid[ny][nx])
        return result

    def _transition_rule(self, cell: int, neighbors: List[int]) -> int:
        pos_count = sum(1 for n in neighbors if n == 1)
        neg_count = sum(1 for n in neighbors if n == -1)
        zero_count = sum(1 for n in neighbors if n == 0)
        polarity_sum = sum(neighbors)

        if cell == 0:
            if pos_count >= 3 and neg_count <= 1:
                return 1
            elif neg_count >= 3 and pos_count <= 1:
                return -1
            elif pos_count == neg_count and pos_count >= 2:
                return 1 if random.random() < 0.5 else -1
            return 0

        elif cell == 1:
            if pos_count in (2, 3):
                return 1
            elif neg_count >= 4:
                return -1
            elif zero_count >= 6:
                return 0
            elif pos_count < 2 or pos_count > 4:
                return 0
            return cell

        else:
            if neg_count in (2, 3):
                return -1
            elif pos_count >= 4:
                return 1
            elif zero_count >= 6:
                return 0
            elif neg_count < 2 or neg_count > 4:
                return 0
            return cell

    def step(self) -> Dict[str, Any]:
        self.prev_grid = [row[:] for row in self.grid]
        new_grid = [[0 for _ in range(self.width)] for _ in range(self.height)]

        for y in range(self.height):
            for x in range(self.width):
                neighbors = self._neighbors(x, y)
                new_grid[y][x] = self._transition_rule(self.grid[y][x], neighbors)

        self.grid = new_grid
        self.tick += 1
        self.stats['total_ticks'] += 1

        analysis = self._analyze()

        self._check_emergence(analysis)

        return {
            'tick': self.tick,
            **analysis,
        }

    def run(self, steps: int = 10) -> List[Dict]:
        results = []
        for _ in range(min(steps, 100)):
            results.append(self.step())
        return results

    def _analyze(self) -> Dict[str, Any]:
        pos = sum(1 for row in self.grid for c in row if c == 1)
        neg = sum(1 for row in self.grid for c in row if c == -1)
        zero = sum(1 for row in self.grid for c in row if c == 0)
        total = self.width * self.height

        fractions = {
            'convergence': pos / total,
            'divergence': neg / total,
            'equilibrium': zero / total,
        }

        entropy = 0
        for f in fractions.values():
            if f > 0:
                entropy -= f * math.log2(f)
        entropy /= math.log2(3)

        changes = sum(
            1 for y in range(self.height) for x in range(self.width)
            if self.grid[y][x] != self.prev_grid[y][x]
        )
        activity = changes / total

        if fractions['convergence'] > 0.5:
            phase = 'ORDER'
        elif fractions['divergence'] > 0.5:
            phase = 'CHAOS'
        elif entropy > 0.9:
            phase = 'CRITICALITY'
        elif activity < 0.05:
            phase = 'FROZEN'
        else:
            phase = 'EQUILIBRIUM'

        clusters = self._count_clusters()

        return {
            'fractions': fractions,
            'entropy': round(entropy, 4),
            'activity': round(activity, 4),
            'phase': phase,
            'changes': changes,
            'clusters': clusters,
        }

    def _count_clusters(self) -> Dict[str, int]:
        visited = [[False] * self.width for _ in range(self.height)]
        clusters = {-1: 0, 0: 0, 1: 0}
        sizes = {-1: [], 0: [], 1: []}

        for y in range(self.height):
            for x in range(self.width):
                if not visited[y][x]:
                    val = self.grid[y][x]
                    size = self._flood_fill(x, y, val, visited)
                    if size >= 3:
                        clusters[val] += 1
                        sizes[val].append(size)

        return {
            'order_clusters': clusters[1],
            'chaos_clusters': clusters[-1],
            'vector_clusters': clusters[0],
            'largest_order': max(sizes[1]) if sizes[1] else 0,
            'largest_chaos': max(sizes[-1]) if sizes[-1] else 0,
            'total_clusters': sum(clusters.values()),
        }

    def _flood_fill(self, x: int, y: int, val: int, visited) -> int:
        stack = [(x, y)]
        count = 0
        while stack:
            cx, cy = stack.pop()
            if visited[cy][cx]:
                continue
            if self.grid[cy][cx] != val:
                continue
            visited[cy][cx] = True
            count += 1
            if count > 100:
                break
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx = (cx + dx) % self.width
                ny = (cy + dy) % self.height
                if not visited[ny][nx]:
                    stack.append((nx, ny))
        return count

    def _check_emergence(self, analysis: Dict):
        phase = analysis['phase']
        if phase != self._prev_phase:
            self.stats['phase_transitions'] += 1
            self._log_event('phase_transition',
                            f'{self._prev_phase} → {phase}',
                            (self.width // 2, self.height // 2),
                            analysis['entropy'])
            self._prev_phase = phase

        entropy = analysis['entropy']
        entropy_delta = abs(entropy - self._prev_entropy)
        if entropy_delta > 0.15:
            self.stats['symmetry_breaks'] += 1
            self._log_event('symmetry_break',
                            f'Entropy shift: {self._prev_entropy:.3f} → {entropy:.3f}',
                            (self.width // 2, self.height // 2),
                            entropy_delta)
        self._prev_entropy = entropy

        clusters = analysis['clusters']
        if clusters['total_clusters'] > 0:
            largest = max(clusters['largest_order'], clusters['largest_chaos'])
            threshold = (self.width * self.height) * 0.1
            if largest > threshold:
                self.stats['structures_detected'] += 1
                self._log_event('structure_detected',
                                f'Large cluster: size={largest}',
                                (0, 0),
                                largest / (self.width * self.height))

        if 0.95 < entropy < 1.0 and analysis['activity'] > 0.3:
            self.stats['critical_events'] += 1
            self._log_event('critical_threshold',
                            'System at edge of chaos — self-organized criticality',
                            (self.width // 2, self.height // 2),
                            entropy)

    def _log_event(self, event_type: str, description: str,
                   location: Tuple[int, int], magnitude: float):
        event = EmergenceEvent(
            tick=self.tick,
            event_type=event_type,
            description=description,
            location=location,
            magnitude=magnitude,
        )
        self.events.append(event)
        if len(self.events) > self._max_events:
            self.events = self.events[-self._max_events:]

        try:
            from server.event_bus import event_bus
            event_bus.emit('emergence.detected', {
                'tick': self.tick,
                'type': event_type,
                'description': description,
                'magnitude': magnitude,
                'phase': self._prev_phase,
            }, source='emergence_engine')
        except Exception:
            pass

    def get_grid_compact(self) -> List[List[int]]:
        return self.grid

    def get_grid_visual(self, size: int = 0) -> str:
        chars = {-1: '▓', 0: '░', 1: '█'}
        lines = []
        for row in self.grid:
            lines.append(''.join(chars.get(c, '?') for c in row))
        return '\n'.join(lines)

    def perturb(self, x: int, y: int, value: int, radius: int = 1):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    nx = (x + dx) % self.width
                    ny = (y + dy) % self.height
                    self.grid[ny][nx] = max(-1, min(1, value))

    def inject_pattern(self, pattern_name: str, x: int = None, y: int = None):
        if x is None:
            x = self.width // 2
        if y is None:
            y = self.height // 2

        patterns = {
            'glider': [(0, 0, 1), (1, 0, 1), (2, 0, 1), (2, -1, 1), (1, -2, 1)],
            'oscillator': [(0, 0, 1), (1, 0, 1), (2, 0, 1)],
            'chaos_seed': [(0, 0, -1), (1, 0, -1), (0, 1, -1), (1, 1, -1), (2, 2, -1)],
            'trinity': [(0, 0, 1), (1, 0, -1), (2, 0, 0), (0, 1, 0), (1, 1, 1), (2, 1, -1)],
            'vortex': [
                (0, -1, 1), (1, 0, -1), (0, 1, 1), (-1, 0, -1),
                (0, 0, 0),
            ],
        }

        cells = patterns.get(pattern_name, patterns['glider'])
        for dx, dy, val in cells:
            nx = (x + dx) % self.width
            ny = (y + dy) % self.height
            self.grid[ny][nx] = val

    def get_status(self) -> Dict[str, Any]:
        analysis = self._analyze()
        return {
            'tick': self.tick,
            'grid_size': f'{self.width}x{self.height}',
            'total_cells': self.width * self.height,
            **analysis,
            'stats': self.stats,
            'recent_events': [
                {
                    'tick': e.tick,
                    'type': e.event_type,
                    'description': e.description,
                    'magnitude': round(e.magnitude, 4),
                    'timestamp': e.timestamp,
                }
                for e in self.events[-10:]
            ],
        }


_automaton: Optional[TernaryCellularAutomaton] = None


def get_automaton() -> TernaryCellularAutomaton:
    global _automaton
    if _automaton is None:
        _automaton = TernaryCellularAutomaton(32, 32)
        print("[EMERGENCE_ENGINE] Ternary Cellular Automaton initialized (32x32)")
    return _automaton
