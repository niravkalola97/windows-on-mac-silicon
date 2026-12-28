#!/usr/bin/env python3
"""Put Microsoft's start files for Windows on a USB stick (W18, part 2 of the MacBook-alone way).

    fill_stick.py show disk20
    fill_stick.py fill disk20 "NAME" SIZE_IN_BYTES FOLDER_OF_MICROSOFTS_DOWNLOAD

fill ERASES the stick. NAME and SIZE are what the owner said yes to; if the disk under that
number is any other, nothing happens. Only FAT is used, because our firmware reads nothing else.
"""
import fcntl
import hashlib
import plistlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

LABEL = "WINSTICK"
SMALLEST, BIGGEST = 1_000_000_000, 260_000_000_000
NEEDED = ("efi/boot/bootaa64.efi", "efi/microsoft/boot/bcd", "boot/boot.sdi", "sources/boot.wim")
NOT_OURS = ("My Passport", "Ex Volume")
FACTS = ("DeviceIdentifier", "ParentWholeDisk", "WholeDisk", "Internal", "BusProtocol", "VirtualOrPhysical",
         "MediaName", "Size", "WritableMedia")


def run(*command):
    done = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL)
    if done.returncode:
        raise SystemExit(f"STOPPED: {' '.join(command[:2])}: {(done.stderr or done.stdout).decode().strip()}")
    return done.stdout


def look(disk):
    """What macOS says about a disk, and about the parts on it. Changes nothing."""
    info = plistlib.loads(run("diskutil", "info", "-plist", disk))
    listed = plistlib.loads(run("diskutil", "list", "-plist", disk))["AllDisksAndPartitions"]
    parts = [p for d in listed if d["DeviceIdentifier"] == disk for p in d.get("Partitions", [])]
    return info, parts


def refuse(info, parts, name, size, practice=False):
    """The reason why this disk may not be erased, or None."""
    missing = [fact for fact in FACTS if info.get(fact) is None]
    if missing:
        return f"macOS doesn't say enough about this disk: {', '.join(missing)}"
    if info["Internal"] and not practice:
        return "this disk is inside the Mac"
    if not info["WholeDisk"] or info["ParentWholeDisk"] != info["DeviceIdentifier"]:
        return "this is not a whole disk"
    if practice:
        if info["BusProtocol"] != "Disk Image":
            return "practice is for disk images only"
    elif info["BusProtocol"] != "USB" or info["VirtualOrPhysical"] != "Physical":
        return "this is not a real USB disk"
    if not info["WritableMedia"]:
        return "this disk can't be written"
    if info["MediaName"] != name or info["Size"] != size:
        return "this is not the disk that was confirmed"
    if info["Size"] < SMALLEST:
        return "this disk is too small"
    if info["Size"] > BIGGEST:
        return "this disk is too big for a stick"
    for part in parts:
        if part.get("Content", "").startswith("Apple_") or part.get("VolumeName") in NOT_OURS:
            return f"there is a Mac or backup disk on it: {part.get('VolumeName') or part['Content']}"
    return None


def wanted(source):
    """Everything outside 'sources', and from 'sources' only the small Windows that starts first."""
    files = {p.relative_to(source).as_posix() for p in Path(source).rglob("*") if p.is_file()}
    return sorted(f for f in files if not f.startswith("sources/") or f == "sources/boot.wim")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        fcntl.fcntl(f, fcntl.F_NOCACHE, 1)      # read the stick, not the Mac's memory
        while block := f.read(4 << 20):
            h.update(block)
    return h.digest()


def compare(source, stick):
    source, stick = Path(source), Path(stick)
    names, problems = wanted(source), []
    for name in names:
        if not (stick / name).is_file():
            problems.append(f"{name}: missing")
        elif digest(stick / name) != digest(source / name):
            problems.append(f"{name}: different")
    known = {n.lower() for n in names}
    for p in sorted(stick.rglob("*")):
        name = p.relative_to(stick).as_posix()
        if p.is_file() and not name.startswith(".") and name.lower() not in known:     # .x: macOS' own notes
            problems.append(f"{name}: not Microsoft's")
    return problems


def mount_point(disk):
    _, parts = look(disk)
    if [(p.get("Content"), p.get("VolumeName")) for p in parts] != [("DOS_FAT_32", LABEL)]:
        raise SystemExit("STOPPED: the stick doesn't look as it should after the erase")
    part = parts[0]["DeviceIdentifier"]
    run("diskutil", "mount", part)
    return plistlib.loads(run("diskutil", "info", "-plist", part))["MountPoint"]


def fill(disk, name, size, source, practice=False, eject=True):
    source = Path(source)
    lost = [n for n in NEEDED if not (source / n).is_file()]
    if lost:
        raise SystemExit(f"STOPPED, nothing erased: the download lacks {', '.join(lost)}")
    info, parts = look(disk)
    reason = refuse(info, parts, name, size, practice)
    if reason:
        raise SystemExit(f"STOPPED, nothing erased: {reason}")

    start = time.time()
    print(f"Erasing {disk}, {name}, {size:,} bytes", flush=True)
    run("diskutil", "eraseDisk", "FAT32", LABEL, "MBRFormat", disk)
    stick = Path(mount_point(disk))
    (stick / ".metadata_never_index").touch()
    names = wanted(source)
    print(f"Copying {len(names)} files, {sum((source / n).stat().st_size for n in names) / 1e6:.0f} MB", flush=True)
    for n in names:
        (stick / n).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / n, stick / n)

    run("diskutil", "unmountDisk", disk)        # so that everything is written, and read back from the stick
    stick = Path(mount_point(disk))
    problems = compare(source, stick)
    run("diskutil", "verifyVolume", str(stick))
    if problems:
        raise SystemExit("STOPPED, the stick is not right:\n  " + "\n  ".join(problems))
    print(f"All {len(names)} files read back from the stick and the same as Microsoft's ({time.time() - start:.0f} s)")
    if eject:
        run("diskutil", "eject", disk)
        print("Ejected. The stick can be taken out.")


def show(disk):
    info, parts = look(disk)
    print(f"{disk}: {info.get('MediaName')}, {info['Size']:,} bytes, {info.get('BusProtocol')}")
    for p in parts:
        print(f"  {p['DeviceIdentifier']}: {p.get('Content')}, name {p.get('VolumeName')!r}, {p['Size']:,} bytes, "
              f"at {p.get('MountPoint')}")
    reason = refuse(info, parts, info.get("MediaName"), info["Size"])
    print("  may be used after a yes" if reason is None else f"  not usable: {reason}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "show":
        show(sys.argv[2])
    elif len(sys.argv) == 6 and sys.argv[1] == "fill":
        fill(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
    else:
        raise SystemExit(__doc__)
