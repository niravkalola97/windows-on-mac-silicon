"""Tests for fill_stick.py. No real disk is ever written: the real ones are only looked up,
and the full run uses a disk image file.

    m6/venv/bin/python -m pytest -q tools/w18/test_fill_stick.py
"""
import os
import plistlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import fill_stick as fs  # noqa: E402

STICK = {"DeviceIdentifier": "disk20", "ParentWholeDisk": "disk20", "WholeDisk": True, "Internal": False,
         "BusProtocol": "USB", "VirtualOrPhysical": "Physical", "MediaName": "Ultra", "Size": 32_000_000_000,
         "WritableMedia": True}
PARTS = [{"Content": "DOS_FAT_32", "VolumeName": "OLD"}]


def test_a_confirmed_stick_is_accepted():
    assert fs.refuse(STICK, PARTS, "Ultra", 32_000_000_000) is None


@pytest.mark.parametrize("change, word", [
    ({"Internal": True}, "inside"),
    ({"WholeDisk": False}, "whole"),
    ({"ParentWholeDisk": "disk3"}, "whole"),
    ({"BusProtocol": "Apple Fabric"}, "USB"),
    ({"BusProtocol": "Disk Image"}, "USB"),
    ({"VirtualOrPhysical": "Virtual"}, "USB"),
    ({"WritableMedia": False}, "written"),
    ({"MediaName": "Other"}, "confirmed"),
    ({"Size": 32_000_000_512}, "confirmed"),
])
def test_anything_else_is_refused(change, word):
    assert word in fs.refuse({**STICK, **change}, PARTS, "Ultra", 32_000_000_000)


@pytest.mark.parametrize("size, word", [(900_000_000, "small"), (1_024_209_543_168, "big"), (300_000_000_000, "big")])
def test_the_size_must_be_that_of_a_stick(size, word):
    assert word in fs.refuse({**STICK, "Size": size}, PARTS, "Ultra", size)


@pytest.mark.parametrize("part", [
    {"Content": "Apple_APFS"}, {"Content": "Apple_HFS"}, {"Content": "Apple_CoreStorage"},
    {"Content": "Windows_NTFS", "VolumeName": "My Passport"}, {"Content": "DOS_FAT_32", "VolumeName": "Ex Volume"}])
def test_a_mac_or_known_disk_is_refused(part):
    assert fs.refuse(STICK, PARTS + [part], "Ultra", 32_000_000_000)


@pytest.mark.parametrize("missing", sorted(STICK))
def test_missing_information_is_a_no(missing):
    info = {k: v for k, v in STICK.items() if k != missing}
    assert fs.refuse(info, PARTS, "Ultra", 32_000_000_000)


@pytest.mark.parametrize("change", [{}, {"Internal": True, "BusProtocol": "Apple Fabric"}])
def test_practice_never_takes_a_real_disk(change):
    assert "images only" in fs.refuse({**STICK, **change}, PARTS, "Ultra", 32_000_000_000, practice=True)


def real_disks():
    out = subprocess.run(["diskutil", "list", "-plist"], capture_output=True, check=True).stdout
    return plistlib.loads(out)["WholeDisks"]


@pytest.mark.parametrize("disk", real_disks())
def test_no_disk_of_this_mac_is_accepted_even_with_its_own_name(disk):
    """Looks only. A connected stick is the one disk that may pass."""
    info, parts = fs.look(disk)
    answer = fs.refuse(info, parts, info.get("MediaName"), info.get("Size"))
    assert answer or (info["BusProtocol"] == "USB" and info["Size"] <= fs.BIGGEST)


def test_a_refused_disk_is_never_erased(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(fs, "look", lambda disk: ({**STICK, "Internal": True}, PARTS))
    monkeypatch.setattr(fs, "run", lambda *a: calls.append(a))
    with pytest.raises(SystemExit):
        fs.fill("disk20", "Ultra", 32_000_000_000, tmp_path)
    assert calls == []


def test_an_incomplete_source_stops_before_the_erase(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(fs, "look", lambda disk: (STICK, PARTS))
    monkeypatch.setattr(fs, "run", lambda *a: calls.append(a))
    with pytest.raises(SystemExit):
        fs.fill("disk20", "Ultra", 32_000_000_000, tmp_path)
    assert calls == []


@pytest.fixture(scope="module")
def source(tmp_path_factory):
    s = tmp_path_factory.mktemp("windows")
    for name in fs.NEEDED + ("setup.exe", "efi/microsoft/boot/fonts/segoe_slboot.ttf"):
        (s / name).parent.mkdir(parents=True, exist_ok=True)
        (s / name).write_bytes(os.urandom(70_000))
    (s / "sources/install.wim").write_bytes(b"too big for the stick")
    (s / "sources/other.dll").write_bytes(b"not needed")
    return s


@pytest.fixture(scope="module")
def image(tmp_path_factory):
    """A file that stands in for the stick, as big as a 2 GB one but empty."""
    f = tmp_path_factory.mktemp("stick") / "stick.img"
    with open(f, "wb") as h:
        h.truncate(2_000_000_000 // 512 * 512)
    out = subprocess.run(["hdiutil", "attach", "-nomount", "-imagekey", "diskimage-class=CRawDiskImage", "-plist", f],
                         capture_output=True, check=True).stdout
    disk = plistlib.loads(out)["system-entities"][0]["dev-entry"].removeprefix("/dev/")
    yield disk
    subprocess.run(["hdiutil", "detach", "-force", disk], capture_output=True)


def test_full_run_on_a_stand_in(image, source):
    info, _ = fs.look(image)
    with pytest.raises(SystemExit):     # without practice mode an image is not a stick
        fs.fill(image, info["MediaName"], info["Size"], source)
    fs.fill(image, info["MediaName"], info["Size"], source, practice=True, eject=False)

    info, parts = fs.look(image)
    assert info["Content"] == "FDisk_partition_scheme"
    assert [(p["Content"], p["VolumeName"]) for p in parts] == [("DOS_FAT_32", "WINSTICK")]
    stick = Path(fs.mount_point(image))
    assert (stick / "EFI/BOOT/BOOTAA64.EFI").read_bytes() == (source / "efi/boot/bootaa64.efi").read_bytes()
    assert not (stick / "sources/install.wim").exists() and not (stick / "sources/other.dll").exists()
    assert fs.compare(source, stick) == []

    boot = stick / "sources/boot.wim"
    good = boot.read_bytes()
    boot.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
    assert fs.compare(source, stick) == ["sources/boot.wim: different"]
    boot.unlink()
    assert fs.compare(source, stick) == ["sources/boot.wim: missing"]
    boot.write_bytes(good)
    (stick / "stranger.efi").write_bytes(b"x")
    assert fs.compare(source, stick) == ["stranger.efi: not Microsoft's"]
