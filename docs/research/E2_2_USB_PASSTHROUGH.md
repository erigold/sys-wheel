# E2.2 — Viabilidad de USB passthrough en UTM

Revisión de la VM ARM64 de [E2.1](E2_1_LINUX_PREFLIGHT.md) mediante SSH, inventario de UTM y fuentes de la versión instalada. La VM mantuvo su configuración y solo expuso sus hubs virtuales durante la revisión. **USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED.** [Gate de ciclo de vida](DMA_OWNERSHIP.md) · [Fase](../phases/PHASE_0_3.md)

## Veredictos independientes

| Veredicto | Estado | Alcance |
|---|---|---|
| Apple Virtualization USB Capability | DISPONIBLE | macOS 27.3, UTM 5.0.9 build 132, permisos de accesorio en la firma y controlador xHCI virtual. La ruta de asignación está documentada para esta versión. |
| QEMU/HVF USB Feasibility | VIABLE EN PRINCIPIO | UTM incluye QEMU 10.0.12 para ARM64 y componentes HVF, xHCI y usbredir. La alternativa se evaluó por inventario y fuentes. |
| USB Passthrough Readiness | PARTIAL | El listado de accesorios asignados a UTM salió vacío. Adquisición física, acceso a interfaces y endpoints, lecturas IN, desconexión, reenumeración y recuperación tras reiniciar quedan pendientes. |
| Linux VM Protocol Investigation Feasibility | CONDITIONAL | Toolchain, análisis offline y captura del bus virtual verificados. El alcance sobre un periférico depende de que la prueba física demuestre acceso y calidad de la traza. |
| E2-A Physical Capture Readiness | NO-GO | La VM carece de una vista verificada desde el primer evento físico. También falta un host auditado con denegación predeterminada de interfaces antes de conectar. |

## Evidencia del entorno actual

- UTM indicó `started`, backend Apple, cuatro vCPU, 4096 MiB y red compartida. La firma de la aplicación incluye `com.apple.developer.accessory-access.usb`, `com.apple.vm.device-access` y `com.apple.security.virtualization`. Apple documenta `VZUSBPassthroughDevice` desde macOS 27. UTM construye ese objeto a partir del accesorio y lo adjunta a su xHCI virtual. [API de Apple](https://developer.apple.com/documentation/virtualization/vzusbpassthroughdevice) · [Implementación de UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Services/UTMAppleVirtualMachine.swift#L1348-L1369)
- macOS asigna primero el accesorio a UTM desde **Virtual Machine Accessories**. Con una sola VM en ejecución, UTM puede conectarlo automáticamente al invitado en cuanto recibe la asignación. `utmctl usb list` consulta los accesorios disponibles para UTM y no certifica una conexión en Linux. Si falla el registro de accesorios, UTM indica que puede depender de los permisos o de que la aplicación esté visible en el Dock. [USB en UTM](https://docs.getutm.app/guest-support/sharing/usb/#macos-27-apple-backend) · [Registro de accesorios en UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Services/UTMAppleUSBManager.swift#L69-L98)
- Por SSH, `libusb` 1.0.27 enumeró `1d6b:0002` y `1d6b:0003` mediante sus descriptores, sin abrir handles de dispositivo. Reportó `LIBUSB_CAP_HAS_HOTPLUG=1`. `udevadm monitor` arrancó y acabó por tiempo sin eventos, y `dumpcap -D` enumeró `usbmon0`–`usbmon2`. E2.1 registró 66 eventos USB del hub virtual con cero descartes reportados. Los dos hubs conservan `interface_authorized_default=1`. [Preflight de E2.1](E2_1_LINUX_PREFLIGHT.md#inventario-usb-y-alcance-de-la-captura)
- UTM tiene rutas para desconexión física y para restaurar accesorios al reanudar un estado guardado si encuentra una identidad disponible y no ambigua. Un reboot de Ubuntu, un arranque en frío de UTM y la restauración de estado tienen condiciones distintas. E2.1 solo verificó persistencia de disco y SSH. [Desconexión en UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Services/UTMAppleVirtualMachine.swift#L1307-L1335) · [Restauración en UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Services/UTMAppleVirtualMachine.swift#L1459-L1491)

## Comparación de backends

El framework ARM64 de UTM contiene las identificaciones de QEMU 10.0.12, HVF, `qemu-xhci` y `usb-redir`. La versión Homebrew 11.2.0 ya instalada anunció `hvf` en `-accel help` y `qemu-xhci` y `usb-host` en `-device help`. Ese inventario corresponde a otro binario. La ruta candidata de UTM usa `-accel hvf` y redirección SPICE/usbredir con USB sharing habilitado. [Argumentos de aceleración de UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Configuration/UTMQemuConfiguration%2BArguments.swift#L636-L652) · [Argumentos USB de UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Configuration/UTMQemuConfiguration%2BArguments.swift#L1123-L1154)

| Criterio | Apple Virtualization existente | QEMU/HVF ARM64 en UTM |
|---|---|---|
| Compatibilidad USB | Asignación por accesorio de macOS y entrega por xHCI virtual. La aceptación depende del dispositivo y de la política de macOS. | Redirección por dispositivo con controlador virtual configurable. UTM documenta que macOS configura el accesorio antes de entregarlo y que la ruta solo dispone de reset por software. |
| Rendimiento | CPU ARM64 virtualizada por hardware. Quedan por medir latencia, dispersión y descartes del tráfico redirigido. | HVF acelera CPU ARM64. El controlador emulado y usbredir tienen una ruta de E/S distinta. El rendimiento relativo requiere medición. |
| Recursos | VM disponible con cuatro vCPU, 4 GiB y disco disperso de 40 GiB. | Una comparación igualaría esos recursos. El proceso QEMU y la redirección agregan componentes que contabilizar. |
| Automatización | SSH y estado de UTM ya verificados. La primera asignación de accesorios exige intervención en macOS. | SSH sigue siendo viable y UTM ofrece controles de USB con el dispositivo disponible. Hay que verificar la asignación y las confirmaciones que presente macOS. |
| Persistencia | Disco y SSH verificados tras reboot y arranque en frío. Persistencia de USB sin medir. | Puede usar almacenamiento persistente. Arranque, reconexión, recuperación y comportamiento tras cambios de versión requieren comprobación. |
| Mantenimiento | Reutiliza el entorno y el inventario existentes. | Requiere otro entorno aprobado y mantener configuración de firmware, disco, red, controlador y redirección. |

Para una comparación posterior, usar el mismo accesorio, puerto, kernel, tamaño de captura y secuencia de pruebas. Registrar tiempo de asignación, duración y descartes de las transferencias, CPU de los procesos de virtualización, memoria y espacio real en reposo y bajo la misma carga. E2.2 carece de una ejecución QEMU y de una comparación cuantitativa entre backends. [Ajustes QEMU de UTM](https://docs.getutm.app/settings-qemu/qemu/) · [Limitaciones USB de UTM](https://docs.getutm.app/guest-support/sharing/usb/#qemu-backend)

## Prueba física mínima propuesta

Requiere autorización separada para un único dispositivo cableado de identidad conocida, preferentemente un mando USB sencillo sin actuadores. Antes de la sesión, revisar su VID/PID esperado, el controlador habitual y los disparadores de udev para ese dispositivo en el invitado. Si el controlador elegido impide la adquisición exclusiva, registrar el bloqueo y dejar el resultado de `claim` pendiente hasta disponer de una interfaz aprobada y libre. El G923 queda fuera de esta prueba. [Interfaces y drivers en libusb](https://libusb.sourceforge.io/api-1.0/group__libusb__dev.html)

1. Registrar versiones, dispositivo y puerto físico fuera de Git. Confirmar que la VM de destino es la única activa y que se puede revisar la decisión de macOS. En el invitado, iniciar `udevadm monitor --kernel --udev --subsystem-match=usb --property` y `sudo -n dumpcap -i usbmonN -s 0 -a duration:90 -w - > captura.pcapng` desde un directorio privado. Sustituir `usbmonN` por el monitor del bus esperado o usar `usbmon0` si todavía se desconoce el bus y el invitado está aislado. Confirmar que ambos observadores estén listos antes de conectar y asignar. Si se agota la ventana, registrar el tramo incompleto. [dumpcap](https://www.wireshark.org/docs/man-pages/dumpcap.html)
2. El operador conecta el dispositivo y selecciona el accesorio en macOS para la VM existente. Registrar las horas de conexión y asignación. Correlacionar el evento `add` con el VID/PID, la ruta USB, `BUSNUM` y `DEVNUM` en Linux, y con el descriptor que lee libusb. Revisar la configuración activa, el número de interfaz, altsetting, tipo y dirección del endpoint y el driver enlazado.
3. Con identidad confirmada e interfaz libre, abrir y reclamar solo la interfaz elegida. Registrar retorno de `libusb_claim_interface`. Leer solo de un endpoint interrupt IN de la configuración activa con timeout corto y un límite total definido. Integrar una acción manual identificada si hace falta provocar un informe. Registrar retorno, longitud, bytes y tiempos. Conservar los timeouts como tales y correlacionar las lecturas con pares submit/complete de la misma URB. El procedimiento excluye transfers OUT, cambios de configuración, resets, desasignación de drivers y reintentos indefinidos. [Transferencias síncronas de libusb](https://libusb.sourceforge.io/api-1.0/group__libusb__syncio.html) · [Formato de usbmon](https://docs.kernel.org/usb/usbmon.html)
4. Terminar las lecturas, liberar la interfaz, cerrar el handle y salir del contexto. Demostrar que se puede abrir, reclamar y liberar de nuevo con un proceso nuevo. En una retirada supervisada, anotar `remove`, el resultado de una lectura de plazo acotado si estaba pendiente y el cierre posterior. Con una reconexión, registrar un nuevo `add`, validar identidad y descriptores otra vez y usar un handle nuevo.
5. Si el tramo de reinicio está autorizado, cerrar lectores y exportar evidencia antes de reiniciar Ubuntu. Tras SSH, reabrir monitores, verificar nuevo `boot_id` e identidad, y repetir una lectura válida. Indicar si el accesorio reapareció, si requirió intervención en macOS o si quedó inaccesible. Si la única recuperación es manual, registrarla como tal. El arranque en frío de UTM requiere su propia observación si se quiere validar ese caso.
6. Finalizar con cierre de handles y monitores, retirada supervisada del dispositivo y comprobación de desaparición del invitado. Detener el ensayo ante identidad ambigua, binding inesperado, fallo de asignación, tráfico no previsto o pérdida de captura. Conservar evidencia parcial y evitar reintentos automáticos.

| Capacidad | Evidencia de aceptación |
|---|---|
| VID/PID | `add` y descriptor de libusb coinciden con el dispositivo identificado por el operador. Bus, ruta y dirección quedan asociados a ese intervalo de conexión. |
| Adquisición de interfaz | `open` y `claim` devuelven éxito para el número de interfaz activo y se identifica un endpoint IN compatible. Enumerar descriptores solo demuestra visibilidad. |
| Lectura IN | Retorno exitoso y `transferred > 0` en el endpoint esperado. El informe corresponde a la observación anotada durante la lectura y a su finalización en usbmon. |
| Captura usbmon | Grabador activo antes de la asignación, pcapng legible, URB correlacionadas por ID, dirección y estado, cero descartes reportados y longitudes conservadas. Mantener el hash de la copia junto a los originales. |
| Desconexión | `remove` y desaparición del dispositivo, con error o cancelación de la lectura pendiente cuando aplique y sin reutilizar datos de esa conexión. |
| Reconexión o reenumeración | Un nuevo `add` tras el `remove`, identidad corroborada en su ruta y lectura con un handle nuevo. La dirección USB por sí sola es insuficiente. |
| Liberación | `release` y cierre en el recorrido normal, finalización de lecturas y reapertura independiente. En pérdida física, registrar `NO_DEVICE` si aparece y cerrar el handle anterior antes de readquirir. |
| Recuperación tras reiniciar | `boot_id` nuevo, SSH operativo, identidad verificada y un `claim` y lectura nuevos, con el grado de intervención documentado. |

## Investigaciones del G923 y decisión del entorno

| Investigación | Entorno y condiciones |
|---|---|
| Parser, replay de evidencias existentes, C/C++ con libusb, manejo simulado de errores y análisis de pcapng | UTM actual. Utilizable de inmediato con datos ya autorizados. |
| Visibilidad, propiedad de interfaz, IN y desconexión de un periférico genérico | UTM actual, después de una prueba autorizada. El resultado cubre el accesorio y backend ensayados. |
| Descriptores y tráfico del G923 visibles tras la asignación | Eventualmente UTM, sujeto a un resultado físico para ese modelo, revisión de drivers y autorización independiente. La traza comenzaría en la vista del invitado. |
| Enumeración original, primeras solicitudes, propiedad del dispositivo antes de los drivers y cronología de la identidad C26D/C26E | Linux nativo con puerto directo y política efectiva antes de conectar. Una URL, descriptor o PID observados tras la asignación no establece el estado previo. Documentar los límites del host y del capturador. |
| Temporización en el enlace, reset físico, tokens y NAK | Instrumentación de bus cuando la pregunta requiera observación eléctrica. `usbmon` registra solicitudes al HCD, también en Linux nativo. |
| Switch, cancelación y propiedad DMA, firmware o fuerza | Gates independientes. La experiencia con la VM no resuelve esos veredictos. |

Reutilizar Apple Virtualization para el toolchain y como primer candidato USB. Si una prueba genérica autorizada revela una limitación concreta de asignación o manejo que QEMU/usbredir pueda resolver, documentar el fallo y solicitar aprobación para comparar una segunda VM ARM64 con HVF. Para E2-A, la siguiente plataforma sigue siendo Linux nativo aislado, preferentemente x86-64 por disponibilidad de equipos y herramientas. ARM64 nativo es elegible si satisface las mismas condiciones de preconexión. [Plan de captura E2.0](E2_PROTOCOL.md#linux-capture-plan-pending-separate-review)

**Siguiente actividad mínima**. Identificar un mando cableado candidato y obtener autorización para una sesión supervisada de asignación, lectura IN y una retirada y reconexión en la VM existente. El reinicio con el accesorio se puede autorizar como tramo adicional. E2.2 termina antes de conectar cualquier dispositivo de prueba.

Las comprobaciones de E2.2 se limitaron a inventario, monitor de eventos sin dispositivos añadidos y revisión de fuentes. `scripts/phase03 test` volvió a pasar las 69 pruebas Python y las comprobaciones de anfitrión y fixtures. Se omitieron asignación física, lecturas de endpoints físicos, reinicio con USB y ejecución QEMU. Los registros originales se conservan fuera del repositorio. [Estrategia de pruebas](../TEST_STRATEGY.md)
