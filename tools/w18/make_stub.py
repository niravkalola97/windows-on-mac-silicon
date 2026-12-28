"""Makes copy.stub: the small copy program that chainload.py needs, so that the second computer
needs no compiler. The text of the program is taken from chainload.py itself.

    TOOLCHAIN=/opt/homebrew/opt/llvm@22/bin/ LLDDIR=/opt/homebrew/opt/lld@22/bin/ \
        m6/venv/bin/python tools/w18/make_stub.py OUTPUT
"""
import re
import sys
from pathlib import Path

AURA = Path(__file__).resolve().parents[2] / "m6/aura/proxyclient"
sys.path.insert(0, str(AURA))
from aura import asm  # noqa: E402

BAKED = 0x1122334455667788


def assemble(entry, address):
    source = (AURA / "tools/chainload.py").read_text()
    text = re.search(r'stub = asm\.ARMAsm\(f"""(.*?)""", image_addr \+ copy_size\)', source, re.S)
    return bytes(asm.ARMAsm(text.group(1).replace("{entry}", str(entry)), address).data)


code = assemble(BAKED, 0x10010000000)
baked = BAKED.to_bytes(8, "little")
assert code.count(baked) == 1
# The rewritten stub must be the same, byte for byte, as one made for the real address.
for entry in (0x10000804800, 0x100045fc800, 0x10012345800):
    for address in (0x10010000000, 0x1002345c000):
        assert code.replace(baked, entry.to_bytes(8, "little")) == assemble(entry, address)
output = Path(sys.argv[1])
assert not output.exists(), f"{output} exists already"
output.write_bytes(baked + code)
print(f"{output}: {len(code)} bytes of code; same as six freshly made ones")
