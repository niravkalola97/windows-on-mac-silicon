#!/usr/bin/env python3
"""Put the four graphics helper files beside the M6 graphics driver and remake its installer file
without the optional DirectX 12 files, using the Glass project's own renderer and completeness check.
Files only: signs nothing, installs nothing."""
import hashlib, importlib.util, re, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
W = Path('/Users/mac/Documents/WinonMac/m6'); D = W/'build/drivers/j804/agx-wddm'; B = W/'build/helper'; G = W/'Glass'
sys.path.insert(0, str(G/'tools/one-tree'))
spec = importlib.util.spec_from_file_location('bp', G/'tools/one-tree/build-package.py'); bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
src = {'vulkan_asahi.dll': B/'honeykrisp-d3dkmt-windows/arm64/bin/vulkan_asahi.dll', 'dxvk_d3d11.dll': B/'dxvk-d3d11-umd-windows/arm64/bin/dxvk_d3d11.dll',
       'dxvk_dxgi.dll': B/'dxvk-d3d11-umd-windows/arm64/bin/dxvk_dxgi.dll', 'AuroraD3D11Triton.dll': B/'aurora-umd/AuroraD3D11Triton.dll'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for n in ('dxvk_d3d11.dll', 'dxvk_dxgi.dll'):   # Triton must sit beside the exact pair it was built with
    assert sha(src[n]) == sha(B/'aurora-umd'/n), n
inf_path = D/'AppleAgxWddm.inf'; old = inf_path.read_text(encoding='utf-8')
ver = re.search(r'^DriverVer\s*=\s*(.+?)\s*$', old, re.M).group(1)
inx = (G/'drivers/AppleAgxWddm/AppleAgxWddm.inx').read_text(encoding='utf-8')
inf = bp.render_agx_inf(inx, ver, False)
code = [l.split(';', 1)[0] for l in inf.splitlines()]
assert not any('AuroraD3D12' in l for l in code), 'DirectX 12 lines left in the installer file'
for n, p in src.items(): shutil.copyfile(p, D/n)
inf_path.write_text(inf, encoding='utf-8', newline='')
cdf = bp.render_agx_cdf((G/'drivers/AppleAgxWddm/AppleAgxWddm.cdf').read_text(encoding='utf-8'), inf)
(D/'AppleAgxWddm.cdf').write_text(cdf, encoding='utf-8', newline='')
files = bp.validate_package_completeness(D, inf, cdf); print('DriverVer', ver); print('complete; the installer file names:', ', '.join(files))
a = [l for l in old.splitlines()]; b = inf.splitlines(); print('lines removed or changed:'); [print('  -', l.strip()[:110]) for l in a if l not in set(b)]
