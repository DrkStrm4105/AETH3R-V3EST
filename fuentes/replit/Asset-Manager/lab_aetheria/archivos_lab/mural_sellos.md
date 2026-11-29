<!-- sello:S-Antipodal-01 -->
## S-Antipodal-01 | tinta firme

**Enunciado:** |Atlas(F_p^N, M_off, firma enriquecida 4 cámaras)| = (p^N+1)/2

**Ámbito:** Operadores (operators): ['M_off'], Bases: [11, 13], N=3, Resolución (resolution): firma enriquecida 4 cámaras lineales, Observador (observer): origen (0,0,0) como singleton verificado

**Seed:** antipodal-B11-B13-deterministico

**Falsador preregistrado:** conteo de clases ≠ (p^N+1)/2 en cualquier base

**Falsador disparado:** No (estado del registro original; alcance frente a B3 pendiente de aclarar)

**Revisable bajo:** Ξ

**Verificaciones:**
  - B11: 666 = (11³+1)/2 ✓
  - B13: 1099 = (13³+1)/2 ✓

**Historial:**
  - [2026-06-05T01:50:01] lápiz tenue → tinta provisional
  - [2026-06-05T01:50:01] tinta provisional → tinta firme

**Última actualización:** 2026-06-05T01:50:01

---

## Auditoría de alcance — 2026-10-04

Esta nota no modifica el ámbito, el falsador preregistrado ni el nivel del sello original.
En corridas deterministas se obtuvieron B3=5 clases frente a 14 esperadas; B5=63, B7=172,
B11=666, B13=1099 y B17=2457. B5, B7 y B17 son evidencia posterior, no se incorporan
retroactivamente a la declaración original. B3 contradice la redacción “en cualquier base”
si se interpreta globalmente, aunque no aparece entre las bases originales declaradas
(B11, B13). La STELE posterior trata B3 como frontera de régimen. Se requiere resolver
esta lectura antes de declarar disparado el falsador, demotar o ampliar el sello.

