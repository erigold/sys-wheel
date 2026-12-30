# Operación privada de Phase 0.3

La rama experiment/phase-0-3-switch-feasibility conserva los experimentos pendientes. El baseline de main separa las secciones de 0.3 de la investigación anterior. No hay reconstrucción de fechas. Conservar los [veredictos](phases/PHASE_0_3.md), el [procedimiento físico](../experiments/switch-feasibility/README.md) y el [aviso ISC](../experiments/switch-feasibility/NOTICE-libnx.txt). Antes de publicar falta revisar newlib, GCC runtime y licencias de los objetos enlazados. Sin licencia definitiva.

## Operación desde la raíz

Usar macOS, shell POSIX, Python 3.13 estándar, make, clang con sanitizadores, shasum y los paquetes devkitPro del registro de fase. No hay instalaciones ni referencias de ejecución a GH3. El comando base es `scripts/phase03`.

| Argumentos | Acción |
|---|---|
| doctor | Identificar herramientas y paquetes locales |
| build | make incremental y validación ELF/NRO contra approved.sha256 |
| reproduce | check.sh realiza doble compilación temporal y comparación ELF/NRO con la sesión privada en la ruta original |
| test | Regresiones sintéticas y físicas grabadas. FIXTURES apunta al directorio privado con final-session.sha256. El manifiesto público al repo contiene expectativas, sin muestras |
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

Salir de DBI, seguir el procedimiento físico y volver a abrir FTP después de exportar. El log se asocia por nombre, cabecera y tick. El hash del NRO en SD requiere que el operador confirme qué abrió. Cada descarga usa UTC y UUID, incluso si el archivo ya se descargó. Revisar session.json, errores y observaciones humanas. El analizador USB conserva identidad y disponibilidad. Para HDLS y contexto solo se comprueba estructura y cierre. Revisar manualmente resultados funcionales. Solo transcribir campos revisados de summary.json a documentación. C26D persistente detiene la vía activa. No inferir permisos USB ni compatibilidad.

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

Ningún componente se reutiliza literalmente. nxlink permite carga y ejecución según el flujo de GH3. No acredita por sí solo la integridad previa al arranque ni el contexto applet para USB. Arranque local desde hbmenu.

CI diferida. En un runner aislado se podrán usar unittest para automatización y trazas con PYTHONPATH=scripts:experiments/switch-feasibility, validación de manifiesto, análisis estático y posteriormente doble compilación con SDK fijado. No subir fixtures, credenciales ni conectar runners a la Switch.
