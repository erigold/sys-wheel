#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
umask 077
phase_check=$(mktemp -d)
trap 'rm -r "$phase_check"' EXIT
probes=experiments/switch-feasibility

printf 'UTC %s\n' "$(date -u +%FT%TZ)"
sw_vers
uname -m
sysctl -n hw.model machdep.cpu.brand_string
python3 --version
make --version | sed -n '1p'
clang --version
dkp-pacman -Q pacman devkitA64 devkita64-gcc devkita64-binutils devkita64-newlib devkita64-rules libnx switch-tools

export PYTHONPATH=tools/macos-capture
manifest=tests/fixtures/g923-xbox/manifest.json
verifier=tests/characterization/verify_fixtures.py
shasum -a 256 "$manifest" "$verifier"
python3 -B "$verifier" "$manifest" > "$phase_check/replay-a"
python3 -B "$verifier" "$manifest" > "$phase_check/replay-b"
cmp "$phase_check/replay-a" "$phase_check/replay-b"
cat "$phase_check/replay-a"
printf 'Deterministic fixture verification output\n'
shasum -a 256 "$phase_check/replay-a"
python3 -B -m unittest discover -s tests/characterization -v
(
    cd evidence/phase-0.2/20261230T002755Z
    shasum -a 256 -c final-session.sha256
)

make -s -C "$probes" OUT="$phase_check/build-a" all
make -s -C "$probes" OUT="$phase_check/build-b" all
for probe in usb-discovery hdls application-context; do
    cmp "$phase_check/build-a/$probe.elf" "$phase_check/build-b/$probe.elf"
    cmp "$phase_check/build-a/$probe.nro" "$phase_check/build-b/$probe.nro"
    printf 'Byte-identical double build of %s ELF and NRO\n' "$probe"
done
python3 -B "$probes/verify_build.py" "$phase_check/build-a" usb-discovery hdls application-context
clang -std=c11 -Wall -Wextra -Werror -g -fsanitize=address,undefined \
    -Itests/switch-feasibility -I"$probes/common" -I"$probes/hdls" \
    tests/switch-feasibility/hdls_session.c "$probes/hdls/session.c" -o "$phase_check/hdls-session"
"$phase_check/hdls-session"
PYTHONPATH="$probes" python3 -B -m unittest discover -s tests/switch-feasibility -v
