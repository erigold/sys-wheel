"""Check experimental ELF and NRO packaging plus linked service boundaries."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import subprocess


USB_DISCOVERY_CALLS = {
    "usbHsInitialize", "usbHsExit", "usbHsQueryAllInterfaces",
    "usbHsQueryAvailableInterfaces", "usbHsQueryAcquiredInterfaces",
    "usbHsCreateInterfaceAvailableEvent", "usbHsDestroyInterfaceAvailableEvent",
}
HDLS_CALLS = {
    "hiddbgInitialize", "hiddbgExit", "hiddbgAttachHdlsWorkBuffer",
    "hiddbgAttachHdlsVirtualDevice", "hiddbgIsHdlsVirtualDeviceAttached",
    "hiddbgSetHdlsState", "hiddbgDetachHdlsVirtualDevice", "hiddbgReleaseHdlsWorkBuffer",
}
PM_CALLS = {
    "pmdmntInitialize", "pmdmntExit", "pmdmntGetApplicationProcessId", "pmdmntGetProgramId",
    "pminfoInitialize", "pminfoExit", "pminfoGetProgramId", "pmshellInitialize", "pmshellExit",
}
PROBES = ("usb-discovery", "hdls", "application-context", "fixture-hdls")


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def verify(folder, name):
    elf = folder / (name + ".elf")
    nro = folder / (name + ".nro")
    elf_header = elf.read_bytes()[:64]
    check(elf_header[:6] == b"\x7fELF\x02\x01"
          and struct.unpack_from("<HH", elf_header, 16) == (3, 183),
          "Expected a little-endian AArch64 PIE")

    data = nro.read_bytes()
    check(len(data) >= 0x80 and data[0x10:0x14] == b"NRO0", "Missing NRO0 header")
    version, code_end = struct.unpack_from("<II", data, 0x14)
    check(version == 0 and 0x80 <= code_end <= len(data) - 0x38, "Invalid NRO bounds")
    segments = [struct.unpack_from("<II", data, off) for off in (0x20, 0x28, 0x30)]
    end = 0
    for offset, size in segments:
        check(offset == end and size > 0 and size % 0x1000 == 0, "Invalid NRO segment")
        end += size
    check(end == code_end and data[code_end:code_end + 4] == b"ASET", "Invalid asset offset")
    assets = struct.unpack_from("<6Q", data, code_end + 8)
    check(assets == (0, 0, 0x38, 0x4000, 0, 0), "Expected a single NACP asset")
    check(len(data) == code_end + 0x38 + 0x4000, "Invalid NACP size")
    expected_title = ("sys-wheel 0.3 - " + name).encode() + b"\x00"
    check(data[code_end + 0x38:].startswith(expected_title), "Unexpected application title")

    sdk = os.getenv("DEVKITPRO", "/opt/devkitpro")
    kit = Path(os.getenv("DEVKITA64", sdk + "/devkitA64"))
    nm = kit / "bin/aarch64-none-elf-nm"
    check(not subprocess.check_output([nm, "-u", elf]).strip(), "Unresolved ELF symbols")
    symbols = {line.split()[-1] for line in
               subprocess.check_output([nm, "--defined-only", elf], text=True).splitlines()}
    usb_calls = {s for s in symbols if s.startswith(("usbHs", "usbDs", "usbComms"))}
    check(usb_calls == (USB_DISCOVERY_CALLS if name == "usb-discovery" else set()),
          f"Unexpected linked USB surface {sorted(usb_calls)}")
    # libnx argvSetup links nxlinkSetup to parse an optional argv suffix.
    check(not any(s.startswith(("socketInitialize", "nifmInitialize", "nxlinkStdio"))
                  or s in {"socket", "connect", "listen", "accept", "bind"}
                  for s in symbols), "Unexpected linked network surface")
    hdls_calls = {s for s in symbols if s.startswith("hiddbg")}
    check(hdls_calls == (HDLS_CALLS if name in ("hdls", "fixture-hdls") else set()),
          f"Unexpected linked HDLS surface {sorted(hdls_calls)}")
    pm_calls = {s for s in symbols if s.startswith(("pmdmnt", "pminfo", "pmshell"))}
    check(pm_calls == (PM_CALLS if name == "application-context" else set()),
          f"Unexpected linked PM surface {sorted(pm_calls)}")
    print(f"{name}: verified {len(data)} NRO bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    subprocess.run([kit / "bin/aarch64-none-elf-size", elf], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("probes", nargs="+", choices=PROBES)
    args = parser.parse_args()
    for probe in args.probes:
        verify(args.build, probe)
