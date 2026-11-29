<!--
PLANTILLA DE ESTELA / MEMORIA CONTEXTUAL — reutilizable, agnóstica de dominio.

Qué es: memoria conceptual entre sesiones. Continuidad de criterio. Lo que un recién
llegado (humano o agente) necesita para no repetir errores ya resueltos ni reabrir
debates ya cerrados.

Qué NO es: README operativo (cómo arrancar), changelog (lista de cambios), ni
documentación de API. Si algo se deriva leyendo el código, NO va aquí. La estela guarda
lo que el código no puede contarte: el porqué y el NO.

Cinco invariantes de diseño (no romperlos):
 1. Separa lo permanente (tesis, invariantes) de lo fechado (bitácora).
 2. Cada decisión lleva su "por qué" (sin razón, es inaplicable a casos nuevos).
 3. Registra los NO con la misma fuerza que los SÍ.
 4. Anclada a verdad externa: fechas absolutas, conteos reales, nombres revisables.
 5. Honestidad antes que completitud: declara las tensiones abiertas, no finjas cierre.

Cómo usar esta plantilla: copia el archivo, renómbralo (p.ej. ESTELA_<PROYECTO>.md),
borra estos comentarios HTML que no quieras conservar y rellena los <marcadores>.
Las instrucciones por sección quedan en comentarios <!-- ... --> para que se borren al
publicar sin ensuciar el render.
-->

# ESTELA — <NOMBRE DEL PROYECTO>

> Memoria conceptual entre sesiones. Léela PRIMERO al abrir sesión nueva.
> Autoridad: <declara aquí su rango frente a otros docs, ver §8>.

---

## §0. Identidad de esta estela
<!--
Qué es este documento, su autoridad, cómo leerlo, cuándo abrirlo. Volatilidad: casi nula.
Responde: ¿quién debe leer esto y en qué momento? ¿qué NO buscar aquí?
-->
- **Propósito:** <una frase>
- **Cuándo leerla:** <p.ej. onboarding, antes de tocar X, al retomar tras una pausa>
- **Qué NO contiene:** <lo derivable del código, instrucciones de arranque, etc.>
- **Cómo se mantiene:** <append-only en bitácora; resto se actualiza con cuidado>

## §1. Tesis fundacional
<!--
Por qué existe el proyecto. El problema que justifica todo. Volatilidad: casi nula.
Si esta sección cambia, el proyecto cambió de identidad.
-->
- **Frase núcleo:** *"<la idea en una línea>"*
- **Problema que resuelve:** <...>
- **Para quién / qué valor:** <...>

## §2. Marco de referencia externo
<!--
Con qué realidad, sistemas, competidores o estándares se contrasta. El mundo fuera del
proyecto. Volatilidad: baja. Sirve para no reinventar y para saber qué se imita o se evita.
-->
- <sistema/estándar/competidor 1 — qué aporta como contraste>
- <sistema/estándar/competidor 2>

## §3. Invariantes vivos
<!--
Las reglas que NO pueden romperse sin perder identidad. Numeradas y citables (para
referenciarlas desde commits, specs o discusiones). Volatilidad: baja.
Cada una: enunciado + por qué + cómo se aplica.
-->
### 3.1 <Nombre del invariante>
- **Regla:** <...>
- **Por qué:** <incidente o principio que la originó>
- **Cómo se aplica:** <cuándo y dónde aplica>

### 3.2 <...>

## §4. Estado conceptual hoy
<!--
En qué fase está el PENSAMIENTO (no el código). Cronología de saltos de abstracción.
Volatilidad: media. Aquí va la foto del momento, fechada.
-->
- **Fase actual (<fecha>):** <...>
- **Cronología de saltos:**
  - <fecha> — <salto de abstracción / cambio de nivel>
- **Posición hoy:** <dónde está el criterio ahora, qué viene después conceptualmente>

## §5. Decisiones vivas
<!--
Qué se decidió y POR QUÉ. Incluye los "X ≠ Y" (qué no confundir). Volatilidad: media.
Una decisión sin su razón es inaplicable a casos nuevos: siempre el por qué.
-->
### 5.1 <Decisión>
- **Decisión:** <...>
- **Por qué:** <...>
- **Alternativa descartada:** <qué NO se eligió y por qué — esto vale tanto como la decisión>

### 5.2 <X ≠ Y> (qué no confundir)
- <distinción que la gente tiende a mezclar y el daño de mezclarla>

## §6. Tensiones no resueltas
<!--
Lo abierto, lo dudoso, lo aplazado. El mapa HONESTO de la ignorancia. Volatilidad: alta.
Declarar una tensión abierta vale más que fingir un cierre. No la borres: muévela a §5
cuando se resuelva (con su por qué) y deja constancia en §9.
-->
- **<Tensión 1>:** <descripción> — estado: <abierta / aplazada / en estudio>
- **<Tensión 2>:** <...>

## §7. Glosario operacional
<!--
Términos del dominio con definición OPERACIONAL (cómo se usa aquí), no de diccionario.
Volatilidad: baja. Incluye los términos propios que un externo malinterpretaría.
-->
- **<Término>:** <definición operacional>

## §8. Jerarquía documental y reglas de prioridad
<!--
Dónde encaja esta estela frente a los demás docs. Qué manda si dos se contradicen.
Volatilidad: baja. Sin esto, dos documentos en conflicto paralizan decisiones.
-->
| Documento | Rol | Cuándo leerlo |
|---|---|---|
| Esta estela | Memoria conceptual / continuidad de criterio | Primero, al abrir sesión |
| <README/operativo> | <cómo arrancar y operar> | <...> |
| <spec(s)> | <autoridad técnica de X> | <...> |

**Reglas si se contradicen:** <p.ej. "estela > README en lo ontológico; spec técnica manda en lo técnico">

## §9. Bitácora de revisiones
<!--
Registro FECHADO y append-only de saltos de fase. Volatilidad: solo crece, nunca se
reescribe. No todo entra: solo lo que cruza un umbral (cambio de fase, decisión
irreversible, invariante nuevo). Lo rutinario va al changelog, no aquí.
Reescribir el pasado falsifica la memoria y mata la confianza en todo el documento.
-->
| Fecha | Autor / autorización | Qué cruzó un umbral | Por qué tiene rango de estela |
|---|---|---|---|
| <YYYY-MM-DD> | <quién + quién autorizó> | <el salto, no el detalle de implementación> | <por qué importa a largo plazo> |

---

<!--
PRUEBA ÁCIDA antes de añadir cualquier línea: bórrala mentalmente y pregunta qué se pierde.
- "Nada, está en el código" -> era decoración, no la metas.
- "El criterio para no repetir un error que costó varios intentos" -> esa línea es esencial.

ANTI-PATRONES que matan una estela:
- Convertirla en changelog (pierde el por qué).
- Reescribir la bitácora (pierde la confianza).
- Meter lo derivable del código (ruido que tapa la señal).
- Decisiones sin razón (inaplicables a casos nuevos).
- Falso cierre: declarar resuelto lo que sigue abierto (deriva garantizada).
- Cero NO: registrar solo lo hecho, nunca lo descartado.
-->
