#!/usr/bin/env python3
"""Practises the W17 part B guide in a real terminal session, on copies, with
stand-ins for Apple's bputil and kmutil. The real tools are not on the PATH, so
nothing on the Mac is changed.
Usage: python3 -I practice-w17-guide.py SOURCE_FOLDER WORK_FOLDER"""
import multiprocessing, os, pty, select, subprocess, sys, tempfile, time

SRC, WORK = sys.argv[1], sys.argv[2]
ID = "60ABEC72-E501-418F-8F1E-5CD5B2273747"
REAL = "/Volumes/WinStart - Data/Users/Shared/w17"
TOOLS = ["/sbin/md5", "/usr/bin/sed", "/usr/bin/tee", "/bin/date", "/bin/sync", "/usr/bin/script", "/bin/bash"]

BPUTIL = '''#!/bin/bash
echo "bputil $*" >> "@L/calls"
[ "${!#}" = @ID ] || { echo "WRONG ID"; exit 9; }
if [ "$1" = -nc ]; then
    read -r -s -p "stand-in password: " x; echo
    case "$(<"@L/mode")" in refuse) echo "stand-in: refused"; exit 1 ;; nochange) exit 0 ;; esac
    echo Disabled > "@L/ctrr"; exit 0
fi
echo "Current OS environment: one true recoveryOS"
echo "OS Pairing Status : $(<"@L/pairing")"
echo "CustomKC or fuOS Image4 Hash            (coih): $(<"@L/coih")"
echo "Kernel CTRR Status: $(<"@L/ctrr")"
'''
KMUTIL = '''#!/bin/bash
echo "kmutil $*" >> "@L/calls"
if [ "$1" = inspect ]; then echo "kcbz : 0"; exit 0; fi
# As Apple's tool did in the real Recovery on 2026-12-27.
read -r -p "Are you sure you want to do this? (enter y or n) " a
[ "$a" = y ] || exit 1
read -r -p "Username: " u
[ "$u" = winstart ] || { echo "Boot policy error: not a valid admin user"; exit 71; }
read -r -s -p "Password: " x; echo
[ "$(<"@L/mode")" = silent ] || echo 6E5F > "@L/coih"
exit 0
'''


def put(path, text, mode=0o644):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


def setup(pairing="Paired", ctrr="Enabled", mode="ok", damage=False):
    L = tempfile.mkdtemp(prefix="guide.", dir=WORK)
    os.makedirs(L + "/bin"); os.makedirs(L + "/tmp")
    for t in TOOLS:
        os.symlink(t, L + "/bin/" + os.path.basename(t))
    for name, text in (("bputil", BPUTIL), ("kmutil", KMUTIL)):
        put(L + "/bin/" + name, text.replace("@L", L).replace("@ID", ID), 0o755)
    put(L + "/pairing", pairing); put(L + "/ctrr", ctrr); put(L + "/mode", mode); put(L + "/calls", ""); put(L + "/coih", "absent")
    top = L + "/WinStart - Data"
    w = top + "/Users/Shared/w17"
    os.makedirs(w)
    for n in os.listdir(SRC):
        if os.path.isfile(SRC + "/" + n) and not n.endswith(".log") and n != "go":
            subprocess.run(["/bin/cp", "-c", SRC + "/" + n, w], check=True)
    go = SRC + "/go"
    if os.path.exists(go):
        put(top + "/go", open(go).read().replace(REAL, w), os.stat(go).st_mode & 0o777)
    if damage:
        with open(w + "/aura-boot-padded.macho", "ab") as f:
            f.write(b"x")
    return L


def drive(L, answers, line="@L/WinS*Data/go"):
    """Types the line, then each answer when its question appears."""
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir("/")
        os.execve("/bin/bash", ["-bash", "--noprofile", "--norc", "-i"],
                  {"PATH": L + "/bin", "TMPDIR": L + "/tmp", "TERM": "xterm", "PS1": "READY# "})
    out, sent, seen, end = "", 0, 0, time.time() + 25
    steps = [("READY# ", line.replace("@L", L))] + answers + [("READY# ", "exit")]
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try:
                d = os.read(fd, 65536)
            except OSError:
                break
            if not d:
                break
            out += d.decode("utf-8", "replace")
        while sent < len(steps):
            # A question that never comes is skipped when the guide has ended.
            k = out.find(steps[sent][0], seen)
            back = out.find("READY# ", seen) if 0 < sent < len(steps) - 1 else -1
            if k < 0 and back >= 0:
                sent = len(steps) - 1
                continue
            if k < 0:
                break
            seen = k + len(steps[sent][0])
            os.write(fd, (steps[sent][1] + "\n").encode())
            sent += 1
    os.close(fd); os.waitpid(pid, 0)
    return out


results = []
def check(name, ok, out=""):
    results.append((name, bool(ok), out))


LOWER, PW = ("lower security", "yes"), ("stand-in password", "x")
add = lambda user: [("Type yes to enroll", "yes"), ("enter y or n", "y"), ("Username:", user), ("Password:", "x")]
ADD = add("winstart")
calls = lambda L: open(L + "/calls").read()
lowered = lambda L: "bputil -nc" in calls(L)
added = lambda L: open(L + "/coih").read().strip() != "absent"



def case1():
    L = setup(); o = drive(L, [LOWER, PW] + ADD)
    check("everything right: ends with ALL DONE", "ALL DONE" in o, o)
    check("security is lowered once, with WinStart's ID", calls(L).count("bputil -nc -v " + ID) == 1, calls(L))
    check("our file is added to WinStart only", calls(L).count("configure-boot") == 1 and
          "configure-boot -c %s/WinStart - Data/Users/Shared/w17/aura-boot-padded.macho -v /Volumes/WinStart --compress" % L in calls(L), calls(L))
    check("a log is left for Claude", os.path.exists(L + "/WinStart - Data/Users/Shared/w17/part-b.log"))

def typed(name, line):
    L = setup(); o = drive(L, [LOWER, PW] + ADD, line)
    check("typed as '%s': also works" % name, "ALL DONE" in o and calls(L).count("configure-boot") == 1, o)


TYPED = [("bash<...go", "bash<@L/WinS*Data/go"), ("bash ...go", "bash @L/WinS*Data/go"),
         ("cd, then bash part-b.sh", "cd @L/WinS*Data/Users/Shared/w17; bash part-b.sh")]


def case2():
    L = setup(); o = drive(L, [("lower security", "no")], "cd @L/WinS*Data/Users/Shared/w17; echo \"$(<commands.txt)\"; bash part-b.sh")
    check("the list on screen names the next line to type", "TYPE THIS NEXT" in o, o)


def case3():
    L = setup(); o = drive(L, [("lower security", "no")])
    check("answer no: stops, nothing changed", "STOPPED" in o and not lowered(L) and not added(L), o)


def case4():
    L = setup(pairing="Not Paired"); o = drive(L, [LOWER, PW] + ADD)
    check("wrong Recovery: stops, nothing changed", "STOPPED" in o and not lowered(L) and not added(L), o)


def case5():
    L = setup(damage=True); o = drive(L, [LOWER, PW] + ADD)
    check("damaged file: stops before security is lowered", "STOPPED" in o and not lowered(L) and not added(L), o)


def case6():
    L = setup(mode="refuse"); o = drive(L, [LOWER, PW] + ADD)
    check("wrong password: stops, file not added", "STOPPED" in o and lowered(L) and not added(L), o)


def case7():
    L = setup(mode="nochange"); o = drive(L, [LOWER, PW] + ADD)
    check("security not really lowered: stops, file not added", "STOPPED" in o and not added(L), o)


def case8():
    L = setup(); o = drive(L, [LOWER, PW, ("Type yes to enroll", "no")])
    check("no at the last question: stops, file not added", "STOPPED" in o and not added(L), o)


def case9():
    L = setup(); o = drive(L, [LOWER, PW] + add("WinStart"))
    check("the exact user name is shown before it is asked", 0 <= o.find("winstart   (all small letters)") < o.find("Username:"), o)
    check("wrong user name: stops, file not added, says how to try again",
          "STOPPED" in o and not added(L) and "/Volumes/WinS*Data/go" in o[o.find("STOPPED"):], o)
    o = drive(L, ADD)
    check("then the right name on the second try: ALL DONE", "ALL DONE" in o and added(L) and calls(L).count("bputil -nc") == 1, o)


def case10():
    L = setup(mode="silent"); o = drive(L, [LOWER, PW] + ADD)
    check("tool says done but the policy doesn't show our file: stops", "STOPPED" in o and "ALL DONE" not in o, o)


def case11():
    L = setup(ctrr="Disabled"); o = drive(L, ADD)
    check("second try: skips the part already done", "ALL DONE" in o and not lowered(L) and added(L), o)


def run(job):
    del results[:]
    job[0](*job[1:])
    return list(results)


if __name__ == "__main__":
    jobs = [(c,) for c in (case1, case2, case3, case4, case5, case6, case7, case8, case9, case10, case11)] + [(typed,) + t for t in TYPED]
    # Half the cores, so that no case is slowed into its time limit.
    with multiprocessing.get_context("fork").Pool(6) as pool:
        done = [x for part in pool.map(run, jobs, chunksize=1) for x in part]
    for name, ok, out in done:
        print(("PASS  " if ok else "FAIL  ") + name)
        if not ok:
            print("      " + "\n      ".join(out.splitlines()[-12:]))
    bad = sum(not ok for _, ok, _ in done)
    print("ALL %d PASS" % len(done) if not bad else "%d of %d FAILED" % (bad, len(done)))
    sys.exit(1 if bad else 0)
