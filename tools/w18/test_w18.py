"""Tests of w18.py, the program for the second computer. No Mac, no USB, nothing is started."""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import w18  # noqa: E402

AURA = Path(__file__).resolve().parents[2] / "m6/aura/proxyclient"


def port(device, vid=0x1209, pid=0x316d, serial="MAC1", location="20-1"):
    return SimpleNamespace(device=device, vid=vid, pid=pid, serial_number=serial, location=location)


@pytest.fixture
def folder(tmp_path):
    """A complete folder with small stand-in images and the real launcher."""
    (tmp_path / "proxyclient").symlink_to(AURA)
    (tmp_path / "Mu.fd").write_bytes(bytes(range(256)) * 64)
    (tmp_path / "aura.bin").write_bytes(b"startup layer")
    (tmp_path / "copy.stub").write_bytes(b"stub")
    write_profile(tmp_path)
    return tmp_path


def write_profile(folder, **fields):
    mu = folder / "Mu.fd"
    profile = {"schema": "aura.windows.boot.v1", "name": "t",
               "target": {"chip_id": "0x8152", "model": "Mac18,1"},
               "mu": {"path": "Mu.fd", "sha256": hashlib.sha256(mu.read_bytes()).hexdigest(),
                      "entry_offset": "0x0"},
               "framebuffer": "bgra-shadow", "internal_storage": "blocked", "usb": "disabled",
               **fields}
    (folder / "profile.json").write_text(json.dumps(profile))
    w18.write_list(folder)


def test_a_complete_folder_is_right(folder):
    assert w18.check(folder) == []


def test_a_changed_file_is_named(folder):
    (folder / "aura.bin").write_bytes(b"startup layeR")
    assert any("aura.bin" in problem for problem in w18.check(folder))


def test_a_missing_file_is_named(folder):
    (folder / "copy.stub").unlink()
    assert any("copy.stub" in problem for problem in w18.check(folder))


def test_a_folder_without_its_list_is_refused(folder):
    (folder / w18.LIST).unlink()
    assert w18.check(folder)


def test_a_list_that_leaves_out_a_needed_file_is_refused(folder):
    names = json.loads((folder / w18.LIST).read_text())
    del names["aura.bin"]
    (folder / w18.LIST).write_text(json.dumps(names))
    assert any("aura.bin" in problem for problem in w18.check(folder))


def test_a_profile_that_opens_the_ssd_is_refused(folder):
    write_profile(folder, internal_storage="guest")
    assert any("SSD" in problem for problem in w18.check(folder))


def test_the_one_waiting_mac_is_found():
    others = [port("/dev/cu.Bluetooth", vid=None, pid=None), port("/dev/cu.usbmodem9", vid=0x2341)]
    mac = [port("/dev/cu.usbmodemP_03"), port("/dev/cu.usbmodemP_01")]
    assert w18.find_port(others + mac) == "/dev/cu.usbmodemP_01"


def test_the_control_port_is_found_on_linux():
    ports = [port("/dev/ttyACM1", location="1-2:1.0"), port("/dev/ttyACM0", location="1-2:1.2")]
    assert w18.find_port(ports) == "/dev/ttyACM1"


def test_no_mac_and_two_macs_are_refused():
    with pytest.raises(SystemExit, match="not found"):
        w18.find_port([port("/dev/cu.usbmodem9", vid=0x2341)])
    with pytest.raises(SystemExit, match="more than one"):
        w18.find_port([port("/dev/cu.usbmodemP_01"), port("/dev/cu.usbmodemP_05", serial="MAC2")])


def start(folder, answer="START", codes=(0, 0), ports=("/dev/cu.usbmodemP_01",)):
    calls, codes = [], list(codes)

    def run(command, log):
        calls.append(command)
        return codes.pop(0)

    result = w18.start(folder, list_ports=lambda: [port(p) for p in ports],
                       ask=lambda _: answer, run=run, wait=lambda _: True)
    return result, calls


def test_nothing_is_sent_without_the_word_start(folder):
    for answer in ("", "yes", "start"):
        result, calls = start(folder, answer)
        assert result != 0 and calls == []


def test_nothing_is_sent_if_the_folder_is_wrong(folder):
    (folder / "aura.bin").write_bytes(b"other")
    result, calls = start(folder)
    assert result != 0 and calls == []


def test_the_layer_goes_first_then_windows(folder):
    result, (load, windows) = start(folder)
    assert result == 0
    assert "chainload.py" in load[1] and "-r" in load and load[-1].endswith("aura.bin")
    assert load[load.index("--stub") + 1].endswith("copy.stub")
    assert "boot_windows.py" in windows[1] and windows[2] == "boot"
    assert windows[windows.index("--device") + 1] == "/dev/cu.usbmodemP_01"
    assert windows[windows.index("--profile") + 1].endswith("profile.json")


def test_windows_is_not_sent_if_the_layer_failed(folder):
    result, calls = start(folder, codes=(1,))
    assert result != 0 and len(calls) == 1


def test_a_second_try_keeps_the_first_recording(folder):
    outs = [start(folder)[1][1] for _ in range(2)]
    first, second = (command[command.index("--out") + 1] for command in outs)
    assert first != second and str(folder / "results") in first


def test_a_real_command_is_shown_recorded_and_its_code_kept(folder, capfd):
    w18.run_and_record.device = "/dev/test-port"
    log = folder / "log.txt"
    code = w18.run_and_record([sys.executable, "-c",
                               "import os, sys; print(os.environ['AURADEVICE']); sys.exit(3)"], log)
    assert code == 3
    assert log.read_text() == "/dev/test-port\n" == capfd.readouterr().out
