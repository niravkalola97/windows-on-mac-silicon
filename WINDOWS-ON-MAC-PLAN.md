# Real Windows on your M6 MacBook Pro

_Status: stopped 2026-12-28, on the owner's word_ (approved 2026-12-27; W14 and W17 are done, W18 is not finished, W19 to W21 were not begun)

Rewritten 2026-12-27 for your own Mac, with no Mac to buy. The earlier "M1 first" version is in
`logs/old-plan-m1-first.md`. All work and files stay in this folder, `WinonMac`.

## Where it stopped (2026-12-28)

- **Reached:** our own startup file runs on this Mac, and the Windows firmware started once, at 11:03. **Windows itself has never started.**
- **Open problem:** a fraction of a second later the firmware's start ended with a memory error (`guest SError`), very likely from `aura`'s side. Which memory it was is not known.
- **To go on:** build the third startup file described in part 4 of `W18-MACBOOK-ALONE.md`. It shows the address of the error.
- **Still on the Mac:** the volume `WinStart` with lowered security for that volume only. The startup disk is Macintosh HD again (since 2026-12-28, 14:24). "Install macOS updates" is on again (since 2026-12-28). Nothing was removed.

## Goal

Start real Windows 11 for Arm directly on your 14-inch M6 MacBook Pro, with macOS switched off while Windows runs,
no virtual machine inside macOS, and as much of the hardware working as possible. macOS stays installed.

## Your Mac

14-inch MacBook Pro, M6, 12 cores, 32 GB (`Mac18,1`, board `J804`, chip `T8152`), macOS 27.3.1, 1 TB disk with about
132 GB free after W14. Time Machine is set up on a disk named "Ex Volume", connected on 2026-12-27.

## What we know today (checked 2026-12-27)

- **There is Windows software for your exact model.** [Aurora Silicon](https://github.com/aurora-silicon/Glass) publishes
  a startup layer (`aura`), firmware (`mu`) and Windows drivers (`Glass`). All three have parts for the `J804`.
- **Our startup file runs on your Mac (2026-12-27, W17). Windows on it is still not proven.** The project lists the `J804` as "awaiting physical HW test". One line on
  its front page says Touch ID was checked on a `J804`; its detailed pages say no. W15 asks.
- **On other Macs it runs, by the project's own reports.** On the M5 MacBook Air and the 16-inch M3 Max it reports graphics,
  Wi-Fi, sound, camera, keyboard, trackpad and sleep working in Windows.
- **Linux has started on your model.** [One contributor](https://github.com/aurora-silicon/linux/discussions/1222) reports the
  SSD, Wi-Fi, screen, battery and graphics working. That uses the same startup layer.
- **A second report, from 25 December 2026:** an owner of your model started Fedora Linux to the desktop with the same startup layer
  ([evidence](https://github.com/aurora-silicon/hardware-validation/blob/main/evidence/j804/20261225-fedora45-96.md)). Their Mac had macOS 27.2 firmware, yours has 27.3.
- **Your startup firmware is a version it knows.** Yours is 20457.61.4, the number it lists for macOS 27.3. Your
  graphics firmware (3514.60.8) matches too.
- **A thin layer stays under Windows.** `aura` calls itself a hypervisor. It runs below Windows because Windows
  expects some parts that Apple's chips do not have. It is not an app or a virtual machine inside macOS.
- **Licences allow this work.** `Glass` is MIT, `aura` is GPL 2.0, `mu` is mostly BSD or MIT. The project publishes rules for AI
  assistants instead of banning them.
- **Not found yet:** a step-by-step guide for installing Windows this way. One owner of a 14-inch M2 Pro reports Windows 11 starting from
  the internal SSD without a second computer ([Glass issue 283](https://github.com/aurora-silicon/Glass/issues/283)).

## What W14 found (2026-12-27)

- **It builds, and nothing that failed in its tests is about the M6.** One M6 test, for closing the SSD safely, was broken in the project.
  It passes after a small repair in a separate copy.
- **The Windows SSD driver is the main danger.** As supplied it can write over macOS. With its write limit set, it stays inside the Windows area.
- **Touch ID stays out.** Its code writes to the area macOS starts from.
- **A second computer is needed for the first Windows start (W18),** and to see why a start failed. A borrowed Mac or Linux computer will do. Without one, Windows needs its own partition first (W19).
- **There is no automatic way back on the M6.** If a start hangs, you hold the power button and choose macOS.

Details, tests and checksums: `m6/SAFETY-RESULTS.md`.

## Approaches considered

| Approach | For | Against |
|---|---|---|
| **Your M6 only (your choice, 2026-12-27)** | Nothing to buy; straight to the goal; the M6 software already exists | It is your only Mac and holds your data, so a mistake costs more |
| M1 first, then M6 (dropped) | Tests on a Mac with no data on it | You would have to buy a Mac |
| Wait until someone else starts it on a `J804` | Lowest risk to you | No date for it |

## Rules

1. Each stage starts only after you say yes to it. You are told first what it will do.
2. Until you say yes to W17, your Mac's disk and startup security are not changed and nothing new is started on it.
3. W17 does not start without a fresh backup that has been tested.
4. macOS and Apple's Recovery partition are never deleted.
5. Apple's drivers are not copied. The project's tools may read firmware files from your own Mac for use on that same Mac.
6. Windows comes only from Microsoft's official download, with your own licence.
7. The NWOAS project is not used. Its licence excludes Claude.
8. Windows never gets an SSD driver that can write outside its own area.
9. Touch ID in Windows stays off.

## Stages

Sizes are time limits, not promises. When a limit is reached, work stops and you decide whether to go on.

| # | Stage | Gives | Size | Waits on you |
|---|---|---|---|---|
| W1 | Build check of the M1 software | **Done 2026-12-27** Proof that this Mac can build this kind of software | 3 days | Nothing |
| W14 | Build the M6 startup software and check its safety | **Done 2026-12-27** The startup layer and firmware for your model, built and tested as files only. A list of everything they could write to your disk, and whether a second computer is needed (`m6/SAFETY-RESULTS.md`). Nothing from it was started on your Mac | 1 day | Nothing |
| W15 | Ask the project | **Started 2026-12-27** Question posted as [Glass issue 297](https://github.com/aurora-silicon/Glass/issues/297), no answer yet. Gives an answer on whether this version has ever started on a real M6 MacBook Pro, and how they install Windows | 1 week | Nothing; waits on the developers' answer |
| W16 | Build the Windows drivers | **Built 2026-12-27, not released** All 30 drivers, the four graphics helper files and `vulkan-1.dll` are built as files. The drivers are test-signed, and all 31 installer packages have their catalog file, made on this Mac without a virtual machine. The SSD driver writes nothing unless its limit is set. Not tried in Windows. Signed again in W16B, because Microsoft's test certificate ends on 6 January 2027. DirectX 12 files left out | 2 days | Nothing |
| W16B | A signing certificate that lasts | **Built 2026-12-27, not released** Our own two test certificates, valid to the end of 2036, and all packages signed again with them. The interrupt driver is there twice: with our certificate, and as a spare with Microsoft's, which ends on 6 January 2027. The private keys stay in `m6/signing/private`. Not tried in Windows | 1 day | Nothing |
| W17 | Back up, make space, first start | **Done 2026-12-27** Backup made and tested with one folder (39 of 39 files the same). Way A, part A is done: last backup, macOS 27.3.1 installed on the new volume `WinStart`, our two startup files copied there and the real IDs filled in (`W17-WAY-A-STEPS.md`). Part B is done (2026-12-27, 22:01): security is lowered for `WinStart` only, our file is added, and Macintosh HD is the startup disk again with Full Security. Part C is done (2026-12-27, 22:18): our file started on this Mac, showed its text and waited, and normal macOS came back unchanged. The partitions and the security of Macintosh HD are not changed. See "W17: before the disk is changed". Gives a tested backup, then a separate small startup entry that shows text on the screen and returns to macOS. No Windows yet | 2 days | Nothing |
| W18 | First Windows start | **Started 2026-12-27** Stopped 2026-12-28, not finished. Part A is done, files only: Windows 11 downloaded (8.5 GB, checksum right), the small Windows packed, the SSD locked, and the folder for the second computer made. Fix 1116 is added, built and tested on paper, and the folder is renewed. Part B has started: the folder is on the disk "My Passport", checked. There is no second computer, so the check there is not done. The way with only your MacBook (Windows on a USB stick, no disk change) has its startup file since 2026-12-28: built and tested as files only, not started (`W18-MACBOOK-ALONE.md`, part 1). The USB stick with Microsoft's files is ready too (part 2), and the startup file is on `WinStart` (part 3). First start on 2026-12-28: our file stopped before Windows, because a fault in the project's code finds no memory for Windows on this Mac. The cause is proven. The fix is built and tested since 2026-12-28, files only, and `WinStart` uses it since the second visit to Recovery (10:53). Second start on 2026-12-28 (11:03): the fix works and the Windows firmware started, then stopped after a moment with a memory error on `aura`'s side. The exact place isn't known yet, because our file doesn't show it. Windows has not started. See `W18-FIRST-WINDOWS-START.md`. Gives Microsoft's own small Windows, unchanged, running from memory, with the SSD closed to it. Either a second computer sends Windows over USB-C, or your Mac starts it alone from the stick | 1 week | Project stopped on your word, 2026-12-28. To go on: your yes to a third startup file, see part 4 of `W18-MACBOOK-ALONE.md` |
| W19 | Windows 11 on your SSD | Windows 11 in its own space beside macOS, with screen, SSD, keyboard and trackpad | 1 week | Your Windows licence; your yes |
| W20 | The rest of the hardware | Graphics, Wi-Fi, Bluetooth, sound, camera, USB-C, battery and sleep, tested one by one and fixed where possible | 8 weeks | Decide what matters most |
| W21 | Speed | Windows measured against macOS on your Mac, and tuned | 1 week | Nothing |
| W2 | Get the test Mac (replaced by W14) | No purchase needed | 1 week | Nothing |
| W3 | Back up the test Mac (replaced by W17) | See W17 | 1 day | Nothing |
| W4 | Windows on its own on M1 (replaced by W19) | See W19 | 2 days | Nothing |
| W5 | Windows with full drivers on M1 (replaced by W20) | See W20 | 1 week | Nothing |
| W6 | M1 report and decision (replaced by W14) | See W14 | 2 days | Nothing |
| W7 | M6 study on paper (replaced by W14) | See W14 | 1 week | Nothing |
| W8 | Get a spare M6 (replaced by W14) | No purchase needed | 1 week | Nothing |
| W9 | First start on M6 (replaced by W17) | See W17 | 4 weeks | Nothing |
| W10 | Windows desktop on M6 (replaced by W19) | See W19 | 12 weeks | Nothing |
| W11 | Everyday parts on M6 (replaced by W20) | See W20 | 12 weeks | Nothing |
| W12 | Comfort parts on M6 (replaced by W20) | See W20 | 12 weeks | Nothing |
| W13 | M6 graphics driver (replaced by W20) | See W20 | 26 weeks | Nothing |

## W16: what is needed from Microsoft

Three packages from Microsoft's own account on nuget.org, version 10.0.26100.6584. You accepted both licences on
2026-12-27. Downloaded the same day into `m6/`, and all three match Microsoft's published checksums. The kit must not be shared.

| Package | Download | Unpacked | Terms |
|---|---|---|---|
| `Microsoft.Windows.WDK.ARM64` (driver kit) | 46 MB | 170 MB | [WDK terms](https://www.nuget.org/packages/Microsoft.Windows.WDK.ARM64/10.0.26100.6584/License) |
| `Microsoft.Windows.SDK.CPP` | 160 MB | 683 MB | [SDK terms](https://aka.ms/WinSDKLicenseURL) |
| `Microsoft.Windows.SDK.CPP.arm64` | 104 MB | 404 MB | Same SDK terms |

Also `osslsigncode` from Homebrew (GPL 3.0, free), to put a test signature on the drivers. Touch ID is left out, so 30 of the 31 drivers in
the project's list for the `J804` would be built. The project makes the drivers' catalog files with Windows running in a virtual machine.
We don't: `m6/signing/make-catalog.py` writes them on this Mac (2026-12-27). Finished packages: `m6/build/packages/`. Checks: `m6/SAFETY-RESULTS.md`.

## W16: what the graphics helper files need

Looked up, approved, downloaded and built on 2026-12-27. The graphics driver needs four helper files. Three more, for DirectX 12, are optional and were not built:
the project's own packaging leaves them out of the installer when they are missing.

| Download | For | Size | Licence |
|---|---|---|---|
| [Aurora Silicon's Mesa](https://github.com/aurora-silicon/mesa/tree/unified-windows), source | `vulkan_asahi.dll` | about 65 MB | Mostly MIT; some files have their own free licence |
| [DXVK](https://github.com/doitsujin/dxvk) and its 5 parts, source | `dxvk_d3d11.dll`, `dxvk_dxgi.dll` | about 15 MB | zlib; parts MIT, Apache 2.0 and MinGW-w64 |
| [llvm-mingw 20260616](https://github.com/mstorsjo/llvm-mingw/releases/tag/20260616), ready-made compiler | All four | 122 MB | ISC and Apache 2.0, plus its parts' own licences |
| SPIRV-Tools, SPIRV-Headers, DirectX-Headers, SPIRV-LLVM-Translator 22.1.9, zlib, source | Vulkan | about 15 MB | Apache 2.0, MIT, LLVM (NCSA), zlib |
| Meson, Mako, MarkupSafe, PyYAML, packaging, from PyPI | Building | 1.6 MB | Apache 2.0, MIT, BSD |
| `ninja`, `pkgconf`, `glslang`, `spirv-tools`, `spirv-headers`, `ripgrep`, `pcre2`, from Homebrew | Building | 9 MB | Free; part of `glslang` is GPL 3.0 |

- **Total: about 230 MB.** Sizes with "about" are estimates, because GitHub does not state them before a download.
- `AuroraD3D11Triton.dll` needs no download of its own: its source is in our copy (MIT) and the Microsoft headers are already here.
- Optional DirectX 12 (`AuroraD3D12.dll`, `_arm64`, `_ec`): also needs `dxil-spirv` (MIT) and its parts, roughly 20 MB more.
- Only the Homebrew tools go outside the project folder.
- **Known problem, solved:** the exact Mesa version the project builds with is not public, and the public one has moved its folders since the
  build script was written. Our copy of the scripts was adapted (`m6/patches/glass-vulkan-new-mesa-layout.patch`, 3 files). It means our
  `vulkan_asahi.dll` comes from a newer Mesa (`40be4de1`, 2026-12-27) than the one the project tested.
- **One more file is needed, found while building:** DirectX 11 opens `vulkan-1.dll`, Khronos's Vulkan loader. The project has a build script
  for it (`gpu/vulkan-loader-port`, source is Apache 2.0), but the graphics driver's installer file does not include it. You approved it on 2026-12-27.
  The source (5.8 MB: loader 1.9 MB, headers 3.9 MB) was downloaded and the file built the same day. It is in `m6/build/drivers/j804/vulkan-loader/`.
- **Extra step for W20, before graphics is tried:** copy `vulkan-1.dll` into `Windows\System32` of the new Windows, because the installer file does not.
  First check whether that Windows already has one, and keep the newer.

## W17: before the disk is changed

Looked up on 2026-12-27, without changing anything.

- **Fresh backup made on 2026-12-27 at 13:27** on "Ex Volume" (1 TB, encrypted, 163 GB free). Time Machine's own log says it succeeded.
- **Restore test passed on 2026-12-27 at 13:34.** One folder was copied back from that backup with Finder: all 39 files (50 MB) are the same as the
  originals, by a byte-for-byte check and by checksums. It tests one folder, not a restore of the whole Mac. The copy is in `restore-test/`.
- **Before the disk is changed:** make one more backup, so that the newest work is in it.
- **Free space:** 120 GB of 994 GB. About 824 GB is used by your files.
- **macOS says the main partition cannot shrink at all today.** One of its own local Time Machine snapshots (26 December, 12:54) is in the
  way. Removing local snapshots deletes those restore points, so it needs its own yes, and only after the backup is tested.
- **Shrinking has gone wrong for others this week.** On an M5 MacBook Air it stopped for about 12 hours
  ([781](https://github.com/aurora-silicon/aurora-installer/issues/781)), and an M3 Max froze
  ([766](https://github.com/aurora-silicon/aurora-installer/issues/766)). Both still started macOS, and neither lost data.

| | Way A: no shrinking (recommended) | Way B: the project's installer |
|---|---|---|
| How | A second, empty macOS on its own volume in the space you already have. Only that one gets our startup file | Shrinks the main partition and adds a startup area and a small EFI partition |
| Download | Apple's macOS installer, about 18 GB | The installer and its files; size not published |
| Good | Apple supports a second macOS on a volume. The disk map stays the same. It can be removed by deleting that volume | It is also what Windows needs later (W19) |
| Bad | Uses roughly 30 to 40 GB while it is there (estimate). Shrinking is still needed for W19. Nobody describes our startup file on such a volume, the project's own Recovery tool refuses a normal macOS, and the Linux developers prefer a separate partition because it is less error-prone | The shrinking risk above. No mode without a Linux system was found, and your model is experimental in it |

- **Way A step by step,** with how to undo it: [W17-WAY-A-STEPS.md](W17-WAY-A-STEPS.md). Steps 1 to 3 were done on 2026-12-27.
- **In both ways** you do the Recovery part yourself: hold the power button, open Terminal, and type your password. The project says the lower
  security counts only for the new entry. This is checked on your Mac before and after.
- **Going back:** "Macintosh HD" stays the normal startup disk. If the test start hangs, hold the power button and choose it.

## Risks

| Risk | What we do |
|---|---|
| Your files are lost or macOS stops starting | Tested backup before W17. Everything before W17 is files only |
| The Mac does not start at all | It can be restored from another Mac over USB-C, which erases it. Before W17 we settle where: a friend's Mac or an Apple service centre |
| The first start shows nothing and the reason is unclear | A second computer connected by USB-C is needed to see why. A borrowed Mac or Linux computer will do |
| Windows writes over macOS | The SSD driver is limited to the Windows area (rule 8), and tested before Windows gets the SSD |
| A start hangs | Hold the power button, then choose macOS. The M6 has no automatic way back |
| Sound damages the speakers | Speakers stay off until the project's speaker protection is shown to work on your model |
| Windows refuses our own certificate for the interrupt driver (`aic-hal`), which normally has a special one | A spare package with Microsoft's certificate is ready (`aic-hal-microsoft-cert`). That one ends on 6 January 2027, and it is not known whether Windows checks the date for this driver |
| Someone copies our private keys and signs harmful drivers | The keys are in `m6/signing/private`, readable by you only, on an encrypted disk. Never share that folder. If it leaks: make new ones and sign again |
| Windows in test mode loads a driver signed by anyone | Known weak point of every test-signed setup. Install drivers only from our own folder |
| Some games and secure programs refuse to run | The drivers are test-signed, which anti-cheat software often rejects |
| Parts never work on your model | You can stop after every stage, and macOS stays usable |
| A macOS update breaks it | No macOS updates between W17 and W21 without checking first |
| You want to share the result | `aura` is under GPL 2.0, so its changed source must be published with it |

## Earlier work (M1)

W1 built the August 2026 version of [windows-on-m1](https://github.com/paulsmir/windows-on-m1) completely. The main firmware
was identical to the developer's published file, and all of the project's tests passed. It was never tried on an M1 Mac.

- `windows-on-m1/` (6.3 GB) and `M1-AIR-BUYING-CHECKLIST.md` are no longer needed. They can be deleted when you say so.
- `message-to-developer.md`: posted 2026-12-27 on [issue 4](https://github.com/paulsmir/windows-on-m1/issues/4#issuecomment-8112871451).
  An answer is no longer needed.
- `logs/`: build logs. `tools/`: two small helper scripts.
- **Added to your Mac:** LLVM 22 with its linker (`llvm@22`, `lld@22`), `dtc`, Homebrew's helper packages for them, one Rust add-on
  (`aarch64-unknown-none-softfloat`), and a build container named `winonmac`, stopped.
- **Added by W16:** `osslsigncode`, `ninja`, `pkgconf`, `glslang`, `spirv-tools`, `spirv-headers` and `ripgrep` with Homebrew. `pcre2` was
  already there and was left as it was. A first try used the old Intel Homebrew in `/usr/local` by mistake; it failed and left
  that copy's `cmake` 4.4.2 as it was.
- **Added by W14:** `make`, `acpica` and `nasm` with Homebrew, and a test image inside the `winonmac` container (about 9 GB with the
  container). The `m6` folder is 7 GB.

## Sources

- [Glass: Windows drivers](https://github.com/aurora-silicon/Glass) and its
  [status table](https://github.com/aurora-silicon/Glass/blob/unified-windows/docs/driver-unification.md)
- [aura: Windows on the M6](https://github.com/aurora-silicon/aura/blob/unified-windows/docs/j804-windows.md)
- [Our question to the project](https://github.com/aurora-silicon/Glass/issues/297), posted 2026-12-27
- [mu: firmware](https://github.com/aurora-silicon/mu/tree/unified-windows)
- [Installer: Recovery steps](https://github.com/aurora-silicon/aurora-installer/blob/main/macOS/Recovery/README.md) and
  [Apple: more than one macOS on a Mac](https://support.apple.com/118282)
- [Linux on the 14-inch M6 MacBook Pro](https://github.com/aurora-silicon/linux/discussions/1222)
