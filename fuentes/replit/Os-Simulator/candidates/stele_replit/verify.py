"""Verificacion forense del candidato: net_gain real sparse/dense + tabla calculada.
No acepta el claim del paquete; mide."""
from operations import generate_table, net_gain, traductor_2b3b

# bug hallado en code review: input vacio rompia (ZeroDivisionError). Verificamos fix.
assert traductor_2b3b([]) == [], "roundtrip de [] debe dar []"
print("== empty roundtrip OK (fix ZeroDivisionError verificado) ==\n")


def make(n, density):
    data = [0] * n
    k = int(n * density)
    for i in range(k):
        data[i] = 1 if i % 2 == 0 else -1
    return data


print("== generate_table() calculada (sin '...') ==")
for row in generate_table():
    print(" ", row)

print("\n== net_gain: sparse(5%) vs dense(50%) por tamano ==")
print(f"{'n':>6} | {'sparse_net':>10} | {'dense_net':>10}")
for n in [4, 8, 16, 64, 256, 1000]:
    s = net_gain(make(n, 0.05))
    d = net_gain(make(n, 0.50))
    print(f"{n:>6} | {s:>10} | {d:>10}")

print("\nLectura honesta:")
print(" - net_gain < 0  => el adaptive PIERDE frente a binary (header 5B + byte de modo).")
print(" - dense: net_gain = -5 SIEMPRE (usa modo binario + 5B overhead; nunca empaqueta).")
print(" - sparse: solo gana a partir de ~n>=8; en n pequeno tambien pierde.")
print(" - El 'net_gain = compression_ratio' del paquete es ENGANOSO: para los")
print("   propios datos de test ([0,1,-1,0], dense) net_gain es NEGATIVO.")
