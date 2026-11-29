/** Display convention, not a new field operation or measured topology.
 * Balanced representatives of odd residues occupy [-1,1]^3.
 * Characteristic two can choose {0,+1} or {0,-1} independently per axis.
 */
export type Vec3 = [number, number, number];

function finiteTriple(v: readonly number[]): asserts v is readonly [number, number, number] {
  if (v.length !== 3 || !v.every(Number.isFinite)) {
    throw new RangeError("Se requieren tres coordenadas finitas.");
  }
}

export function residueLift(state: readonly number[], p: number, b2Orientation: readonly number[] = [1, 1, 1]): Vec3 {
  if (!Number.isInteger(p) || p < 2 || (p !== 2 && p % 2 === 0)) {
    throw new RangeError("Esta representación admite B2 y bases impares.");
  }
  finiteTriple(state);
  if (!state.every(a => Number.isInteger(a) && a >= 0 && a < p)) {
    throw new RangeError("Las coordenadas deben ser residuos enteros entre 0 y p−1.");
  }
  const m = Math.floor(p / 2);
  if (p === 2) {
    finiteTriple(b2Orientation);
    if (!b2Orientation.every(a => a === -1 || a === 1)) {
      throw new RangeError("La orientación B2 debe ser −1 o +1 por eje.");
    }
    return state.map((a, i) => a === 0 ? 0 : b2Orientation[i]) as Vec3;
  }
  return state.map(a => a <= m ? a : a - p) as Vec3;
}

/** Radial homeomorphism of the chosen real cube to the real unit ball.
 * ||f(u)||₂ = ||u||∞. This does not preserve Euclidean lengths or volume.
 */
export function cubeToBall(u: readonly number[]): Vec3 {
  finiteTriple(u);
  const radius = Math.max(...u.map(Math.abs));
  if (radius > 1) throw new RangeError("Coordenadas fuera del cubo unitario.");
  const norm = Math.hypot(...u);
  if (norm === 0) return [0, 0, 0];
  return u.map(a => a * radius / norm) as Vec3;
}

/** Inverse on the real ball, useful for checking that interior points survive. */
export function ballToCube(y: readonly number[]): Vec3 {
  finiteTriple(y);
  const radius = Math.hypot(...y);
  if (radius > 1 + 1e-12) throw new RangeError("Coordenadas fuera de la bola unitaria.");
  const max = Math.max(...y.map(Math.abs));
  if (max === 0) return [0, 0, 0];
  return y.map(a => a * radius / max) as Vec3;
}

export function residueToBall(state: readonly number[], p: number, b2Orientation: readonly number[] = [1, 1, 1]): Vec3 {
  const lift = residueLift(state, p, b2Orientation);
  const m = Math.floor(p / 2);
  return cubeToBall(lift.map(a => a / m));
}

/** theta: polar angle from +z; phi: azimuth from +x toward +y; radians.
 * Angles at zero are undefined. Azimuth is also undefined on the polar axis.
 */
export function toSpherical(point: readonly number[]) {
  finiteTriple(point);
  const radius = Math.hypot(...point);
  if (radius === 0) return { radius: 0, theta: null, phi: null };
  return {
    radius,
    theta: Math.acos(Math.max(-1, Math.min(1, point[2] / radius))),
    phi: point[0] === 0 && point[1] === 0 ? null : Math.atan2(point[1], point[0]),
  };
}
