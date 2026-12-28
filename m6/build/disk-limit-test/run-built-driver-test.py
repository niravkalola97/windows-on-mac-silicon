"""Finds the driver's own functions through its PDB, then runs built-driver-test on the finished AppleNvme.sys."""
import re, subprocess, sys
from pathlib import Path
PDB = '/opt/homebrew/opt/llvm@22/bin/llvm-pdbutil'
def rvas(pdb):
    t = subprocess.check_output([PDB, 'dump', '--publics', '--section-headers', str(pdb)], text=True)
    va = [int(x, 16) for x in re.findall(r'([0-9A-F]+) virtual address', t)]
    def one(name):
        m = re.search('`' + name + r'`\s+flags = [^,]*, addr = (\d+):(\d+)', t)
        return va[int(m[1]) - 1] + int(m[2])
    return [hex(one('ntasi_apple_nvme_scsi_policy_' + n)) for n in ('init', 'io_allowed')]
fail = 0
for label, d in zip(sys.argv[1::2], sys.argv[2::2]):
    r = subprocess.run([Path(__file__).with_name('built-driver-test'), Path(d, 'AppleNvme.sys'), *rvas(Path(d, 'AppleNvme.pdb'))], text=True, capture_output=True)
    print(f'{label}\n{r.stdout}{r.stderr}', end='')
    if r.returncode: fail = 1; print(f'  CRASHED, code {r.returncode}')
sys.exit(fail)
