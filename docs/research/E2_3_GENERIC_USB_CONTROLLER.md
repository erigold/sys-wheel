# E2.3 — Validación de un mando USB genérico

## Fase A — Preparación

El operador identificó su mando Xbox Series S como **Microsoft Xbox Wireless Controller, modelo 1914**. Permaneció desconectado durante la preparación. El objetivo es observar una asignación individual a la VM de [E2.2](E2_2_USB_PASSTHROUGH.md), seguida de una lectura IN acotada si la interfaz está libre. El G923 queda excluido. [Ficha de Microsoft](https://www.xbox.com/en-US/accessories/controllers/xbox-wireless-controller)

| Evidencia de referencia | Valor esperado por USB-C |
|---|---|
| Identidad | `045e:0b12`, configuración 1, tres interfaces. La coincidencia se comprobará en la unidad del operador. |
| Única interfaz candidata | IF 0, altsetting activo 0, clase `ff:47:d0` (GIP), interrupt IN `0x82`, paquete máximo 64 bytes, `bInterval=4`. El descriptor también anuncia interrupt OUT `0x02`, excluido del ensayo. |
| Otras interfaces | IF 1 e IF 2 carecen de endpoints en altsetting 0. En altsetting 1 se documentan `0x03`/`0x83` y `0x04`/`0x84`, respectivamente. Ambas quedan fuera del ensayo. |
| Driver esperado | Linux `xpad` reconoce `045e:0b12` y puede iniciar tráfico GIP al abrir el dispositivo de entrada. `xone` es otro posible propietario. La clase USB de IF 0 es específica del fabricante. |

Las referencias de descriptores son observaciones de otras unidades. En el invitado `6.8.0-155-generic`, `modinfo` no encontró `xpad`, `xone` ni `xone_wired`, y el modalias GIP representativo no resolvió a un módulo. `usbhid` e `hid_generic` están disponibles. Los hubs virtuales tienen `interface_authorized_default=1`. La revisión de las reglas efectivas y de los datos de usb_modeswitch no halló coincidencias explícitas para `045e:0b12`. La comprobación del enlace de drivers en el evento real sigue siendo necesaria. [Descriptores comunitarios del 1914](https://github.com/univrsal/input-overlay/issues/246) · [Segunda observación del descriptor](https://github.com/medusalix/xow/issues/173) · [Identificación y arranque en xpad](https://github.com/torvalds/linux/blob/v6.8/drivers/input/joystick/xpad.c#L1410-L1450)

### Ensayos de preparación

- `utmctl usb list` devolvió una lista vacía. El inventario por sysfs vio únicamente los hubs virtuales `1d6b:0002` y `1d6b:0003`. La inspección de `/proc` no encontró procesos de captura o diagnóstico anteriores ni descriptores de `/dev/bus/usb` o `/dev/usbmon` abiertos en el invitado.
- Se preparó un inventario de descriptores y driver mediante sysfs, sin abrir dispositivos. Una captura de arranque de tres segundos en `usbmon0` y el monitor udev iniciaron y terminaron con los estados esperados. `tshark` abrió el pcapng vacío. `dumpcap` reportó cero registros y cero descartes. Se verificaron los hashes de los cinco archivos producidos por el colector.
- Se compiló el lector de prueba contra libusb 1.0.27 en el invitado. Se ejecutaron la consulta de versión y el caso de argumentos inválidos. La ruta de apertura, adquisición y lectura quedó sin ejecutar. El inventario, colector, lector y originales están en los directorios privados `e2.3-tools/` y `e2.3-evidence/` junto a la VM de E2.1.

### VMware Fusion como alternativa

Se identificó **VMware Fusion 26.0.1, build 25689522**. La aplicación y `vmware-usbarbitrator` instalados incluyen código ARM64. Los recursos de esa compilación muestran selección de destino y compatibilidad USB 2.0/3.2. En el arbitrador ARM64 se identificaron referencias a captura, liberación y reconexión por reenumeración. El inventario se obtuvo sin lanzar Fusion ni una VM. Estas referencias prueban presencia de las rutas de software. Su ejecución física en este Mac queda pendiente. [Documentación de Fusion](https://techdocs.broadcom.com/us/en/vmware-cis/desktop-hypervisors/fusion.html)

| Operación | UTM Apple Virtualization | VMware Fusion en Apple Silicon |
|---|---|---|
| Asignación | macOS concede acceso al accesorio a UTM y este lo entrega al xHCI virtual del invitado. Con una sola VM activa, la entrega puede ser automática tras la asignación. | El arbitrador distingue destino Mac, VM actual u otra VM. Ofrece confirmación por dispositivo y tipos de controlador virtual configurables. |
| Adquisición en Linux | libusb exige que Ubuntu haya enumerado el dispositivo y que IF 0 esté libre. | La asignación por el arbitrador solo entrega el dispositivo al invitado. La misma exclusividad de IF 0 seguiría dependiendo de Linux. |
| Desconexión | La acción sobre un accesorio individual en la barra USB lo separa del invitado. La asignación a la aplicación puede persistir. | La interfaz permite devolver el dispositivo al Mac. El arbitrador contiene rutas de liberación por reenumeración. |
| Reenumeración | Los eventos útiles son `remove` y `add` vistos en Linux y un handle nuevo. El estado previo a la entrega queda fuera de la captura del invitado. | La compilación contiene rutas explícitas de reenumeración en captura y liberación y callbacks de reconexión. Falta medir qué eventos, PID y tiempos llegan al invitado. |

UTM conserva la prioridad. La selección de controlador USB y la política de destino de Fusion permitirían probar una ruta de asignación distinta si UTM rechaza al accesorio. No hay ventaja demostrada para E2-A ni para adquirir la interfaz del G923. Si aparece una limitación atribuible a UTM, evaluar primero Fusion y solicitar autorización antes de instalar un segundo invitado. La enumeración inicial del G923 sigue reservada al plan de [Linux nativo auditado](E2_PROTOCOL.md#linux-capture-plan-pending-separate-review). [USB en UTM](https://docs.getutm.app/guest-support/sharing/usb/#macos-27-apple-backend)

## Gate físico para Fase B

1. Con autorización expresa, iniciar udev y `dumpcap` en `usbmon0` en el invitado, y confirmar ambos antes de pedir la conexión. El colector abre una ventana de **90 s** de captura completa en pcapng y mantiene el monitor udev cinco segundos más. El operador conecta solo el 1914 por un cable USB-C de datos y asigna solo ese accesorio a UTM. Los audífonos permanecen en macOS. Registrar las marcas de conexión y asignación y comprobar `045e:0b12`, ruta, bus, dirección y configuración mediante sysfs y libusb.
2. Revisar el prefijo capturado de la enumeración en Ubuntu antes de abrir el handle. Intentar `claim` exclusivamente para IF 0, alt 0, si está libre y presenta interrupt IN `0x82` de 64 bytes. Revalidar identidad y altsetting justo antes de abrir el handle. La herramienta permite `claim`, lecturas interrupt IN de hasta 64 bytes y liberación de la interfaz. El límite es de **20 lecturas de 250 ms** por adquisición y se detiene ante el primer resultado positivo o error distinto de timeout vacío. Aplicar también un plazo de ocho segundos al proceso completo, con un segundo de gracia antes de terminarlo. Si expira, registrar liberación incierta y detener la secuencia. El operador puede pulsar y soltar A una vez cuando se indique. Un timeout no prueba silencio y no habilita inicialización del mando.
3. Cerrar el handle después de liberar IF 0. Correlacionar las lecturas con URB del mismo bus, dirección y endpoint en la captura. Para la retirada y reconexión, observar `remove` y `add`, validar la identidad otra vez y readquirir con un handle nuevo si el recorrido anterior terminó limpiamente y sigue activa la captura. Cerrar y liberar el segundo handle. Guardar pcapng, eventos udev, códigos de retorno, longitudes, marcas y hashes fuera de Git. La reapertura demuestra recuperación de la sesión del invitado. El reinicio con el mando conectado queda fuera del ensayo propuesto.
4. Al terminar o ante un fallo, detener lecturas y usar solo la entrada del 1914 en la barra USB de UTM para separarlo del invitado. Confirmar `remove` o desaparición del dispositivo, retirar el cable del mando y verificar el cierre de monitores y descriptores. Conservar evidencia parcial. Detenerse si la entrada es ambigua o si aparece otro accesorio. El procedimiento deja los demás dispositivos en su destino actual. [Desconexión individual en UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Services/UTMAppleVirtualMachine.swift#L1307-L1314)

El 1914 incorpora actuadores. El ensayo no envía comandos OUT, de inicio GIP, vibración, cambio de configuración, altsetting ni reset. La enumeración automática de la pila USB puede incluir operaciones estándar EP0 en dirección OUT y reset de puerto. La captura del invitado comienza antes de la asignación y solo cubre su propia vista. macOS podría reclamar o inicializar el mando antes de ese punto. Si la restricción abarca también las operaciones automáticas de enumeración, el ensayo físico queda bloqueado en esta configuración. [Límite de usbmon](https://docs.kernel.org/usb/usbmon.html) · [Límite del passthrough](E2_2_USB_PASSTHROUGH.md#investigaciones-del-g923-y-decisión-del-entorno)

La API general de libusb advierte que liberar una interfaz puede llevarla a altsetting 0. En la implementación Linux consultada, libusb usa `USBFS_RELEASEINTERFACE` y el núcleo evita `SET_INTERFACE` si ya estaba en alt 0. Por eso se exige confirmar alt 0 y conservarlo durante la prueba. Si aparece un driver, una identidad o configuración distinta, una salida de protocolo en la traza observable, movimiento inesperado, fallos de captura, descartes o un cierre incierto, interrumpir sin forzar la adquisición ni repetir. [Backend Linux de libusb 1.0.27](https://github.com/libusb/libusb/blob/v1.0.27/libusb/os/linux_usbfs.c#L1517-L1529) · [Liberación en el núcleo Linux 6.8](https://github.com/torvalds/linux/blob/v6.8/drivers/usb/core/driver.c#L481-L499)

## Veredictos al cierre de Fase A

| Veredicto | Estado |
|---|---|
| Physical USB Assignment | PENDIENTE |
| libusb Interface Acquisition | PENDIENTE |
| Interrupt IN Read | PENDIENTE |
| usbmon Trace Integrity | PENDIENTE para el mando |
| Disconnect / Reconnect | PENDIENTE |
| USB Resource Release | PENDIENTE |
| E2.3 Overall | FASE A COMPLETA, FASE B PENDIENTE DE AUTORIZACIÓN |

`scripts/phase03 test` pasó las 69 pruebas Python y verificaciones de anfitrión y fixtures. Las pruebas de captura y liberación física, la ejecución de Fusion y el reinicio con accesorio quedan pendientes. **USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED. Phase 0.4 DEFERRED.** Una eventual captura funcional del 1914 se limita a UTM y Linux en esta combinación. [Gate de ciclo de vida](DMA_OWNERSHIP.md) · [Fases](../ROADMAP.md)

## Fase B — Primera sesión autorizada

Se iniciaron `udevadm monitor` y una captura de 90 segundos en `usbmon0` antes de pedir la conexión. macOS enumeró el mando 1914 por cable como `045e:0b12`. El operador confirmó que vio **Virtual Machine Accessories** y dejó el mando sin seleccionar para UTM. Durante la ventana de captura, `utmctl usb list` permaneció vacío en las comprobaciones y Ubuntu solo mostró sus dos hubs virtuales. Se detuvo el ensayo al vencer la ventana y se verificó la retirada del mando en el registro USB de macOS.

| Veredicto | Resultado de la sesión |
|---|---|
| Physical USB Assignment | PENDIENTE. Identidad confirmada en macOS. El paso de selección en UTM quedó incompleto. |
| libusb Interface Acquisition | NO EJECUTADA. No se abrió un handle del mando. |
| Interrupt IN Read | NO EJECUTADA. No se envió sondeo desde el lector. |
| usbmon Trace Integrity | PENDIENTE para el mando. El pcapng se decodificó con cero registros y `dumpcap` reportó cero descartes. Udev no registró `add` ni `remove` del mando. |
| Disconnect / Reconnect | Retirada confirmada en macOS. Sin reconexión en esta sesión. |
| USB Resource Release | Cierre de observadores y ausencia de descriptores de USB abiertos verificados en Ubuntu. Liberación de una interfaz física pendiente. |
| E2.3 Overall | PARTIAL. Enumeración física en macOS verificada, asignación a Ubuntu pendiente. |

Se conservaron el pcapng, los registros de `dumpcap` y udev, los inventarios y sus hashes SHA-256 fuera de Git. El siguiente intento en UTM debe completar la selección del 1914 con ambos monitores activos. Esta sesión todavía no aporta una comparación física con VMware Fusion. **USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED. Phase 0.4 DEFERRED.** [Gate de ciclo de vida](DMA_OWNERSHIP.md)

## Fase B — Segundo ensayo autorizado

La captura y udev estaban activos antes de conectar. Tras la selección en macOS, el mando apareció en `utmctl usb list` como `045e:0b12`. El intento de conexión de ese accesorio a la VM Ubuntu mediante `utmctl usb connect` devolvió `OSStatus -2700` y el mensaje «The USB device 'Controller (1:1)' is not supported for capture by virtual machines». Se detuvo la prueba de adquisición tras el rechazo. La retirada del mando se confirmó en macOS y la lista de accesorios de UTM volvió a quedar vacía.

| Veredicto | Resultado del segundo ensayo |
|---|---|
| Physical USB Assignment | FAIL en la combinación ensayada. El accesorio llegó a UTM y falló su entrega a Ubuntu. |
| libusb Interface Acquisition | NO EJECUTADA. El lector no abrió un handle. |
| Interrupt IN Read | NO EJECUTADA. |
| usbmon Trace Integrity | Pcapng legible con cero registros y cero descartes reportados. Udev tampoco registró eventos USB en el invitado. |
| Disconnect / Reconnect | Retirada confirmada en macOS. Reconexión detenida tras el rechazo. |
| USB Resource Release | Observadores cerrados y ausencia de descriptores USB abiertos verificada en Ubuntu. La liberación de interfaz física no se ejercitó. |
| E2.3 Overall | FAIL para passthrough del 1914 con UTM 5.0.9 y Apple Virtualization en la configuración probada. |

La traza, el error original de UTM y los hashes se conservaron fuera de Git. El rechazo justifica considerar primero la ruta de asignación USB de VMware Fusion en una comparación separada y autorizada. La compatibilidad de Fusion con este mando sigue sin probarse. **USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED. Phase 0.4 DEFERRED.** [Alternativa en Fusion](#vmware-fusion-como-alternativa)
