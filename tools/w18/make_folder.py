"""Makes the folder for the second computer. Runs on the MacBook; starts nothing.

    m6/venv/bin/python tools/w18/make_folder.py OUTPUT --stub copy.stub --ram RAM.img --layer aura.bin
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
M6 = HERE.parents[1] / "m6"
MU = M6 / ("build/mu/j804/76db83f7dcf87f401565a5153e3014ecc9f67797/artifacts/"
           "J804MACBOOKPRO2026_EFI.fd")
MU_SHA256 = "9a547f4ad7e7319996ec61518d0c87c63967f906b34f7928e0da1a44367ed36c"
RAM_OFFSET = 0x1e00000  # where this firmware looks for the small Windows
sys.path.insert(0, str(HERE))
import w18  # noqa: E402

SECRET = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----")


def secrets(folder):
    """Private keys must never leave the MacBook: by name, by content, and by comparison."""
    ours = {w18.sha256(p) for p in (M6 / "signing/private").rglob("*") if p.is_file()}
    found = []
    for path in folder.rglob("*"):
        if path.is_file():
            if path.suffix.lower() in (".key", ".pfx", ".p12", ".pem") or w18.sha256(path) in ours:
                found.append(path)
            elif path.stat().st_size < 1 << 20 and SECRET.search(path.read_bytes()):
                found.append(path)
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    for name in ("stub", "ram", "layer"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True)  # refuses to overwrite

    skip = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")
    shutil.copytree(M6 / "aura/proxyclient", out / "proxyclient", ignore=skip)
    packages = M6 / "venv/lib/python3.12/site-packages"
    for name in ("construct", "serial", "construct-2.10.70.dist-info", "pyserial-3.5.dist-info"):
        shutil.copytree(packages / name, out / "addons" / name, ignore=skip)
    shutil.copytree(M6 / "aura/LICENSES", out / "licenses")
    shutil.copy(M6 / "aura/LICENSE", out / "licenses/LICENSE")
    for source, name in ((HERE / "w18.py", "w18.py"), (HERE / "READ-ME-FIRST.md", "READ-ME-FIRST.md"),
                         (args.stub, "copy.stub"), (args.layer, "aura.bin"), (MU, "Mu.fd"),
                         (args.ram, "windows-ram.img")):
        shutil.copy(source, out / name)
    assert w18.sha256(out / "Mu.fd") == MU_SHA256, "not the firmware that was checked in W14"

    (out / "profile.json").write_text(json.dumps({
        "schema": "aura.windows.boot.v1", "name": "w18-first-windows-start",
        "target": {"chip_id": "0x8152", "model": "Mac18,1"},
        "mu": {"path": "Mu.fd", "sha256": MU_SHA256, "entry_offset": "0x0"},
        "append": [{"path": "windows-ram.img", "sha256": w18.sha256(out / "windows-ram.img"),
                    "offset": hex(RAM_OFFSET)}],
        "framebuffer": "bgra-shadow", "guest_compatibility": "t8152-pmu-undef",
        "internal_storage": "blocked", "usb": "disabled", "n1": "disabled", "mtp": "disabled",
        "cpufreq": "disabled", "serial": "capture"}, indent=1) + "\n")
    w18.write_list(out)
    assert not secrets(out), f"private keys in the folder: {secrets(out)}"
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print(f"{out}: {size / 1e6:.0f} MB, no private keys")
    # The check as the second computer runs it: Apple's Python, no compiler, no other add-ons.
    sys.exit(subprocess.run(["/usr/bin/python3", "-E", "-s", str(out / "w18.py"), "check"],
                            env={"PATH": "/usr/bin:/bin"}).returncode)


if __name__ == "__main__":
    main()
