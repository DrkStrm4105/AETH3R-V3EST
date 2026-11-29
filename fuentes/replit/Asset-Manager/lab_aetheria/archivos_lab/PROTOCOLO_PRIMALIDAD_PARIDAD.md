# Protocolo previo — primalidad, paridad y ±1

Fijado antes de la primera ejecución del nuevo ensayo. Prerregistro local, sin
sello temporal externo ni independencia: Replit Agent conoce el anexo previo.
Este documento no se reescribe al generar resultados.

## Hipótesis operacionales y falsadores

La expresión «cualidad ±1» no define por sí sola una propiedad matemática única.
Se contrastan estas lecturas limitadas, no una atribución exhaustiva de intención:

1. **H_exclusividad:** tener un único fijo de negación, los demás estados en
   pares y ocho octantes centrados con simetría antipodal es exclusivo de los
   primos impares. Falsador: un impar compuesto satisface las cuatro condiciones.
2. **H_paridad_representación:** para todos los n ensayados, los fijos de
   negación son gcd(2,n)³; la representación no negativa ocupa solo +++;
   en las centradas hay ocho octantes si n>2, y en los impares ambas
   convenciones coinciden y la negación es el opuesto geométrico.
   Falsador: cualquier discrepancia enumerada respecto de esas predicciones.
3. **H_raices_exclusivas (lectura multiplicativa separada):** tener exactamente
   las raíces +1 y −1 de x²=1 caracteriza a los primos impares.
   Falsador: un impar compuesto tiene solo esas dos raíces.
   Se enumerarán también unidades y divisores de cero no nulos para distinguir
   qué sí separa un campo primo de un anillo compuesto.

Una hipótesis falsada es un resultado admisible, no un fallo del programa.
Los errores de geometría, conservación de estados o enumeración sí son fallos.

## Universo y método fijados

- Todos los triples de (Z/nZ)³; controles impares compuestos: 9,15,21,25,27,33.
- Referencia sin cambiarla: pares 2,4,6,8,10,12,14 y primos impares
  3,5,7,11,13,17 del ensayo inventario-bases-pares.mjs.
- Las mismas tres convenciones: no_negativo, centrado_empate_positivo,
  centrado_empate_negativo. No negativo: a/(n−1). Centrado: representante en
  [−⌊n/2⌋,⌊n/2⌋] dividido por ⌊n/2⌋; en pares elegir +n/2 o −n/2
  según convención, sin duplicar residuos.
- Usar cubeToBall del archivo compartido spherical-geometry.ts, no una
  aproximación propia: f(u)=u‖u‖∞/‖u‖₂, f(0)=0.
- Octantes con signos estrictos; planos coordenados aparte. Enumerar poblaciones,
  frontera, estados distintos, fijos y órbitas de negación de tamaños 1 y 2.
  Comprobar la involución y contar directamente las órbitas, no solo su fórmula.
- Enumerar cuándo f(lift(−s))=−f(lift(s)), tolerancia 10⁻¹² por coordenada.
  Comparar además con la igualdad exacta de representantes enteros opuestos.
- Identificar posiciones a diez decimales como en el ensayo anterior; comprobar
  inversa geométrica, signos y radio con tolerancia 10⁻¹².
- Enumeración exhaustiva, sin estadística, semilla ni aleatoriedad.
- Aritmética escalar por residuos enteros: raíces de x²=1, unidades mediante
  búsqueda de inversos, divisores de cero mediante testigo no nulo del producto 0.
  Z/9Z, Z/25Z y Z/27Z NO son los campos finitos F9, F25 y F27.

## Alcance y límites fijos

No ejecutar M_off ni firmas de cámaras; no identificar órbitas algebraicas con
clases observadas por cámaras. No definir ni interpretar «género» en ausencia de
una definición operacional acordada. Las conclusiones empíricas se limitan a las
bases enumeradas; las generalizaciones algebraicas deberán justificarse aparte.
No hay evidencia física, calibración, promoción ni modificación de sellos.
No tocar atlas visible, snapshot, umbrales, B0, B1 ni anexo/inventario anteriores.
Conservar hashes del protocolo, script, geometría y evidencias anteriores.
Entregar JSON completo y suplemento legible con reproducción y modo --check
sin escritura.
