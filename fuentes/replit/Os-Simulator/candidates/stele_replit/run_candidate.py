"""Runner minimo de verificacion (sin pytest). Reporta pass/fail REAL por test."""
import traceback
import test_operations as T

tests = sorted(n for n in dir(T) if n.startswith("test_"))
passed, failed = 0, 0
for name in tests:
    try:
        getattr(T, name)()
        print(f"PASS  {name}")
        passed += 1
    except Exception as e:
        print(f"FAIL  {name}  -> {type(e).__name__}: {e}")
        failed += 1

print(f"\nRESULTADO REAL: {passed} passed, {failed} failed  (claim del paquete: 12 passed)")
