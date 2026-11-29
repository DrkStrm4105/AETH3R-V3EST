# Laboratorio Æth3RÍA

**Principio rector:** Conservar posibilidades hasta que los datos obliguen a colapsarlas.

## Descripción

`lab_aetheria` es un módulo Python que formaliza una práctica de investigación epistemológica (epistemological research). Está diseñado para aplicarse a matemáticas, programación, escritura e investigación científica — cualquier proceso intelectual donde el riesgo principal sea colapsar una interpretación (interpretation) demasiado pronto.

## Instalación

```bash
cd lab_aetheria
pip install -e ".[dev]"
```

## Uso rápido

```python
from lab_aetheria.ambito import Ambito
from lab_aetheria.sellado import Sello, NivelSellado

ambito = Ambito(
    operadores=["M_off"],
    bases=[11, 13],
    dimension=3,
)

sello = Sello(
    id="S-001",
    enunciado="Mi hipótesis de trabajo",
    nivel=NivelSellado.LAPIZ_TENUE,
    ambito=ambito,
    seed="corrida-demo-determinista",
    tiene_falsador_preregistrado=True,
    falsador_descripcion="el conteo observado no coincide con la hipótesis",
)

if sello.promover():  # lápiz → provisional: requiere seed
    print("Seed declarada; registra y conserva el resultado de la corrida.")

# Solo tras ejecutar la corrida y comprobar que el falsador no se disparó:
# sello.promover()  # provisional → firme
```

La promoción por código no demuestra que una corrida haya sido ejecutada:
`promover()` comprueba la seed y el falsador preregistrado, no la evidencia del
resultado. No promociones a tinta firme solo por haber declarado esos campos.

## Ejecutar la demostración

```bash
python ejemplos/reproducir_teorema_antipodal.py
```

## Ejecutar los tests (pruebas)

```bash
pytest tests/
pytest tests/ -m "not slow"   # omitir pruebas lentas
pytest tests/ --timeout=300   # con timeout configurable
```

## Estructura

```
lab_aetheria/
├── src/lab_aetheria/
│   ├── ambito.py           — Declaración de ámbito (scope)
│   ├── sellado.py          — Sistema de sellado (3 niveles vivos + democión)
│   ├── protocolos.py       — Π, Σ, Λ, Ξ
│   ├── meta_protocolos.py  — Ω-META 1, 2, 3, 4
│   ├── metricas.py         — Vector de 18 métricas
│   ├── plantillas.py       — Generador de encabezados
│   ├── auditoria.py        — Auditoría retroactiva
│   ├── glosario.py         — Castellano → inglés
│   └── casos_uso/
│       └── teorema_antipodal.py
├── archivos_lab/           — Estado vivo del laboratorio
├── tests/
└── ejemplos/
```

## Tres frases del muro

> "Las demociones no son pérdidas. Son datos sobre el espacio."
> "Las inversiones no son ataques. Son datos sobre el protocolo."
> "Los detours no son ineficiencias. Son cartografía epistémica."
