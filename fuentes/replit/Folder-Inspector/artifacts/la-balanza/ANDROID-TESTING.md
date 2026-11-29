# La Balanza: explorador Android

## Alcance y permisos

- El analizador por carpetas sigue disponible en Expo Go.
- El explorador con acceso ampliado necesita un APK independiente y el permiso especial **Acceso a todos los archivos**. Declararlo en app.json no lo concede automáticamente.
- No necesita root, administración del dispositivo ni accesibilidad. No solicita esas capacidades.
- Esta versión gestiona el almacenamiento compartido interno (`/storage/emulated/0`). No incluye selección de tarjetas SD o unidades USB.
- Android sigue protegiendo datos privados de otras aplicaciones, Android/data y Android/obb.
- El permiso ampliado no puede validarse con la vista web ni con Expo Go.

## Obtener un APK de prueba

Este repositorio contiene el código fuente; una exportación de JavaScript de Expo **no es un APK**.
Para compilar fuera del entorno actual hace falta el proyecto completo, pnpm, Android Studio con su SDK y el JDK compatible con la versión de React Native instalada.

En una copia local del repositorio:

1. Instalar las dependencias del workspace con `pnpm install --frozen-lockfile`.
2. Desde `artifacts/la-balanza`, ejecutar `pnpm exec expo prebuild --platform android --no-install`.
3. Abrir el directorio Android generado en Android Studio, sincronizar Gradle e instalar las versiones de SDK/JDK que solicite ese proyecto generado. No cambiar el identificador `com.balanz.app`.
4. Usar **Generate Signed App Bundle or APK → APK** para una compilación release independiente de Metro. Conservar la clave de firma fuera del repositorio; no compartir contraseñas ni claves.
5. Instalar ese APK en la tableta. Android puede pedir autorización para instalar desde la aplicación utilizada para abrirlo.

Los archivos nativos y las claves generados para esa compilación deben permanecer en la copia local. No usar una compilación debug dependiente de Metro para probar el funcionamiento sin conexión: la configuración de release bloquea INTERNET de forma intencional.

**Estado:** no se ha generado ni probado un APK con estas nuevas funciones en este entorno, que no tiene JDK ni Android SDK disponibles.

## Prueba sin arriesgar archivos personales

Usar únicamente copias desechables. Crear una carpeta `PruebaBalanza` con una imagen, un texto UTF-8 pequeño y una subcarpeta con varios archivos.

1. Abrir **Explorar y organizar archivos**.
2. Si falta permiso, pulsar **Abrir ajustes de permiso**, activar el acceso y volver a pulsar **Reintentar**. Comprobar también la denegación.
3. Abrir `PruebaBalanza`: tocar carpetas para entrar, usar la ruta o Volver para subir.
4. Tocar un archivo para previsualizarlo. Imágenes y texto tienen vista integrada; PDF, vídeos, audio y formatos de dibujo especializados ofrecen apertura externa.
5. Seleccionar una subcarpeta con la casilla, pulsar **Copiar**, navegar al destino y **Pegar aquí**. Verificar contenidos anidados y que el original permanece.
6. Seleccionar un archivo, pulsar **Mover**, navegar al destino y confirmar **Pegar aquí**. Verificar contenido en destino y ausencia en origen.
7. Intentar copiar sobre un nombre existente y dentro de la propia carpeta: ambas operaciones deben rechazarse.
8. Crear y renombrar una carpeta. Probar nombres inválidos.
9. Editar un texto de hasta 256 KB. Verificar contenido guardado y copia `.bak`. Cancelar cambios y comprobar que el original no cambia.
10. Borrar solo archivos de prueba, cancelando primero y confirmando después. El borrado es permanente, sin papelera, y las carpetas se borran recursivamente.
11. Volver al analizador, pulsar **Actualizar análisis** y comprobar los totales.
12. Comprobar acceso denegado, falta de espacio y archivos modificados por otra app. Los errores deben mostrarse; una copia interrumpida puede dejar contenido parcial en destino.

## Gráficos del analizador

Los gráficos funcionan también con una carpeta autorizada en Expo Go. Tras analizar, desplazar horizontalmente las pestañas hasta **Gráficos**:

- Tarta por extensión: hasta cinco partes; agrupa los tipos menores sin perder sus valores.
- Barras: los ocho elementos de mayor tamaño o mayor cantidad de archivos.
- Selector entre bytes y cantidad de archivos; los archivos vacíos solo aparecen en el segundo.
- Tocar una carpeta en las barras permite ver sus datos, y la ruta permite volver.
- Contrastar los totales con Tipos y Lista, incluyendo carpetas vacías y temas claro/oscuro.
- Los porcentajes se refieren a los archivos analizados, no a capacidad total o espacio libre del dispositivo.

Las pruebas automáticas de `scripts/manager-safety.test.mjs` verifican reglas y operaciones con un adaptador de archivos temporales de Node, **no** la implementación nativa ni los permisos del dispositivo.
`scripts/chart-data.test.mjs` comprueba agrupación, totales, límites del ranking y archivos vacíos.

## Vista previa local de PDF y vídeo

Recompilar el APK: el lector PDF es un módulo Expo local (`modules/local-pdf`) que
utiliza `android.graphics.pdf.PdfRenderer` (Android API 21+, sin dependencia PDF
de terceros). El reproductor es `expo-video ~58.0.12`, versión indicada por
`expo/bundledNativeModules.json` para SDK 58 y aceptada por `expo install --check`.
El lector no se registra ni se intenta cargar en Expo Go/web. El analizador de
Expo Go sigue disponible, pero el gestor requiere el APK con acceso ampliado.
No se añade permiso de Internet: los dos visores reciben rutas locales,
sin subir archivos, caché de vídeo ni conversión a base64.

Límites: PDF de hasta 256 MB, una página rasterizada a un máximo de 1536 × 1536
píxeles (hasta 9 MiB por bitmap; brevemente hay página anterior y siguiente).
El documento y su descriptor se cierran tras cada render, incluido si falla.
Los vídeos se leen mediante el reproductor nativo con objetivo de búfer de 16 MiB
y 5 segundos; este límite no incluye memoria del decodificador/superficies.
La extensión identifica el contenedor, no garantiza compatibilidad del códec.
PDF cifrados y formatos propietarios de dibujo no tienen soporte prometido.

Prueba pendiente en APK/dispositivo (no sustituir por la vista web):

1. En modo avión, abrir PDF de 1 página y de cientos de páginas; navegar hasta
   el final, volver atrás y cerrar durante la carga. Comprobar orientación,
   contador, botones desactivados y que cerrar sigue respondiendo.
2. Abrir un PDF cercano a 256 MB, uno mayor del límite, uno vacío, uno truncado
   y uno cifrado. Los rechazados deben mostrar un error sin cambiar el original.
3. Abrir MP4 H.264/AAC y WebM compatibles, un vídeo de varios GB, un vídeo
   truncado y uno con códec no disponible. Probar reproducir, pausar y buscar;
   los errores deben mantener disponibles «Abrir con otra app» y «Compartir».
4. Durante reproducción, cerrar el visor, pulsar Atrás, cambiar de archivo,
   salir a otra app y bloquear pantalla. No debe continuar audio en segundo plano.
5. Repetir apertura/cierre 20 veces, incluyendo cerrar durante render/carga,
   con Android Studio Profiler o `adb shell dumpsys meminfo com.balanz.app`:
   no debe crecer de forma sostenida la memoria ni el número de descriptores.
   El GC puede diferir la devolución de memoria al sistema.
6. Comprobar que las imágenes, texto y el analizador en Expo Go siguen funcionando.

Comprobaciones ejecutables desde el proyecto:
`node --experimental-strip-types --test artifacts/la-balanza/scripts/preview-policy.test.mjs`.
Estas pruebas cubren clasificación, tamaños, archivos vacíos/inaccesibles y rutas;
no prueban decodificación, reproducción ni liberación nativa. La verificación real
de archivos dañados/grandes y memoria requiere el APK y un dispositivo Android.
