# Automatización local de Phase 0.3

El repositorio erigold/sys-wheel es público para revisión independiente. Mantener las capturas, credenciales, configuración local y evidencias originales fuera de Git.

La rama experiment/phase-0-3-switch-feasibility conserva los experimentos pendientes. El baseline de main separa las secciones de 0.3 de la investigación anterior. No hay reconstrucción de fechas. Conservar los [veredictos](phases/PHASE_0_3.md), el [procedimiento físico](../experiments/switch-feasibility/README.md) y el [aviso ISC](../experiments/switch-feasibility/NOTICE-libnx.txt). Antes de distribuir binarios falta revisar newlib, GCC runtime y licencias de los objetos enlazados. Sin licencia definitiva.

## Operación desde la raíz

Usar macOS, shell POSIX, Python 3.13 estándar, make, clang con sanitizadores, shasum y los paquetes devkitPro del registro de fase. No hay instalaciones ni referencias de ejecución a GH3. El comando base es `scripts/phase03`.

| Argumentos | Acción |
|---|---|
| doctor | Identificar herramientas y paquetes locales |
| build | make incremental y validación ELF/NRO contra approved.sha256 |
| reproduce | check.sh realiza doble compilación temporal y comparación ELF/NRO con la sesión privada en la ruta original |
| test | Regresiones sintéticas y físicas grabadas. FIXTURES apunta al directorio privado con final-session.sha256. El manifiesto versionado contiene expectativas, sin muestras |
| verify | Comprobar estructura, símbolos y hashes de los tres NRO y del aviso |
| switch-status | Leer inventario acotado y calcular hashes de retorno |
| run-phase03 --dry-run | Test, verify y plan de USB sin escritura remota |
| deploy --apply --safe | Primera copia de USB y aviso tras confirmación física. Omitir --apply simula |
| collect | Copiar logs numéricos, conservar originales y analizar por sesión |
| deploy --test hdls --manifest ID --dry-run | Plan independiente posterior con ID del despliegue inicial. También admite application-context |
| rollback --manifest ID --dry-run | Plan de retirada de una copia. Retirar primero las posteriores. Aplicar con --apply --safe |

No regenerar hashes automáticamente. Ante un cambio legítimo revisar fuente, doble compilación, diferencias y actualizar el manifiesto en commit propio antes de transferir. No sustituir la revisión con control de HOS.

Configurar .local/switch.json fuera de Git con transport igual a ftp, host IPv4 LAN y port entero mostrado por DBI. Opcionales timeout en segundos (10, máximo 60), retries (1, máximo 3), atmosphere como versión reportada, evidence bajo evidence/ (por defecto evidence/phase-0.3) y remote restringido exactamente a /switch/sys-wheel-phase03/. FTP anónimo sin cifrar solo en red de confianza. Confirmar consola correcta, emuMMC, juegos cerrados, G923 desconectado, acceso exclusivo a la SD y al menos 2 MiB libres en consola antes de aplicar. El espacio es confirmación humana. No activar otros servicios. Los reintentos se limitan a conectar. FTP carece de creación exclusiva atómica.

DBI requiere CWD antes de NLST. Puede enviar ceros tras SIZE. Leer exactamente SIZE, comprobar tamaño de nuevo y tolerar 426 solo al cerrar la lectura acotada. Comparar bytes con el original y repetir SHA-256 en el inventario. Proteger NRO y TOML de GH3, INI y exefs de sys-clk y los ficheros propios. No enumerar otras áreas. Ningún permiso de escritura en Atmosphère. Conservar la carpeta y los logs. Si hay interrupción, inspeccionar session.json, in_progress y switch-status antes de recuperar. Solo created con hash idéntico admite retirada. No borrar restos desconocidos. Proteger el manifiesto local como dato de confianza.

Salir de DBI, seguir el procedimiento físico y volver a abrir FTP después de exportar. El log se asocia por nombre, cabecera y tick. El hash del NRO en SD requiere que el operador confirme qué abrió. Cada descarga usa UTC y UUID, incluso si el archivo ya se descargó. Revisar session.json, errores y observaciones humanas. El analizador USB conserva identidad y disponibilidad. Para HDLS se contrastan publicaciones, muestras y restauración de slots. Para contexto se conservan los resultados de servicios, PID y foco. Revisar manualmente resultados funcionales. Solo transcribir campos revisados de summary.json a documentación. C26D persistente detiene la vía activa. No inferir permisos USB ni compatibilidad.

## Auditoría de solo lectura

Rutas relativas a GH3-NS. A corresponde a gh3-ns/out/automation. Sin importar código ni ejecutar los scripts.

| Ruta | Entradas, dependencias, operaciones y riesgos | Clasificación |
|---|---|---|
| gh3-ns/CMakePresets.json, gh3-ns/tools/make_sd_package.sh | CMake, bash, NRO y TOML a paquete SD local con control de contenido. Riesgo de mezclar activos | Específico GH3 |
| gh3-ns/tools/boot_test.py | Python, comando y log de host a conteo de frames. Termina proceso propio ante fallo o timeout | Conceptual |
| A/tools/switch_hardware.py | Cliente externo, nc, visión, captura y reintento, OCR con límites, DBI, curl y nxlink. Verifica título, pantalla, hash y modo aplicación. Cinco intentos de nxlink y límite de 80 s. Envía NRO y genera logs. Riesgo de ejecución y pulsaciones en contexto incorrecto | Adaptar límites y validación. Descartar control de botones y takeover |
| A/study_runner.py | DirectFtp usa ftplib, SIZE y RETR acotado, gestiona 426/451 y prepara directorios. Depende de herramientas externas y binarios de ensayo. Riesgo de escrituras ajenas | Adaptable para lectura de retorno |
| A/tools/switch_sysclk.py | Configuración INI y estado privado, curl con timeout, staging, marcador y restore. Riesgo de modificar frecuencias | Conceptual para recuperación, cambios de reloj no aplicables |
| A/tools/switch_gameplay_metrics.py | Eventos de presentación a ventanas de tiempo y métricas. No mide el sondeo USB | Específico GH3 |
| gh3-ns-launcher/tests/switch/inventory.cpp y tools/compare.py bajo gh3-ns-launcher | libnx y Python. Inventario SHA-256 a log nxlink y comparación de registros completos. Su alcance excede el necesario | Adaptable como comparación acotada |
| gh3-ns-launcher/tests/switch/backup.cpp | Prueba de fallo, cancelación y restauración, con escrituras de prueba | Referencia conceptual |

Ningún componente se reutiliza literalmente. nxlink permite carga y ejecución según el flujo de GH3. No acredita por sí solo la integridad previa al arranque ni el contexto applet para USB. Para USB conservar el procedimiento anterior. No repetir la prueba.

CI diferida. En un runner aislado se podrán usar unittest para automatización y trazas con PYTHONPATH=scripts:experiments/switch-feasibility, validación de manifiesto, análisis estático y posteriormente doble compilación con SDK fijado. No subir fixtures, credenciales ni conectar runners a la Switch.

## Flujo preferente para HDLS y contexto

Usar `scripts/phase03 console ACCIÓN --safe`. El indicador confirma supervisión, red privada de confianza, juegos cerrados, emuMMC, modo applet y G923 desconectado. Mantener el foco y espacio libre para copias. No reenviar puertos. El cliente TCP de la prueba USB se integró en console.py. screen.swift usa Vision con swiftc del Mac y se compila en .local. Las imágenes y eventos quedan privados. No usar simultáneamente dos operadores o dos ejecuciones.

En .local/switch.json conservar host y port (FTP 5000), remote y evidence. Añadir t16c_port (6000), netloader_port (28280 fijo), nxlink (/opt/devkitpro/tools/bin/nxlink), nxlink_timeout (60), nxlink_retries (5) y ftpd (.local/ftpd-classic.nro). timeout y retries controlan conexiones. El paquete instalado es switch-tools 1.13.1-1. nxlink --help confirma --address, --retries y --path, sin opción de versión independiente.

| Acción | Comprobación y efecto |
|---|---|
| status | Solo lectura. getVersion, pixelPeek y OCR |
| ready | Desde hbmenu applet pulsa Y y espera NetLoader con IP y puerto. Puede salir del menú principal de DBI y abrir Álbum si está seleccionado |
| hdls | Incluye ready. Comprueba hash local y lanza. Espera la pantalla inicial. Pulsar L físico antes de attach para coexistencia |
| attach | X desde HDLS. Confirmar neutral, pulsar L físico. Ventana de 30 segundos |
| sequence | Y solo en neutral. Mantener foco. Tras Cleanup, L físico en ocho segundos. Si la limpieza no se confirma detener ensayos y aplicar recuperación de la consola |
| application-context | Tras revisar cierre HDLS, lanza revisión con guarda HOS |
| snapshot | X, confirma la segunda muestra y finaliza con PLUS |
| export | Espera cierre, X, verifica Saved y ruta, PLUS y hbmenu |
| retrieve | Lanza FTPD, recupera el log de la sesión activa, analiza y cierra FTPD con PLUS. Confirma hbmenu |

No avanzar tras ERROR. Consultar status antes de recuperar. Nunca reintentar pulsaciones a ciegas. UNKNOWN no permite acciones. Una sesión registra NRO_TRANSFERRING, salida de nxlink y TEST_RUNNING por pantalla. El estado TEST_COMPLETED permite exportar. FTPD_RUNNING exige indicios de pantalla y la recolección exige una conexión FTP funcional. EVIDENCE_COLLECTED requiere dos lecturas concordantes, identidad y cierre de traza. El veredicto del comando no sustituye la revisión funcional del log.

El OCR puede confundir dígitos. Se contrasta el nombre contra la SD y el tick interno. Una única traza nueva con hasta dos dígitos distintos de igual longitud se conserva con la discrepancia anotada. Ante ambigüedad detenerse. Revisar session.json y no iniciar otro ensayo antes de recuperar el anterior. nxlink ejecuta antes de la lectura de retorno. El manifiesto privado registra nombres sw-<prueba>-<UUID>.nro bajo el directorio autorizado. Los binarios temporales quedan allí. El rollback de deploy no elimina estas copias. Los ensayos actuales no autorizan el relanzamiento USB ni binarios arbitrarios.

### Referencias revisadas en A

* run_p9_hw_suite.py 144–173 y run_p9_combined4.py alrededor de 173 comprueban NetLoader por pantalla, usan nxlink y esperan FTP. El primero sale con PLUS. Se añade confirmación posterior y se evita navegar el carrusel.
* study_runner.py 430–454 verifica el hash, limita el tiempo y dirige --path. No se incorporaron el takeover ni rutas del juego.
* tools/switch_hardware.py 368–388 comprueba tamaño y descarga temporal con curl. Se conserva ftplib de sys-wheel con modo pasivo, tamaño y hash.
* bins/ftpd-classic.nro coincide con el [activo oficial v3.2.1](https://github.com/mtheall/ftpd/releases/tag/v3.2.1), NACP 3.2.1-2, 531599 bytes, SHA-256 e915ad08719b2740a4d2708a7224e402f70647a15ee57129590b8fb66138cd0d. [Licencia GPL-3.0](https://api.github.com/repos/mtheall/ftpd/license?ref=v3.2.1). Uso privado independiente. Sin redistribución, descarga automática ni binarios en Git. Para otro equipo proporcionar localmente ese activo verificado.

### Fixture HDLS

Requiere autorización específica del usuario para el hash de la [prueba](phases/PHASE_0_3.md#fixture-hdls-readiness) y confirmación de disponibilidad de la consola. G923 desconectado, juegos cerrados, emuMMC, red de confianza, hbmenu en modo applet, mandos estables, supervisión y foco continuo. No abrir HOME, juegos ni suspender durante la prueba.

Usar los pasos de console descritos arriba. Tras status, ejecutar fixture-hdls, comprobar la pantalla Fixture replay antes de attach y confirmar neutral antes de sequence. Ejecutar cada acción por separado. No usar run-phase03. Exigir 11 muestras crecientes en el nuevo FullKey con botones y ejes previstos, neutral final, retirada confirmada y RESTORE slots=1. Exportar con export, recuperar con retrieve, comprobar cierre de FTPD y revisar el log privado. Sin confirmación de limpieza, detener la automatización de controles.

Ante anomalía con la sonda aún enfocada, + solicita aborto. Fallo de publicación, muestra ausente, cambio de slot o pérdida de foco observada detienen la secuencia y solicitan neutral y retirada. La espera previa a Y se limita a 30 s. Conservar la pantalla y el log si es seguro. Si el mando persiste, no repetir, no navegar con entradas virtuales ni abrir un juego. Usar la recuperación manual habitual de la consola y comprobar la desaparición del mando antes de otro ensayo. No hay garantía de neutralización inmediata durante suspensión o bloqueo IPC.

## Temporización cooperativa de application-context

Preparación local de Phase 0.3. Una ejecución futura requiere autorización independiente para SHA-256 `e6d161729b962004ae627b0cb98293e9d7532d7bb388a44478a51e7878dc0dbd`. La recompilación aislada del objetivo application coincidió byte por byte con el NRO aprobado de 233528 bytes. verify_build validó las superficies enlazadas y pasaron 29 pruebas de viabilidad y 18 de automatización. Sin acceso a consola. FR-06 y foco externo siguen pendientes. USB C26D sigue NO-GO.

### Qué mide la traza

[main.c](../experiments/switch-feasibility/application-context/main.c) instala el hook después de inicializar PM. Abre y cierra pm:shell sin pedir eventos. Registra CONTEXT con trigger start, self-focus, self-resume u operator, tipo de applet y foco propio. Después consulta identidad PM si está disponible. OnExitRequest solo registra APPLET_EVENT. PLUS termina por operator-stop sin requerir ese callback.

[libnx 4.12.0](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/applet.c#L3033-L3125) procesa como máximo un mensaje por llamada a appletMainLoop. OnFocusState actualiza primero la caché consultando el estado actual. OnResume no la refresca por sí mismo. Varias transiciones pueden dejar el mismo valor al procesarse. Durante suspensión no se procesa nada. Al volver pueden despacharse mensajes pendientes sin reconstruir los estados intermedios. El bucle duerme 50 ms además del trabajo de pantalla e IPC. No existe una cota de entrega demostrada.

[probe.c](../experiments/switch-feasibility/common/probe.c) marca cada línea al escribirla en RAM, después de evaluar sus argumentos. Tiempo relativo al tick de inicio, en ns enteros mediante [ticks × 625 / 12](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/arm/counter.h), unos 52,08 ns por tick nominal. Esa granularidad no mide precisión de entrega. No hay hora de emisión, marca de suspensión ni latido. No inferir tiempo dormido. El reloj de pared del Mac y el tick del NRO no están sincronizados. La observación T16C incluye captura, red y OCR.

### Una sola ventana supervisada

Tras autorización, reconfirmar emuMMC, juegos cerrados, Joy-Con disponibles, G923 desconectado, red fiable, espacio para exportar y hbmenu applet visible. Revalidar hash y sesión anterior resuelta. Usar el flujo console anterior con status y application-context. Confirmar APPLICATION y servicios en pantalla. No abrir otro applet ni juego. Un solo operador controla las transiciones físicas. Ningún comando durante HOME o suspensión.

Paso | Acción y referencia independiente | Evidencia posible
---|---|---
1. Primer plano | Confirmar pantalla inicial y anotar orden y hora del Mac en privado | start, tipo 2 y own_focus=1 esperados
2. HOME | Una pulsación física breve de HOME. Anotar aparición de HOME | Posible self-focus o petición de salida. HOME visible no prueba suspensión del proceso
3. Retorno | Solo si existe retorno inequívoco a la misma sesión, volver físicamente y confirmar APPLICATION. Nunca relanzar Álbum | Registrar orden self-focus y self-resume si existen. Una pantalla idéntica sola no prueba continuidad
4. Suspensión y reanudación | Si sigue la misma sesión y queda margen, reposo breve con POWER físico y despertar normal bajo supervisión. Anotar apagado y retorno. Sin tráfico durante reposo. Si requiere navegación inesperada, detenerse | Posible self-resume. El reposo del sistema es distinto del cambio a HOME. Sin confirmación independiente, suspensión del proceso indeterminada
5. Cierre | Tras recuperar APPLICATION estable, esperar dos segundos y usar snapshot una sola vez. X registra operator y PLUS termina | Comparar operator con start y comprobar END operator-stop

Objetivo de terminar la toma antes de 40 s del Mac. La ventana interna de 60 s empieza tras start y se comprueba después de appletMainLoop. No garantiza cierre mientras esté suspendido. Si falta margen, omitir el reposo y registrar cobertura parcial. Si ya aparece TEST_COMPLETED pasar solo a recuperación. No forzar el retorno ni repetir. HOME puede cerrar el applet y perder toda la traza aún en RAM.

### Recuperación y evaluación

El hook se retira antes de END y de la oferta de exportación. Desde TEST_COMPLETED usar export. Solo X en esa pantalla escribe el archivo exclusivo, sincroniza y cierra. PLUS prematuro descarta la evidencia. Verificar Saved y ruta, volver a hbmenu y usar retrieve con FTPD Classic. Exigir doble lectura, SHA-256 del NRO remoto, nombre y run_tick concordantes, BEGIN y END, sin INCOMPLETE ni errores. Confirmar hbmenu y rechazo de conexión al puerto FTP tras el cierre. Ante fallo, estado desconocido, pérdida de foco inesperada o sesión ambigua, detener automatización, conservar evidencias privadas y revisar status solo al recuperar pantalla conocida. Si FTPD sigue activo, cerrar bajo supervisión desde su pantalla confirmada. No reenviar nxlink ni pulsaciones.

Revisar el log original privado en orden de líneas. [probe_checks](../scripts/switch.py) extrae campos sin las marcas temporales de CONTEXT. Conservar empates en orden de archivo y reportar únicamente diferencias entre registros del mismo reloj.

- A tiempo requiere demostrar procesamiento dentro de la transición observada con referencias alineadas. Sin ellas, indeterminado.
- Después de self-resume describe orden de procesamiento. Solo clasificar entrega tardía si otra evidencia vincula ese mensaje a una transición anterior a la reanudación. No calcular latencia de origen con este NRO.
- Sin callback en una traza completa significa no observado. Declarar pérdida solo con emisión independiente comprobada y ventana de procesamiento suficiente. Traza ausente o truncada implica resultado inconcluso.
- Recuperación propia compatible si la misma ejecución conserva tipo y foco inicial en operator tras retorno visible. Una caché coincidente no acredita todos los cambios intermedios ni el foco de terceros.
