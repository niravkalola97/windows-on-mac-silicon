#!/usr/bin/env python3
"""Makes the startup file of W18-MACBOOK-ALONE.md from our aura build and the M6 firmware, as files
only, and checks it: aura's own payload code, run here on the finished file, must give back exactly
the firmware that was packed.
Usage: m6/venv/bin/python tools/w18/make_stick_file.py NEW_EMPTY_FOLDER"""
import gzip, hashlib, subprocess, sys, tempfile
from pathlib import Path

M6 = Path(__file__).resolve().parents[2] / "m6"
BUILD = M6 / "build/aura/standalone-usb-memory/build"
FIRMWARE = M6 / "build/mu/j804/76db83f7dcf87f401565a5153e3014ecc9f67797/artifacts/J804MACBOOKPRO2026_EFI.fd"
FIRMWARE_SHA = "9a547f4ad7e7319996ec61518d0c87c63967f906b34f7928e0da1a44367ed36c"
NM = "/opt/homebrew/opt/llvm@22/bin/llvm-nm"


def need(ok, text):
    print(("ok    " if ok else "WRONG ") + text)
    if not ok:
        sys.exit(1)


out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
need(not any(out.glob("aura-stick*")), f"{out} has no startup file yet")
aura, firmware = (BUILD / "aura.bin").read_bytes(), FIRMWARE.read_bytes()
need(hashlib.sha256(firmware).hexdigest() == FIRMWARE_SHA, "the firmware is the one built and checked in W14")
need("#define WINDOWS_STICK_START" in (BUILD / "build_cfg.h").read_text(), "aura is the build without SSD use")
names = subprocess.run([NM, BUILD / "aura-raw.elf"], capture_output=True, text=True, check=True).stdout
start = next(int(l.split()[0], 16) for l in names.splitlines() if l.endswith(" _payload_start"))
need(start == len(aura), f"aura looks for the firmware right behind itself ({start:#x})")

packed = bytearray(gzip.compress(firmware, 9, mtime=0))
packed[9] = 255  # the "made on" field, which differs between Python versions; nothing reads it
raw = aura + packed
raw += bytes(-len(raw) % 0x4000 + 0x4000)  # zeros end the list of payloads
(out / "aura-stick.bin").write_bytes(raw)
padded = out / "aura-stick-padded.macho"
subprocess.run([sys.executable, "-B", M6 / "aura/tools/macho_boot_object.py", "--execute-window",
                out / "aura-stick.bin", padded], check=True)
seen = subprocess.run(["kmutil", "inspect", "-z", "-B", padded, "--show-mach-boot-properties"],
                      capture_output=True, text=True)
need("kcbz : 0\n" in seen.stdout + seen.stderr, "Apple's tool accepts the format (kcbz 0)")

whole = padded.read_bytes()
at = whole.find(raw[:0x4000])
need(whole[at:at + len(raw)] == raw, "the padded file carries all of it unchanged")
sys.dont_write_bytecode = True
sys.path.insert(0, str(M6 / "aura/tests/python"))
import test_windows_stick_start as stick  # noqa: E402


class Folders:
    def mktemp(self, name):
        return Path(tempfile.mkdtemp(prefix=name))


host = getattr(stick.payload_host, "__wrapped__", None) or stick.payload_host._get_wrapped_function()
program, work = host(Folders()), Folders().mktemp("start")
(work / "file.bin").write_bytes(whole[at + start:at + start + (16 << 20)])
subprocess.run([program, work / "file.bin"], cwd=work, capture_output=True, env={"ASAN_OPTIONS": "detect_leaks=0"})
need((work / "started.bin").read_bytes() == firmware, "aura's own code unpacks exactly that firmware and starts it")
for f in (padded, out / "aura-stick.bin"):
    print(hashlib.md5(f.read_bytes()).hexdigest(), f.name)
