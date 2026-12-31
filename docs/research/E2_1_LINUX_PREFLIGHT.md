# E2.1 — Preparación y preflight de Linux

La autorización de E2.1 cubrió provisión local y comprobaciones del invitado con el G923 desconectado. El [plan E2.0](E2_PROTOCOL.md#linux-capture-plan-pending-separate-review) sigue siendo la referencia para la evaluación física. **USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED.** [Gate de ciclo de vida](DMA_OWNERSHIP.md) · [Fase](../phases/PHASE_0_3.md)

## Resultados del 31 de diciembre de 2026

| Veredicto | Estado | Evidencia y alcance |
|---|---|---|
| Linux Environment | PASS | Ubuntu 24.04.5 LTS ARM64, kernel `6.8.0-155-generic`, cuatro vCPU, 4 GiB asignados, disco virtual de 40 GiB y `multi-user.target`. El marcador de disco y la captura conservaron sus hashes tras un reinicio y un arranque en frío de UTM. |
| SSH Automation | PASS | Codex ejecutó comandos por lotes como `ubuntu` desde macOS antes y después de ambos arranques. La clave Ed25519 del servidor se fijó desde la consola serie. La configuración efectiva deshabilita contraseña, autenticación interactiva y acceso de root. |
| Linux Development Tools | PASS | Instalación APT verificada. CMake compiló y enlazó un ejecutable C y otro C++ contra libusb. Ambos ejecutaron `libusb_get_version()` sin abrir dispositivos. Git inicializó un repositorio temporal y Python confirmó ARM64. |
| usbmon Availability | PASS | `usbmon` persistió tras reiniciar. `tcpdump` y `dumpcap` enumeraron `usbmon0`–`usbmon2`. Una captura binaria de cinco segundos en `usbmon1` dio 66 registros decodificados del hub raíz virtual 001:001, con cero descartes reportados. El SHA-256 del pcapng coincidió en Linux y macOS. |
| USB Passthrough Readiness | PARTIAL | UTM y macOS admiten asignación USB individual. Linux reconoció el controlador xHCI virtual y dos hubs raíz. `utmctl usb list` devolvió una lista vacía. La asignación de periféricos físicos queda sin probar. |
| E2-A Physical Capture Readiness | NO-GO | Faltan la cobertura anterior a la asignación al invitado y un host auditado con el bloqueo predeterminado de interfaces efectivo antes de conectar. |

El Mac ARM64 dispone de 16 GiB, 10 CPU lógicas y soporte de virtualización por hardware. Se usó UTM gratuito 5.0.9 (publicación `v5.0.9-2`) en macOS 27.3, con Apple Virtualization, UEFI, red compartida NAT sin redirección de puertos y consola serie PTTY. La imagen persistente raw dispersa ocupó 2.5 GiB en APFS después de la instalación. Se usaron `qemu-img` y `gpgv` de Homebrew para preparar y verificar medios. [Publicación y firma de UTM](https://github.com/utmapp/UTM/releases/tag/v5.0.9-2)

| Herramienta | Versión observada |
|---|---|
| Git | 2.43.0, paquete `1:2.43.0-1ubuntu7.5` |
| Python | 3.12.3 |
| GCC y G++ | 13.3.0 |
| CMake y GNU Make | 3.28.3 y 4.3 |
| pkg-config y libusb | 1.8.1 y 1.0.27 |
| usbutils | 017 |
| tcpdump y libpcap | 4.99.4 y 1.10.4 |
| dumpcap, tshark y capinfos | 4.2.2 |
| OpenSSH Server | `1:9.6p1-3ubuntu13.20` |

## Acceso y recuperación

Desde macOS, `ssh` es el lanzador local de E2.1. Busca la IPv4 de la VM con `utmctl` y usa como respaldo la última dirección verificada. La clave de host fijada se exige incluso si cambia la dirección. La clave de cliente es dedicada y vive en `~/.ssh`. La VM, el medio de arranque inicial y la evidencia se guardan fuera de Git.

```sh
e21="$HOME/Library/Application Support/sys-wheel/e2.1"
utmctl="$HOME/Applications/UTM.app/Contents/MacOS/utmctl"
"$utmctl" status sys-wheel-e21
"$e21/ssh" 'uname -m && uname -r'
```

1. Si UTM indica `stopped`, ejecutar `"$utmctl" start sys-wheel-e21`. Esperar al inicio de SSH. UTM debe permanecer en ejecución y macOS debe tener una sesión de usuario. [Modo headless](https://docs.getutm.app/advanced/headless/)
2. Si la búsqueda de IP falla, revisar `"$utmctl" ip-address sys-wheel-e21`, el adaptador Shared Network y la consola serie. El comando de UTM para Apple Virtualization busca esta VM por la MAC del adaptador en la caché ARP. Tras verificar la identidad del invitado, actualizar `last-verified-ip` con su IPv4 si hace falta. [Implementación de UTM](https://github.com/utmapp/UTM/blob/v5.0.9-2/Scripting/UTMScriptingVirtualMachineImpl.swift#L510-L545)
3. Ante un cambio de clave de host, revisar primero el paquete `.utm` y el identificador de la VM. Obtener la clave nueva desde su consola serie en una reprovisión controlada antes de actualizar `known_hosts`. La cuenta de consola queda sin contraseña. Usar una copia de la VM o el medio de recuperación cuando falte acceso SSH. [Consola serie](https://docs.getutm.app/advanced/serial/)
4. Para respaldar o restaurar, apagar con `"$e21/ssh" 'sudo -n systemctl poweroff'` y esperar `stopped`. Conservar el paquete `.utm` completo, incluidas variables UEFI y disco, junto con los materiales de acceso en almacenamiento privado. Al copiar, preservar los huecos del disco disperso o reservar espacio para su tamaño lógico. Abrir la copia desde UTM con la instancia original detenida y comprobar la clave de host y un archivo conocido por SSH.

El comando siguiente reproduce el acceso directo una vez fijada la clave de host en `"$e21/known_hosts"` con el alias `sys-wheel-e21`.

```sh
ip=$("$utmctl" ip-address sys-wheel-e21)
test -n "$ip" && /usr/bin/ssh -F /dev/null -i "$HOME/.ssh/sys-wheel-e21-ed25519" \
  -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=5 \
  -o StrictHostKeyChecking=yes -o GlobalKnownHostsFile=/dev/null \
  -o "UserKnownHostsFile=\"$e21/known_hosts\"" -o HostKeyAlias=sys-wheel-e21 \
  -o HostKeyAlgorithms=ssh-ed25519 "ubuntu@$ip" 'uname -r'
```

## Reprovisión del invitado

1. Obtener `UTM.dmg` de la publicación oficial. Verificar su SHA-256 publicado, `xcrun stapler validate UTM.dmg` y `spctl -a -vv` sobre la aplicación instalada. El firmante observado fue Turing Software, LLC (`WDNLXAD4W8`). Instalar en `~/Applications`. Atender confirmaciones de macOS de forma interactiva si aparecen. [Instalación de UTM](https://docs.getutm.app/installation/macos/)
2. Obtener `ubuntu-24.04-server-cloudimg-arm64.img` del build Canonical `20261213`. Verificar la firma de `SHA256SUMS` con la huella de Canonical `D2EB44626FDDC30B513D5BB71A5D6C4C7DB87C81`, y comprobar el SHA-256 de la imagen `ea34206e23c020547e9545654f3ac9369bfd6e02b5d29e0686b143a14cbe73a7`. [Imagen de Ubuntu](https://cloud-images.ubuntu.com/releases/noble/release-20261213/) · [Verificación de Canonical](https://documentation.ubuntu.com/public-images/public-images-how-to/verify-image-checksum/)
3. Preparar el disco en una ruta privada con `qemu-img convert -f qcow2 -O raw -S 4k ubuntu-24.04-server-cloudimg-arm64.img ubuntu.raw` y `qemu-img resize -f raw ubuntu.raw 40G`. Crear una VM de Linux para Apple Virtualization con UEFI, cuatro vCPU y 4096 MiB. Importar el raw como disco VirtIO de escritura. Usar Shared Network, quitar la pantalla, añadir una consola PTTY y deshabilitar carpetas compartidas y portapapeles. [Ajustes de Apple Virtualization](https://docs.getutm.app/settings-apple/settings-apple/)
4. Preparar una clave dedicada de cliente Ed25519 y una semilla NoCloud con `meta-data` y `user-data`. En `meta-data` usar un `instance-id` único y `local-hostname: sys-wheel-e21`. Usar `#cloud-config`, `users: [default]`, `disable_root: true`, `ssh_pwauth: false` y `ssh_authorized_keys` con la parte pública del cliente. Con `write_files`, crear `/etc/ssh/sshd_config.d/00-sys-wheel-e21.conf` con `PasswordAuthentication no`, `KbdInteractiveAuthentication no` y `PermitRootLogin no`. Con `runcmd`, escribir `/etc/ssh/ssh_host_ed25519_key.pub` en `/dev/hvc0`. Crear el medio con `hdiutil makehybrid -iso -joliet -default-volume-name cidata -o cidata.iso SEED_DIR` y adjuntarlo como segundo disco VirtIO de solo lectura. [NoCloud](https://docs.cloud-init.io/en/latest/reference/datasources/nocloud.html)
5. Arrancar y leer la PTTY del invitado antes de que termine `cloud-init`. El comando `osascript -e 'tell application id "com.utmapp.UTM" to get address of serial port 1 of virtual machine "sys-wheel-e21"'` devuelve su dispositivo local. Fijar la clave pública Ed25519 leída de esa consola en `known_hosts` con `sys-wheel-e21` como primer campo. Verificar SSH y el final de `cloud-init`. Ejecutar los comandos siguientes en el invitado y comprobar `systemctl get-default` y `sudo sshd -T`.

```sh
sudo systemctl set-default multi-user.target
sudo apt-get -o APT::Update::Error-Mode=any update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  git python3 gcc g++ make cmake pkg-config libusb-1.0-0-dev usbutils tcpdump tshark
```

### Módulo de captura

La configuración de la imagen cloud declara `CONFIG_USB_MON=m`. En la prueba inicial, `modinfo usbmon` confirmó que faltaba el archivo. El módulo vive en `linux-modules-extra-6.8.0-155-generic` versión `6.8.0-155.155`. Se extrajo únicamente `usbmon.ko.zst` del paquete autenticado por APT, se verificaron nombre, `vermagic` y la presencia de la firma del kernel, y se instaló bajo `updates/sys-wheel-e21/` para ese kernel. En un cambio de kernel repetir la comprobación y, si falta el módulo, usar el paquete de la versión exacta del kernel nuevo.

Ejecutar el siguiente bloque en un directorio temporal vacío del invitado con APT actualizado y shell Bash.

```bash
set -euo pipefail
kernel=$(uname -r)
version=$(dpkg-query -W -f='${Version}' "linux-modules-$kernel")
apt-get download "linux-modules-extra-$kernel=$version"
deb=$(find . -maxdepth 1 -name "linux-modules-extra-$kernel*.deb" -print -quit)
test "$(dpkg-deb -f "$deb" Package)" = "linux-modules-extra-$kernel"
test "$(dpkg-deb -f "$deb" Version)" = "$version"
dpkg-deb --fsys-tarfile "$deb" | tar -tf - > members.txt
member=$(awk '/\/drivers\/usb\/mon\/usbmon\.ko\.zst$/ { print; found++ } END { exit found!=1 }' members.txt)
module=${member##*/}
dpkg-deb --fsys-tarfile "$deb" | tar -xOf - "$member" > "$module"
test "$(modinfo -F name "./$module")" = usbmon
test "$(modinfo -F vermagic "./$module" | awk '{print $1}')" = "$kernel"
test -n "$(modinfo -F signer "./$module")"
sudo install -D -m 0644 "$module" "/lib/modules/$kernel/updates/sys-wheel-e21/$module"
sudo depmod -a "$kernel"
sudo modprobe usbmon
printf 'usbmon\n' | sudo tee /etc/modules-load.d/sys-wheel-e21-usbmon.conf >/dev/null
sudo dumpcap -D
```

## Inventario USB y alcance de la captura

- `xhci_hcd` y `usbcore` están integrados. `xhci_pci` y `usbmon` se observaron cargados. `usbhid` y `hid_generic` están disponibles, y `usbhid` figura en el initramfs. Los módulos buscados de Logitech, xpad, xone y Xbox GIP no tenían entrada en `modinfo`. Los dos hubs raíz tienen autorización predeterminada de dispositivo e interfaz igual a `1`.
- Se enumeraron 104 reglas efectivas mediante nombre, precedencia y hash en `/usr/lib`, `/usr/local/lib`, `/run` y `/etc` bajo `udev/rules.d`. La imagen incluye `usb-modeswitch`, su paquete de datos y la unidad estática `usb_modeswitch@.service`. La regla y los datos contienen `046d:c261`. La revisión textual específica de `C26D`, `C26E`, `G923` y `046d` no identificó una coincidencia con los dos PID del G923. Queda pendiente un control efectivo de enlazado y de automatizaciones antes de cualquier conexión. [Política de autorización USB](https://docs.kernel.org/usb/authorization.html)
- La prueba de captura usó `sudo dumpcap -i usbmon1 -s 0 -a duration:5 -w -` con redirección a un pcapng privado. `lsusb -v -s 001:001` generó consultas al hub virtual, identificado antes de capturar. `capinfos` confirmó encapsulado USB Linux y `tshark` confirmó el bus y la dirección de cada registro. [dumpcap](https://www.wireshark.org/docs/man-pages/dumpcap.html)
- Apple Virtualization en macOS 27 asigna cada accesorio a UTM y luego al invitado. El kernel invitado observa URB del controlador virtual. Las operaciones previas del host y el tráfico durante la reasignación quedan fuera de esa vista. La reasignación puede alterar reset, temporización, desconexión y reenumeración. `usbmon` registra solicitudes del host Linux al HCD. Para observar tokens, NAK y cronología del enlace físico hace falta instrumentación de bus. [USB en UTM](https://docs.getutm.app/guest-support/sharing/usb/) · [usbmon](https://docs.kernel.org/usb/usbmon.html)

Usar la VM para desarrollo ARM64, pruebas del toolchain y análisis offline. Para E2-A, preparar un host Linux nativo aislado, preferentemente x86-64, con un puerto directo y la política revisada antes de la conexión. La necesidad es controlar el host que enumera y registrar desde antes de conectar. Un Linux ARM64 nativo también podría satisfacer ese requisito si reúne la misma evidencia. La conexión física requiere autorización separada. [Criterios de E2.0](E2_PROTOCOL.md#interpretation-and-acceptance)

Las evidencias originales, incluida la captura de prueba, se conservan en `evidence/` del directorio local de E2.1. `scripts/phase03 test` pasó con 69 pruebas Python y sus comprobaciones de anfitrión y fixtures. La validación de E2.1 termina antes de una asignación física, sin una sesión Switch ni mediciones de runtime residente. [Estrategia de pruebas](../TEST_STRATEGY.md)
