import struct

def validate_trits(trits):
    if any(x not in (-1, 0, 1) for x in trits):
        raise ValueError("Trits fuera de {-1,0,1}")

def trits_to_packed(trits):
    packed = bytearray()
    i = 0
    while i < len(trits):
        val = 0
        place = 1
        for _ in range(5):
            if i < len(trits):
                val += (trits[i] + 1) * place
                place *= 3
                i += 1
        packed.append(val)
    return bytes(packed)

def packed_to_trits(data, num_trits):
    trits = []
    for b in data:
        for _ in range(5):
            if len(trits) >= num_trits:
                return trits
            trits.append((b % 3) - 1)
            b //= 3
    return trits

def adaptive_2b3b_encode(data):
    validate_trits(data)
    if not data:
        # FIX (revision): la version as_received lanzaba ZeroDivisionError con
        # input vacio. Emitimos un blob valido (modo 0, num_trits=0) que decodifica
        # simetricamente a [] (decode ya manejaba el caso < 5 bytes).
        return b'\x00' + struct.pack("<I", 0)
    changes = sum(1 for x in data if x != 0)
    density = changes / len(data)
    num_trits = len(data)
    header = struct.pack("<I", num_trits)
    if density <= 0.10:
        packed = trits_to_packed(data)
        return b'\x01' + header + packed
    else:
        payload = bytes([x + 1 for x in data])
        return b'\x00' + header + payload

def adaptive_2b3b_decode(blob):
    if not blob or len(blob) < 5:
        return []
    mode = blob[0]
    payload = blob[1:]
    num_trits = struct.unpack("<I", payload[:4])[0]
    data = payload[4:]
    if mode == 0:
        return [x - 1 for x in data[:num_trits]]
    elif mode == 1:
        return packed_to_trits(data, num_trits)
    else:
        raise ValueError("Modo desconocido")

def binary_baseline_encode(data):
    validate_trits(data)
    return bytes([x + 1 for x in data])

def binary_baseline_decode(payload):
    return [x - 1 for x in payload]

def traductor_2b3b(data):
    return adaptive_2b3b_decode(adaptive_2b3b_encode(data))

def sparse_updates(base, delta):
    # FIX (vs as_received): en el sustrato ternario 0 es el elemento NEUTRO, asi
    # que un delta de 0 (o None) significa "sin cambio". La version recibida
    # trataba 0 como sobrescritura -> rompia test_2_sparse (esperaba [0,-1,2]).
    # LIMITACION HONESTA: por esta via NO se puede escribir un 0 explicito; para
    # forzar un 0 haria falta un centinela aparte.
    return [b if (d is None or d == 0) else d for b, d in zip(base, delta)]

def rollback(history, index):
    return history[index] if 0 <= index < len(history) else None

def crdt_deltas_merge(deltas):
    # DEMO LIMITADA: G-Set grow-only. NO es un CRDT general: sin tombstones, sin
    # remove, sin causalidad/version vectors; ignora 0 y colapsa duplicados. Sirve
    # para union idempotente de valores no-cero, nada mas.
    s = set()
    for d in deltas:
        s.update([x for x in d if x != 0])
    return list(s)

def synchronization_masks(masks):
    # DEMO LIMITADA: merge last-write-wins con bandera de conflicto. NO valida que
    # los valores sean trits {-1,0,1} (los tests usan 2); 0 = "sin opinion". El
    # orden de los masks decide quien gana; no hay resolucion semantica real.
    result = [0] * len(masks[0])
    conflict = False
    for m in masks:
        for i, v in enumerate(m):
            if v != 0:
                if result[i] != 0 and result[i] != v:
                    conflict = True
                result[i] = v
    return result, conflict

def incremental_computation(base, delta):
    return [b + d if d != 0 else b for b, d in zip(base, delta)]

def conversion_cost(data):
    encoded = adaptive_2b3b_encode(data)
    return len(encoded) / len(data) if data else 0

def semantic_loss(original, noisy):
    if len(original) != len(noisy):
        return 1.0
    return sum(1 for a, b in zip(original, noisy) if a != b) / len(original)

def net_gain(data):
    binary = len(binary_baseline_encode(data))
    adaptive = len(adaptive_2b3b_encode(data))
    return binary - adaptive  # ganancia neta real

def generate_table():
    """Tabla REALMENTE calculada (sin '...'): devuelve lista de dicts con metricas
    medidas, no impresiones placeholder."""
    casos = {
        "tiny_4":   [0, 1, -1, 0],
        "sparse_8": [0, 0, 0, 1, 0, 0, 0, 0],
        "dense_8":  [1, -1, 1, -1, 1, -1, 1, -1],
    }
    filas = []
    for nombre, data in casos.items():
        enc = adaptive_2b3b_encode(data)
        filas.append({
            "caso": nombre,
            "n_trits": len(data),
            "modo": "packed_3b" if enc[0] == 1 else "binary_2b",
            "bytes_binary": len(binary_baseline_encode(data)),
            "bytes_adaptive": len(enc),
            "net_gain": net_gain(data),
            "roundtrip_ok": traductor_2b3b(data) == data,
        })
    return filas
