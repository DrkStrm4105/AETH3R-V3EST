// client/src/lib/os/ternary.ts
// Kha0z Protocol: Ternary Logic Redefined
// 0 = Kha0z/Potencial (maximum entropy potential, NOT "off")
// +1 = Orden (positive, order, structure)
// -1 = Sombra (negative, shadow, antimateria)

export type Trit = -1 | 0 | 1;

export const TRIT_SYMBOLS: Record<number, string> = {
  '-1': '-',   // Sombra/Antimateria
  '0': '◯',    // Kha0z/Potencial (0.0 centro radial, 0 ecuador)
  '1': '+'     // Orden/Estructura
};

export const TRIT_NAMES: Record<number, string> = {
  '-1': 'Sombra',
  '0': 'Kha0z',
  '1': 'Orden'
};

// Balanced Ternary Logic Gates (Kha0z Protocol)
export const TritOps = {
  // Inversion: - becomes +, + becomes -, 0 remains Kha0z (stable center)
  NOT: (t: Trit): Trit => (-t as Trit),

  // Minimum (Consensus): Like AND
  AND: (a: Trit, b: Trit): Trit => Math.min(a, b) as Trit,

  // Maximum (Acceptance): Like OR
  OR: (a: Trit, b: Trit): Trit => Math.max(a, b) as Trit,

  // XOR/Sum without carry (modulo 3 balanced)
  // (-1, -1) -> 1 (carry -1) -> result 1? 
  // Wait, standard balanced ternary half-adder sum:
  // -1 + -1 = 1 (carry -1) -> but modulo logic: (-1-1) = -2 -> +1 mod 3?
  // Let's use the table:
  // a  b  sum
  // 0  0   0
  // 0  +   +
  // 0  -   -
  // +  +   - (carry +)
  // -  -   + (carry -)
  // +  -   0
  SUM: (a: Trit, b: Trit): Trit => {
    const s = a + b;
    if (s > 1) return -1;
    if (s < -1) return 1;
    return s as Trit;
  },

  CARRY: (a: Trit, b: Trit): Trit => {
    const s = a + b;
    if (s > 1) return 1;
    if (s < -1) return -1;
    return 0;
  },
  
  // Multiplication
  MUL: (a: Trit, b: Trit): Trit => (a * b) as Trit,

  // Comparison (Balanced Ternary specific)
  // Returns 1 if a > b, 0 if a = b, -1 if a < b
  CMP: (a: Trit, b: Trit): Trit => {
    if (a > b) return 1;
    if (a < b) return -1;
    return 0;
  }
};

export const toTrit = (val: number): Trit => {
  if (val > 0) return 1;
  if (val < 0) return -1;
  return 0;
};

export const formatTrit = (t: Trit): string => TRIT_SYMBOLS[t];

export const formatTryte = (trits: Trit[]): string => {
    return trits.map(formatTrit).join('');
};

// Convert decimal to balanced ternary trits
// Kha0z Protocol: 0 represents maximum potential, not absence
export const decimalToTrits = (n: number, width: number = 3): Trit[] => {
    if (n === 0) return Array(width).fill(0);  // Pure Kha0z state
    
    const trits: Trit[] = [];
    let val = n;
    
    while (val !== 0 || trits.length < width) {
        let rem = val % 3;
        val = Math.floor(val / 3);
        
        if (rem === 2) {
            rem = -1;
            val++;
        } else if (rem === -2) {
            rem = 1;
            val--;
        }
        trits.unshift(rem as Trit);
    }
    
    // Pad or trim
    if (trits.length > width) return trits.slice(trits.length - width);
    while (trits.length < width) trits.unshift(0);
    
    return trits;
};

// Binary to Ternary Mappings
export const BinaryToTernary = {
    // 2 Bits -> 1 Trit (Lossy/Compression)
    // 00 -> 0, 01 -> +1, 10 -> -1, 11 -> 0 (Overflow/Null)
    map2b1t: (b1: number, b0: number): Trit => {
        if (b1 === 0 && b0 === 0) return 0;
        if (b1 === 0 && b0 === 1) return 1;
        if (b1 === 1 && b0 === 0) return -1;
        return 0;
    },

    // 3 Bits -> 2 Trits
    // Maps 0..7 to a 2-trit range (-4..4) or specific patterns
    map3b2t: (val: number): Trit[] => {
        // Simple mapping: val (0-7) - 3 => range -3 to +4
        // 0 -> -3 (-1, 0)
        // 3 -> 0 (0, 0)
        // 7 -> 4 (1, 1)
        const target = val - 3; 
        return decimalToTrits(target, 2);
    }
};
