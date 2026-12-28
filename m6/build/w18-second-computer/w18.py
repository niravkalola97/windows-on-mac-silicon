#!/usr/bin/env python3
"""W18, for the second computer. Two commands:

    python3 w18.py check     are all files right? Touches no Mac.
    python3 w18.py start     sends Windows to the waiting MacBook. Asks first.
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
LIST = "SHA256.json"
NEEDED = ("aura.bin", "copy.stub", "Mu.fd", "profile.json")
AURA_USB = (0x1209, 0x316d)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_list(folder):
    """Used on the MacBook when the folder is made."""
    folder = Path(folder)
    names = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                   if p.is_file() and p.name != LIST and "__pycache__" not in p.parts
                   and p.relative_to(folder).parts[0] != "results")
    (folder / LIST).write_text(json.dumps({n: sha256(folder / n) for n in names}, indent=1) + "\n")


def check(folder):
    """Returns the list of problems; an empty list means that all is right."""
    folder = Path(folder)
    if sys.version_info < (3, 9):
        return ["Python 3.9 or newer is needed; this is " + sys.version.split()[0]]
    try:
        expected = json.loads((folder / LIST).read_text())
    except (OSError, ValueError) as error:
        return [f"the list {LIST} cannot be read: {error}"]
    problems = [f"{name}: not in the list" for name in NEEDED if name not in expected]
    for name, digest in expected.items():
        path = folder / name
        if not path.is_file():
            problems.append(f"{name}: missing")
        elif sha256(path) != digest:
            problems.append(f"{name}: changed or damaged")
    if problems:
        return problems

    for extra in (folder / "addons", folder / "proxyclient"):
        if str(extra) not in sys.path:
            sys.path.insert(0, str(extra))
    from aura.windows import plan_profile
    try:
        plan = plan_profile(folder / "profile.json")
    except ValueError as error:
        return [f"profile.json: {error}"]
    if plan.internal_storage != "blocked":
        problems.append("profile.json: the SSD lock is off")
    if (plan.chip_id, plan.model) != (0x8152, "Mac18,1"):
        problems.append("profile.json: made for another Mac")
    return problems


def find_port(ports):
    """The control port of the one waiting MacBook. It has two ports; the control port is first."""
    ours = [p for p in ports if (p.vid, p.pid) == AURA_USB]
    if not ours:
        raise SystemExit("The MacBook was not found. Does its screen end with 'Running proxy...'? "
                         "Is the cable in its left-front port?")
    if len({p.serial_number for p in ours}) > 1:
        raise SystemExit("There is more than one waiting Mac. Connect only the MacBook.")
    return min(ours, key=lambda p: (p.location or "", p.device)).device


def run_and_record(command, log):
    """Runs a command, shows its text and keeps it in a file."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1",
               PYTHONPATH=str(Path(__file__).resolve().parent / "addons"))
    if "--device" not in command:
        env["AURADEVICE"] = run_and_record.device
    before = signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl-C belongs to the command
    try:
        with open(log, "wb") as file:
            child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT,
                                     preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
            for line in iter(child.stdout.readline, b""):
                file.write(line)
                file.flush()
                sys.stdout.write(line.decode(errors="replace"))
                sys.stdout.flush()
            return child.wait()
    finally:
        signal.signal(signal.SIGINT, before)


def wait_for(device):
    for _ in range(60):
        if os.path.exists(device):
            time.sleep(1)
            return True
        time.sleep(0.5)
    return False


def serial_ports():
    from serial.tools.list_ports import comports
    return comports()


def start(folder, list_ports=serial_ports, ask=input, run=run_and_record, wait=wait_for):
    folder = Path(folder)
    problems = check(folder)
    if problems:
        print("STOP. Nothing was sent.\n  " + "\n  ".join(problems))
        return 1
    device = run_and_record.device = find_port(list_ports())
    print(f"All files are right. The MacBook waits at {device}.\n"
          "Windows will run from its memory. The SSD is locked. Film the MacBook's screen now.\n"
          "To stop at any time: hold the MacBook's power button for 10 seconds.")
    if ask("Type START to send Windows, or press Return to stop: ").strip() != "START":
        print("Stopped. Nothing was sent.")
        return 1

    results = folder / "results"
    results.mkdir(exist_ok=True)
    number = 1 + max((int(p.name[4:]) for p in results.glob("try-*") if p.name[4:].isdigit()),
                     default=0)
    record = results / f"try-{number}"
    record.mkdir()
    tools = folder / "proxyclient/tools"
    print("\n1 of 2: the startup layer")
    code = run([sys.executable, str(tools / "chainload.py"), "-r", "--stub",
                str(folder / "copy.stub"), str(folder / "aura.bin")], record / "1-layer.txt")
    if code or not wait(device):
        print(f"\nSTOP. The startup layer did not start (code {code}). Windows was not sent.\n"
              f"Keep this folder: {record}")
        return 1
    print("\n2 of 2: Windows. Sending takes some minutes.")
    code = run([sys.executable, str(tools / "boot_windows.py"), "boot", "--profile",
                str(folder / "profile.json"), "--device", device, "--out",
                str(record / "windows")], record / "2-windows.txt")
    print(f"\nEnded with code {code}. Keep this folder: {record}")
    return code


def main():
    folder = Path(__file__).resolve().parent
    if sys.argv[1:] == ["check"]:
        problems = check(folder)
        print("NOT RIGHT:\n  " + "\n  ".join(problems) if problems else
              "ALL FILES ARE RIGHT. The SSD lock is on. Nothing was sent.")
        return 1 if problems else 0
    if sys.argv[1:] == ["start"]:
        return start(folder)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
