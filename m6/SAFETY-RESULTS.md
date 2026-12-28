# W14 results: M6 startup software, built and checked as files

Finished 2026-12-27. Stage W14 of `WINDOWS-ON-MAC-PLAN.md`. Nothing here was started on the Mac. The disk layout and the startup
security were not changed.

## What could write to the disk

| Part | What it can write | On this Mac |
|---|---|---|
| Startup layer (`aura`) by itself | One small marker on the small startup (EFI) partition | The feature that uses it is switched off on the M6 |
| Startup layer with a second computer connected | Anything. The connected computer has full control | Connect only a trusted computer |
| Startup layer built with Touch ID | A secure-storage area in the partition macOS starts from (`disk0s1`) | **Leave it out.** The two `no-touchid` builds below do not contain this code |
| Firmware (`mu`) | Settings files on EFI partitions. All other areas are refused. Windows hibernation writes are off unless asked for | Safe as built |
| Windows SSD driver (`AppleNvme`), as supplied | **The whole SSD, including macOS, Apple's startup area and Recovery** | **Never use it without its write limit** |
| Windows SSD driver with `write_ranges` set | Only the areas listed | Everything outside was blocked in the test below |
| Windows Touch ID driver (`AppleMesaBio`) | The same secure-storage area, on by default | **Leave it out** |

### Write-limit test

The driver's own decision code was run in memory with this Mac's real partition positions and an imagined 80 GB Windows area.

- As supplied: writes were allowed everywhere, macOS and Recovery included.
- With the limit: only the Windows area was allowed. Writes that cross its edge were blocked.
- With the limit mistyped: the driver refused to start.

The limit is a setting inside Windows, so reinstalling the driver could remove it. **For W16:** change our copy of the driver so that with
no limit set it writes nothing. (Done in W16 on 2026-12-27, see the end of this file.) The disk areas must be made from macOS, because the limit also stops Windows from changing the disk map.

Not covered: this tested the decision code, not the whole driver on a real SSD. The project says power loss is not fully tested.

Source: `build/disk-limit-test/`. Output: `logs/disk-limit-test.txt`. `Glass` commit `0443d8358cfb8b88c2110b2afab7a8de48dc7c51`.

## Is a second computer needed?

- **To start: no**, by the project's design. The startup layer can load the firmware from the startup partition by itself.
- **To see why a start failed: yes.** On this model a failed start waits for a computer on USB. A Mac or Linux computer with a USB-C
  cable will do, and it can be borrowed. The project's code names the left-front USB-C port.
- **If it hangs:** hold the power button to switch off, then hold it again to choose macOS. "Try once, then go back to macOS" does not
  work on the M6.
- **Windows from memory (W18):** this firmware includes the part for it. The written instructions use a second computer. Without one, it
  looks possible from the code, but nobody describes it.

## Does it match this Mac?

- Startup firmware 20457.61.4: the number the project lists for macOS 27.3.
- Graphics firmware RTKit 3514.60.8: the version the project lists for macOS 27.3.
- The project's installer lists this model as "experimental and untested on hardware".
- An M6 Mac mini owner reported on 2026-12-23 that a start stopped with an SSD timeout and the Mac went back to macOS
  ([aura issue 1043](https://github.com/aurora-silicon/aura/issues/1043)). The longer wait that addresses it is in the code built here.

## Startup security

W17 needs a **separate** small startup entry with lowered security, set from Recovery with the owner's password (`bputil -nc`, then
`kmutil configure-boot`). The project describes this as a setting for that one entry; the macOS entry keeps its own. Confirm this on
the Mac before W17 changes anything. The startup file must also be padded first (`--execute-window`) to run a system. That is not done yet.

## Tests

| Tests | Result |
|---|---|
| Firmware unit tests | 114 passed |
| Firmware's other suites, 9 end-to-end tests included | All passed |
| Startup layer, main suite on Linux | 2719 passed, 34 skipped, 17 failed, 6 could not run |
| Startup layer, shell tests on Linux | 21 of 25 passed |
| M6 "close the SSD safely" test | The 6 that could not run. Two of the project's test files clash. Repaired in a separate copy, all 6 pass |

The failures:

- 11 of the 17: the project's records for macOS 27.3 are incomplete for other chips (M1, M2, M2 Pro, M3 Pro, M3 Max). None name the M6.
- 6 of the 17: failed only in the Linux container. They pass on this Mac.
- 4 shell tests: 3 need input files that were not supplied, so they were not run. 1 fails and is for the M3 Max.

## Files

Source: `aura` commit `ebaa91f3cee1f59e10c79fc3e8aa1d5738b425f5`, `mu` commit `76db83f7dcf87f401565a5153e3014ecc9f67797`.

| File in `build/` | SHA-256 |
|---|---|
| `aura/stage1/build/aura-boot.macho` | `6ff7f969cf6dc65be12bd0418bc66125e789423121446908c0c43815aaee1578` |
| `aura/stage2/build/aura.bin` | `3aef477190e463abe8f22c0d880ddb088037996f1d6ad4a9acda059eb8fc920f` |
| `aura/standalone-windows-no-touchid/build/aura.bin` (**use this one**: starts Windows without a second computer) | `d15995a94784185e2064f979b1baf2b07e1b49aec23c6de2a202d08aa9a8bfed` |
| `aura/windows-no-touchid/build/aura.bin` (only for starting from a second computer) | `e13daf409e035f51d9e0735df0f0e6a44dae33491ba8e03638083031b85cab03` |
| `aura/windows/build/aura.bin` (has Touch ID, do not use) | `9bceb54a92be4596364c9681d58a371d54e3a859145a99e6fadd7a44cbee4474` |
| `mu/j804/…/artifacts/J804MACBOOKPRO2026_EFI.fd` | `9a547f4ad7e7319996ec61518d0c87c63967f906b34f7928e0da1a44367ed36c` |

**Correction, 2026-12-27:** this file first said to use `windows-no-touchid`. That build has no stand-alone start. The right one was built
the same day and is marked above.

## W16: the safer SSD driver

Our copy of `Glass` (commit `0443d835`) has one change, saved in `patches/glass-ssd-no-limit-no-writes.patch`: when no write limit is set, the
SSD driver refuses every write and tells Windows the disk is write-protected. Before the change, it allowed every write.

- The new tests failed on the supplied driver and pass on the changed one.
- With this Mac's disk layout and no limit, all nine test writes were blocked. With the limit, only the Windows area could be written.
- The project's driver tests: 44 groups run, 0 failed. Its kernel safety check: clean.
- The finished driver files were tested too: their own compiled write check was run in memory with this Mac's disk layout. No limit: writes
  nowhere. Limit set: only the Windows area. Mistyped limit: refuses to start. The unmodified driver wrote everywhere without a limit.
- Not covered: nothing was tried on a real SSD or in Windows. A **wrong** limit that includes macOS would still be accepted, so the numbers
  must be checked before Windows is given the SSD.

## W16: the built drivers

Built on 2026-12-27 with LLVM 22.1.8 and Microsoft's kit 10.0.26100.6584. Settings: `driver-env.sh`. Files: `build/drivers/`, with checksums in
`SHA256SUMS.txt`. Nothing was installed or started.

- **30 of 30 built**, all ARM64. Touch ID was left out on purpose. The SSD driver was also built in a version for starting from the internal
  SSD (`nvme-internal-boot`).
- **Graphics (`agx-wddm`): core driver built, passes the stack check.** The project allows 8,192 bytes of kernel stack for one chain of calls.
  The driver used 12,560 and now uses 8,064. That is inside the limit, but only by 128 bytes, so a later change can push it over again.
  - **What changed** (`patches/glass-graphics-smaller-stack.patch`, 14 files): large working tables moved from the stack to the job and adapter
    records; three functions kept separate; the crash record split out but still on the crashing stack, where Windows crash dumps look for it.
  - **Drawing output unchanged:** 1.2 million made-up inputs gave the same bytes from the original and the changed code, also with leftover junk
    in the shared tables. The memory sync walk matched on 40,000 streams. All eight bugs planted on purpose were caught. Memory checker clean.
    To repeat: `build/graphics-compare/run.sh` and `walk.py`; last result in `logs/graphics-compare.txt`.
  - **Not covered by those comparisons:** the split crash record and the two old-chip fence helpers. They were moved, not rewritten, and only
    compiled and stack-checked. Two small changes in the job code (the compute submit step and the M6 `map_range`) are covered by the graphics
    host tests only.
  - **Helper files:** built, see the next section. The installer file was made again without the three optional DirectX 12 files.
- **Tests after the changes:** graphics host tests passed, the other 45 driver test groups passed, kernel safety check clean. Six of
  the project's wider checks (`integration/`: paging model, primary ownership twice, no-producer, full start, render start) don't run here: they
  fail in the same way on the untouched original.
- **Signatures and catalogs:** done later the same day, see "W16: signatures and catalogs".

## W16: the graphics helper files

Built on 2026-12-27 as files only, with llvm-mingw 20260616 and no network during the builds. To repeat: the scripts in `helper/`; logs in
`helper/logs/`. The files are in `build/drivers/j804/agx-wddm/`. Nothing was installed, and none has ever been loaded by Windows.

| File | From | Checks passed |
|---|---|---|
| `vulkan_asahi.dll` (32 MB) | Aurora Silicon's public Mesa `40be4de1` | ARM64, 3 exports, imports, load safety, DLL names |
| `dxvk_d3d11.dll`, `dxvk_dxgi.dll` | DXVK `1a5919b7` with the project's 23 patches | ARM64, exports, imports |
| `AuroraD3D11Triton.dll` | Our copy of Glass, unchanged | ARM64, exports, imports, built with exactly this DXVK pair |

- **Installer file:** the project's own completeness check passes. It names six files and all six are there.
- **Driver and Mesa agree on your M6:** what our driver reports for J804 was given to Mesa's own acceptance checks. 1,294,022 checks, 0 failed,
  memory checker clean; a planted mismatch was caught (`helper/tests/`). macOS shows the same layout (G18G, 2 groups of 6 cores, all active).
  The chip revision it shows, 0x11, is one the driver accepts. macOS does not show the GPU's own revision separately.
- **Driver interface tests:** 9,231 checks passed, twice (once with the memory checker), and the layout matches Microsoft's headers.
- **Triton tests:** host tests and gate tests passed. One extra check (`build-vendor-check.sh`) reports `malloc`, `free` and `wcstoul` as
  missing. That is a false alarm from its own out-of-date list: the finished file gets all three from Windows' C library.
- **Shader compiler:** 4,133 of 4,133 tests pass in release mode, which is what the Windows file uses. In debug mode one of 4,145 stops on an
  internal check that looks at a result the compiler has already given up on and will redo. Release builds do not contain that check.
- **Mesa's other tests on this Mac:** 210 test programs passed and 265 could not be built, because they need Linux or a real graphics device. Four
  failed: the debug check above, one that needs Linux, and two whose helper programs could not be built here.
- **DLL names list:** the project's check stopped the first build on names it did not know. Each was traced to its source line and added to our
  copy of the list with that source. In this Mesa version the Windows display code really opens `d3d11`, `dxgi`, `dcomp` and
  `d3dcompiler_47`, from System32 first; in the version the project reviewed it did not.
- **Limits to know:** Mesa itself calls M6 support experimental, and says "rendering is unqualified". Our Mesa is newer than the version the
  project tested with this driver. The files in that folder are not signed; the signed copies are in `build/packages/`.

### Khronos's Vulkan loader (`vulkan-1.dll`)

DirectX 11 can't draw without it. Built on 2026-12-27 from Khronos's unchanged source, at the exact versions the project names (loader `59a70594`,
headers `d314eae7`), with the project's own script and no network. It is in `build/drivers/j804/vulkan-loader/` with its licence (552 KB).

- **File checks:** ARM64, load safety passes, only Windows' own DLLs are needed, and all 265 functions on Khronos's list are there with none extra.
  A second build gave exactly the same file.
- **Khronos's own tests, built for this Mac:** 625 of 625 pass, twice (once with the memory checker). They use pretend drivers and test the same source, not
  the Windows file itself. The Windows-only parts, such as reading the registry, were read but not run.
- **A mistake of mine, fixed:** the first run had 23 failures, because my test setup left out the ARM code. The Windows file always had it. Its
  offsets were checked against the Windows layout, and a planted wrong value was caught.
- **Finding our driver:** `asahi_d3dkmt_icd.json` follows the loader's rules, so by its source it will look for `vulkan_asahi.dll` in the driver's own folder.
- **Where it goes:** `Windows\System32`. Khronos's documents and the project's own check after start both expect it there. The graphics driver's
  installer file does not copy it, so it is a separate step.

## W16: signatures and catalogs

This was the first set, signed with Microsoft's test certificate. It is now in `build/packages-microsoft-cert/`. **Use `build/packages/`**, see W16B below.

Made on 2026-12-27 as files, on this Mac, without a virtual machine and with the network blocked. Nothing was installed or started.

- **How:** `signing/make-packages.py` signs the driver files with `osslsigncode` and Microsoft's public test certificate, the way the project does.
  `signing/make-catalog.py` then writes each catalog, and that is signed too. Before, only Microsoft's `makecat` could write them, inside Windows.
- **Result:** `build/packages-microsoft-cert/`, checksums in its `SHA256SUMS.txt`. 31 packages (30 with different names; the SSD driver has two versions), plus
  `AppleTso.sys` and `AppleCpuFreqPep.sys`, which have no installer file and need no catalog. 25 files were signed now, 13 were signed before.
  The files in `build/drivers/` were not changed.
- **Not signed:** `vulkan-1.dll` and the small helper programs. No installer file copies them.

| Check | Result |
|---|---|
| Rebuild a genuine `makecat` catalog (osslsigncode's `unsigned.cat`) | 3,073 of 3,073 bytes the same |
| Rebuild parts of 123 genuine Microsoft catalogs | All the same |
| Signed files have the same code as the built drivers | 68 of 68 |
| Signatures of driver files and catalogs, worked out separately | 38 of 38 and 31 of 31 right |
| The project's own hash checker and its installer checker | 31 of 31 packages, 32 of 32 files |
| Catalog lists exactly the package's files | 31 of 31 |
| Planted faults: changed file, catalog or signature, wrong certificate, wrong catalog, broken chain | All caught |

To repeat: `signing/test-against-makecat.py`, `signing/test-against-genuine.py`. The two package scripts were changed in W16B and now work for the new set.

- **The rebuilt `makecat` test has a limit:** for six of its seven files we have only the hashes, and its page hashes were taken over, because our
  catalogs don't use page hashes.
- **The test certificate ends on 6 January 2027**, and the signatures have no time stamp. After that date `osslsigncode` calls the certificate
  expired. Windows may then refuse to install the drivers. No Microsoft page was found that says what Windows does in this exact case.
- **The interrupt driver (`aic-hal`) is the biggest unknown.** It uses a special test certificate with the same end date. A Microsoft article from
  2018 (KB 4131991, Windows 10 1709) says files signed with an older copy of that certificate did not load, even in test mode. It gives no reason.
- **OpenSSL does not accept Microsoft's test root certificate** (a field is missing), for any file signed this way. So the signatures were
  checked by calculation, link by link, up to that root.
- **Camera (`isp`):** the project's recipe names the Windows version `10.0`. Ours says `10.0_ARM64`, like all its other recipes.
- **Not covered:** whether Windows accepts any of this. That shows only when Windows runs.

## W16B: our own signing certificates

Made on 2026-12-27 as files in the project folder, with the network blocked. Nothing was installed, and nothing went into this Mac's keychain.

| Certificate (`signing/certificates/`) | For | Valid | SHA-256 |
|---|---|---|---|
| `WinonMac-Drivers.cer` | All drivers except the next one | 2020-01-01 to 2036-12-31 | `713E4736A4F6DCD9A18FE8D26D19E7053F4D9372CF9A95FC07830A9EE3872056` |
| `WinonMac-Interrupt-Driver.cer` | The interrupt driver (`aic-hal`) | Same | `C0D2A92FF5AA8B40B9B28BD9B296CA431CFF5F3E38D8D4F8436BFAB9B8AF1340` |

- **Why from 2020:** that is the earliest date the startup firmware's clock can give, so a wrong clock can't make the certificates "not valid yet".
- **What they can do:** sign code only. They can't vouch for other certificates or websites. They hold no personal details.
- **Private keys:** `signing/private/`, readable by you only, with no password. FileVault is on, so the disk is encrypted. Never share that folder.
  `signing/make-certificates.sh` refuses to replace existing keys.
- **Packages:** `build/packages/`, checksums in its `SHA256SUMS.txt`. 31 packages plus a spare for the interrupt driver, and `AppleTso.sys` and
  `AppleCpuFreqPep.sys`. No Microsoft signature is left outside the spare. The files in `build/drivers/` were not changed.
- **The project does the same for one M3 Mac** (`targets/j514s`): its own certificate for normal drivers, Microsoft's special one for the interrupt
  driver. That is why the spare exists.

| Check (`signing/check-packages.py`) | Result |
|---|---|
| The new checks on the old packages, before the certificates existed | Failed, as they should |
| Same code as the built drivers | 70 of 70 files |
| Signatures of driver files and catalogs, worked out separately | 39 of 39 and 32 of 32 right |
| `osslsigncode`'s full check, as if on 9 January 2027 and in June 2036 | 67 of 67 valid. Microsoft's certificate is expired on that first date |
| The project's own hash and signature checkers | 32 of 32 packages, 33 of 33 files |
| Planted faults: changed file, catalog or signature, wrong certificate, another driver's catalog | All caught |
| Private keys | Belong to the certificates; not in any package |

- **For W18 and W19:** Windows needs test mode, and both certificates in its "Trusted Root" and "Trusted Publishers" lists. The spare needs
  Microsoft's three from `build/packages/certificates/` instead. Install only one of the two interrupt driver packages.
- **Not covered:** whether Windows accepts these certificates. The interrupt driver is the biggest unknown, because it is checked very early in the start.

## W18 part A: files for the first Windows start

| File | SHA-256 |
|---|---|
| Windows 11 for Arm, 26300.9457, English (United States) | `8992f2d2cfd2fa647e579e9eb31fc21f34da8333c29b6170fde17d2ed6623e9c`, same as Microsoft's |
| `build/winpe/26300.9457/windows-ram.img` (small Windows, packed) | `b0e181a149391e312cf6ba4370140e411208e42dba5d10dfc2447e1aee270a72` |
| `build/aura/windows-no-touchid-1116/build/aura.bin` (with fix 1116) | `cc8db395b1fcb699ad9b5047ec59346b9e3d62be7a222bb334752f6ad36fb753` |

- **Changes in our copy of aura:** the SSD lock (`patches/aura-windows-ssd-lock.patch`) and the project's fix 1116 (`patches/aura-1116-from-project.patch`).
- **Tests:** 2,712 pass; 15 fail and 11 can't run, the same names as without our changes (`logs/aura-pytest-1116.log`). They need Apple restore files or another compiler version.
- **Build check:** a build without the fix gives the old file again, except for its 20-byte build ID. With the fix, 2 of 2,454 functions differ.
- **Not covered:** nothing here has run on the Mac. The lock and the fix are tested on paper only.
