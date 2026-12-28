#!/usr/bin/env python3
"""Practises the Recovery visit of W18-MACBOOK-ALONE.md, part 4 (the second stick file),
in a real terminal session, on copies, with stand-ins for Apple's bputil and kmutil. The
real tools are not on the PATH, so nothing on the Mac is changed.
Usage: python3 -I practice-w18-stick.py NEW_FOLDER W17_FOLDER WORK_FOLDER"""
import hashlib, multiprocessing, os, pty, select, subprocess, sys, tempfile, time

NEW, OLD, WORK = sys.argv[1:4]
ID = "60ABEC72-E501-418F-8F1E-5CD5B2273747"
DATA = "/Volumes/WinStart - Data"
DIR = "w18-stick2"  # the new folder in /Users/Shared; w18 there is the first stick file's
NEWFILE, OLDFILE = "aura-stick-padded.macho", "aura-boot-padded.macho"
TOOLS = ["/sbin/md5", "/usr/bin/sed", "/usr/bin/tee", "/bin/date", "/bin/sync", "/usr/bin/script", "/bin/bash"]

BPUTIL = '''#!/bin/bash
echo "bputil $*" >> "@L/calls"
[ "${!#}" = @ID ] || { echo "WRONG ID"; exit 9; }
if [ "$1" = -nc ]; then
    read -r -s -p "stand-in password: " x; echo
    echo Disabled > "@L/ctrr"; exit 0
fi
echo "Current OS environment: one true recoveryOS"
echo "OS Pairing Status : $(<"@L/pairing")"
echo "CustomKC or fuOS Image4 Hash            (coih): $(<"@L/coih")"
echo "Kernel CTRR Status: $(<"@L/ctrr")"
'''
# The policy's hash follows from the file. "silent": it says done and changes nothing.
KMUTIL = '''#!/bin/bash
echo "kmutil $*" >> "@L/calls"
if [ "$1" = inspect ]; then echo "kcbz : 0"; exit 0; fi
read -r -p "Are you sure you want to do this? (enter y or n) " a
[ "$a" = y ] || exit 1
read -r -p "Username: " u
[ "$u" = winstart ] || { echo "Boot policy error: not a valid admin user"; exit 71; }
read -r -s -p "Password: " x; echo
[ "$(<"@L/mode")" = silent ] && exit 0
case "$3" in */@OLDFILE) h=$(<"@L/coih17") ;; *) h=$(md5 -q "$3") ;; esac
echo "$h" > "@L/coih"
exit 0
'''


def put(path, text, mode=0o644):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


def get(path):
    with open(path) as f:
        return f.read()


def setup(pairing="Paired", ctrr="Disabled", mode="ok", spoil=None, lose=None):
    """As WinStart is today: the first stick file enrolled, and its security lowered."""
    L = tempfile.mkdtemp(prefix="visit.", dir=WORK)
    os.makedirs(L + "/bin"); os.makedirs(L + "/tmp")
    for t in TOOLS:
        os.symlink(t, L + "/bin/" + os.path.basename(t))
    for name, text in (("bputil", BPUTIL), ("kmutil", KMUTIL)):
        put(L + "/bin/" + name, text.replace("@L", L).replace("@ID", ID).replace("@OLDFILE", OLDFILE), 0o755)
    coih17, first = (get(NEW + "/coih-" + n).strip() for n in ("w17", "first"))
    for name, text in (("pairing", pairing), ("ctrr", ctrr), ("mode", mode), ("calls", ""), ("coih", first), ("first", first), ("coih17", coih17)):
        put(L + "/" + name, text)
    top = L + "/WinStart - Data"
    for src, name in ((OLD, "w17"), (NEW, DIR)):
        d = top + "/Users/Shared/" + name
        os.makedirs(d)
        for n in os.listdir(src):
            if os.path.isfile(src + "/" + n) and not n.endswith((".log", ".bin")) and n not in ("go", "back"):
                subprocess.run(["/bin/cp", "-c", src + "/" + n, d], check=True)
    os.makedirs(top + "/Users/Shared/w18")
    put(top + "/Users/Shared/w18/coih-new", first + "\n")
    for n in ("go", "back"):
        assert DATA in get(NEW + "/" + n)
        put(top + "/" + n, get(NEW + "/" + n).replace(DATA, top), os.stat(NEW + "/" + n).st_mode & 0o777)
    if spoil:
        with open(top + "/Users/Shared/" + spoil, "ab") as f:
            f.write(b"x")
    if lose:
        os.rename(top + "/Users/Shared/" + lose, L + "/lost")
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
            # A question that never comes is skipped when the script has ended.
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


def answers(user="winstart", sure="yes"):
    return [("Type yes to enroll", sure), ("enter y or n", "y"), ("Username:", user), ("Password:", "x")]


LOWER = [("lower security", "yes"), ("stand-in password", "x")]
BACK = "@L/WinS*Data/back"
calls = lambda L: get(L + "/calls")
added = lambda L: calls(L).count("configure-boot")
lowered = lambda L: calls(L).count("bputil -nc")
coih = lambda L: get(L + "/coih").strip()
old = lambda L: coih(L) == get(L + "/coih17").strip()
same = lambda L: coih(L) == get(L + "/first").strip()
new = lambda L: not old(L) and not same(L)
command = lambda L, f: "configure-boot -c %s/WinStart - Data/Users/Shared/%s -v /Volumes/WinStart --compress\n" % (L, f)


def right():
    L = setup(); o = drive(L, answers())
    check("everything right: ends with ALL DONE", "ALL DONE" in o, o)
    check("the new file is added once, to WinStart only", added(L) == 1 and command(L, DIR + "/" + NEWFILE) in calls(L), calls(L))
    check("security is already lowered: it is not asked again", lowered(L) == 0, calls(L))
    check("every look at the policy names WinStart", all(l.endswith(ID) for l in calls(L).splitlines() if l.startswith("bputil")), calls(L))
    check("a log is left for Claude", "all done" in get(L + "/WinStart - Data/Users/Shared/" + DIR + "/visit.log"))
    o = drive(L, answers())
    check("run again after success: says so, changes nothing", "already" in o and "ALL DONE" in o and added(L) == 1, o)
    o = drive(L, answers(), BACK)
    check("the way back: the W17 file is there again", "ALL DONE" in o and old(L) and added(L) == 2 and command(L, "w17/" + OLDFILE) in calls(L), o)
    o = drive(L, answers())
    check("and forward again", "ALL DONE" in o and new(L) and added(L) == 3, o)


def raised():
    L = setup(ctrr="Enabled"); o = drive(L, LOWER + answers())
    check("security was raised again: asks, lowers once, goes on", "ALL DONE" in o and lowered(L) == 1 and new(L), o)
    L = setup(ctrr="Enabled"); o = drive(L, [("lower security", "no")])
    check("no to that: stops, nothing changed", "STOPPED" in o and not lowered(L) and not added(L), o)


def no():
    L = setup(); o = drive(L, answers(sure="no"))
    check("no at the last question: stops, the first stick file stays", "STOPPED" in o and not added(L) and same(L), o)


def recovery():
    L = setup(pairing="Not Paired"); o = drive(L, answers())
    check("wrong Recovery: stops, nothing changed", "STOPPED" in o and not added(L), o)


def damaged():
    L = setup(spoil=DIR + "/" + NEWFILE); o = drive(L, answers())
    check("new file damaged: stops, nothing changed", "STOPPED" in o and not added(L), o)
    L = setup(spoil="w17/" + OLDFILE); o = drive(L, answers())
    check("W17 file damaged, so no way back: stops, nothing changed", "STOPPED" in o and not added(L), o)
    L = setup(lose="w17/" + OLDFILE); o = drive(L, answers())
    check("W17 file missing, so no way back: stops, nothing changed", "STOPPED" in o and not added(L), o)


def early(what, **wrong):
    L = setup(ctrr="Enabled", **wrong); o = drive(L, LOWER + answers())
    check("%s: stops before security is lowered" % what, "STOPPED" in o and not lowered(L) and not added(L), o)


def silent():
    L = setup(mode="silent"); o = drive(L, answers(), BACK)
    check("the way back, and Apple's tool says done but changed nothing: stops", "STOPPED" in o and "ALL DONE" not in o, o)
    L = setup(mode="silent"); o = drive(L, answers())
    check("Apple's tool says done, but the old file is still there: stops", "STOPPED" in o and "ALL DONE" not in o and "old" in o[o.find("STOPPED"):], o)


def name():
    L = setup(); o = drive(L, answers("WinStart"))
    check("the exact user name is shown before it is asked", 0 <= o.find("winstart   (all small letters)") < o.find("Username:"), o)
    check("wrong user name: stops, the first stick file stays, says how to try again",
          "STOPPED" in o and same(L) and "/Volumes/WinS*Data/go" in o[o.find("STOPPED"):], o)
    o = drive(L, answers())
    check("then the right name: ALL DONE", "ALL DONE" in o and new(L), o)


def cut():
    # The power went off after Apple's tool was done, before our note of it.
    L = setup(); put(L + "/coih", hashlib.md5(open(NEW + "/" + NEWFILE, "rb").read()).hexdigest())
    o = drive(L, answers())
    check("run again after an interrupted visit: ends with ALL DONE", "ALL DONE" in o and new(L), o)


def typed(what, line):
    L = setup(); o = drive(L, answers(), line)
    check("typed as '%s': also works" % what, "ALL DONE" in o and added(L) == 1, o)


def paper():
    L = setup()
    lines = [l for l in get(NEW + "/commands.txt").splitlines() if l.startswith(("bputil", "bash"))]
    for l in lines:
        o = drive(L, answers(), "cd @L/WinS*Data/Users/Shared/" + DIR + "; " + l)
    check("the commands on paper do the same", len(lines) == 3 and added(L) == 1 and new(L), calls(L))


def run(job):
    del results[:]
    try:
        job[0](*job[1:])
    except Exception as e:
        check(job[0].__name__, False, repr(e))
    return list(results)


def run_nr(i):
    return run(run_nr.jobs[i])


if __name__ == "__main__":
    jobs = [(c,) for c in (right, raised, no, recovery, damaged, silent, name, cut, paper)]
    jobs += [(typed, "bash ...go", "bash @L/WinS*Data/go"), (typed, "bash visit.sh", "cd @L/WinS*Data/Users/Shared/" + DIR + "; bash visit.sh")]
    for what, wrong in (("wrong Recovery", {"pairing": "Not Paired"}), ("new file damaged", {"spoil": DIR + "/" + NEWFILE}),
                        ("W17 file damaged", {"spoil": "w17/" + OLDFILE})):
        jobs.append((lambda w, k: early(w, **k), what, wrong))
    run_nr.jobs = jobs
    # Half the cores, so that no case is slowed into its time limit.
    with multiprocessing.get_context("fork").Pool(6) as pool:
        done = [x for part in pool.map(run_nr, range(len(jobs)), chunksize=1) for x in part]
    for what, ok, out in done:
        print(("PASS  " if ok else "FAIL  ") + what)
        if not ok:
            print("      " + "\n      ".join(out.splitlines()[-12:]))
    bad = sum(not ok for _, ok, _ in done)
    print("ALL %d PASS" % len(done) if not bad else "%d of %d FAILED" % (bad, len(done)))
    sys.exit(1 if bad else 0)
