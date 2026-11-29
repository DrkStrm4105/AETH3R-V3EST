# Aplicar la Metodología Æth3RÍA a la Programación (Programming)

## Principio rector en programación

**Conservar abstracciones hasta que los tests obliguen a concretarlas.**

El error más común no es el código incorrecto: es la *abstracción prematura*.
Colapsar una interfaz (interface) antes de entender todas sus llamadas (call sites)
cierra posibilidades de diseño que habrían sido valiosas.

---

## Protocolos aplicados al código

### Π — Prueba de No-Colapso aplicada a una función

**Firma básica:** la interfaz mínima que resuelve el caso actual.
**Firma enriquecida:** la interfaz que anticipa los próximos 3 casos de uso.

Si la función no puede cambiar de firma básica a enriquecida sin romper
todos los llamadores → la firma básica era un colapso prematuro.

**Cómo aplicarlo:**
```python
# Firma básica
def procesar(datos: list) -> list:
    ...

# Firma enriquecida
def procesar(datos: list, *, modo: str = "default", filtro=None) -> list:
    ...

# Prueba Π: ¿la lógica interna sobrevive al cambio de firma?
from lab_aetheria.protocolos import protocolo_pi

resultado = protocolo_pi(
    lambda *firma: procesar(*firma),
    firma_basica=(mis_datos,),
    firma_enriquecida=(mis_datos,),  # kwargs separados
)
```

---

### Σ — Cementerio de Hipótesis: decisiones de diseño descartadas

En el código, el cementerio son los comentarios de diseño:

```python
# [DEMOTADO D001] Hipótesis: usar un dict global para el estado
# Descartada por: colisiones de claves en tests concurrentes
# Lección: el estado mutable global colapsa el espacio de test.
# Posible rescate: con un contexto (context) inmutable por thread.
```

En el laboratorio:
```python
from lab_aetheria.protocolos import CementerioHipotesis

cementerio = CementerioHipotesis()
cementerio.archivar(
    enunciado="Usar dict global para caché (cache) de sesión",
    prueba_democion="tests concurrentes producen colisiones",
    firma_rescate="si se garantiza single-thread, podría ser válido",
    leccion="el estado global colapsa el espacio de test en concurrencia",
)
```

---

### Λ — Localización Algebraica: múltiples implementaciones vivas

Mantén dos implementaciones simultáneas durante la refactorización:

```python
# Forma 1: implementación iterativa
def contar_v1(items):
    total = 0
    for item in items:
        if item > 0:
            total += 1
    return total

# Forma 2: implementación funcional
def contar_v2(items):
    return sum(1 for item in items if item > 0)

# Usando Λ para verificar consistencia
from lab_aetheria.protocolos import LocalizacionAlgebraica

loc = LocalizacionAlgebraica()
loc.registrar_forma("iterativa", contar_v1)
loc.registrar_forma("funcional", contar_v2)

resultado = loc.analizar_multiforma([1, -2, 3, 0, 4], lambda x: x)
assert resultado["consistente"], "Las dos formas deben producir el mismo resultado"
```

---

### Ξ — Cambio de Objeto: rotar los casos de prueba

Cada N sprints, cambiar el dominio de los tests:

```python
from lab_aetheria.protocolos import CambioDeObjeto

cx = CambioDeObjeto(cadencia=5)

for sprint in range(20):
    sugerencia = cx.registrar_prueba(f"módulo_actual_sprint_{sprint}")
    if sugerencia:
        print(f"Sprint {sprint}: {sugerencia['razon']}")
        # Cambiar el objeto de estudio: pasar a otro módulo del sistema
```

---

## Sellado de decisiones de arquitectura

```python
from lab_aetheria.ambito import Ambito
from lab_aetheria.sellado import Sello, NivelSellado

sello_arquitectura = Sello(
    id="S-arq-01",
    enunciado="La capa de acceso a datos debe ser stateless (sin estado)",
    nivel=NivelSellado.LAPIZ_TENUE,
    ambito=Ambito(
        operadores=["PostgreSQL", "Redis"],
        bases=[1],
        dimension=1,
        resolucion="tests de integración",
        fuera_de_ambito=["bases de datos en memoria", "SQLite"],
    ),
    verificaciones=[
        "tests de carga: no hay estado entre requests",
        "tests de concurrencia: 100 workers sin colisión",
    ],
    falsador_pre_declarado="cualquier test que requiera estado entre llamadas",
    inversion_aplicada=True,
)
```

---

## Los tres frases en programación

> "Las demociones no son pérdidas. Son datos sobre el espacio."

Un diseño descartado te dice qué restricciones tiene el espacio de soluciones —
eso es información que el código final no contiene pero que orientó su forma.

> "Las inversiones no son ataques. Son datos sobre el protocolo."

Refactorizar en la dirección opuesta (de functional a OOP, de async a sync)
no es una crítica al código original: revela qué propiedades eran accidentales
y cuáles eran esenciales.

> "Los detours no son ineficiencias. Son cartografía epistémica."

Las ramas de git que nunca se mergearon, los prototipos (prototypes) que se
descartaron, los spikes que no llegaron a producción — son el mapa del territorio
que el código en main no muestra, pero que explica por qué tiene la forma que tiene.
