# Real Windows on Mac hardware: M1 first, then M6

_Status: approved 2026-12-27_ (W1 and W2 only; every later stage needs its own yes)

Written 2026-12-27. All work and files for this project stay in this folder, `WinonMac`.

## Goal

Start real Windows 11 for Arm directly on Mac hardware, with macOS switched off while Windows runs and
no virtual machine inside macOS. Prove it on a spare 2020 M1 MacBook Air, then work towards the M6.

## What we know today

- **M1 works, as an experiment.** [windows-on-m1](https://github.com/paulsmir/windows-on-m1) runs Windows 11
  on one model only, the 2020 M1 MacBook Air (`J313`). One person develops it.
- **Its newest version can't be built from public code.** One required piece was never uploaded
  ([issue 4](https://github.com/paulsmir/windows-on-m1/issues/4), open since 2026-11-21, no reply; checked
  2026-12-27). There is no ready-made download either. W1 showed that the August 2026 version does build.
- **Two ways to start it, and they differ a lot:**

  | | On its own | With a second Mac connected by USB |
  |---|---|---|
  | Starts Windows | Yes, tested by the developer in August 2026 | Yes |
  | Graphics driver, Wi-Fi, fast SSD | Not yet | Yes |
  | Known trouble | Pauses of about 20 seconds; about 5 to 6 of 8 GB memory usable | Still experimental |

- **Unfinished on M1 in both ways:** built-in speakers, camera, sleep, external display.
- **A thin layer stays under Windows.** `m1n1` runs below it, because Windows expects a different interrupt
  controller from Apple's.
- **M6 has very little so far.** `m1n1` recognises the M6 processor. Asahi Linux lists every other M6 part as
  not being worked on.
- **New on 2026-12-22, from news reports only:** [Aurora Silicon](https://appleinsider.com/articles/26/12/22/aurora-silicon-beta-brings-linux-to-every-apple-silicon-generation),
  a project built on Asahi, released a Linux beta for M1 to M6 Macs. It was tested on the M6 Mac mini. Linux is not
  Windows, but its M6 work could shorten W7 to W13. W7 checks this.

## Approaches considered

| Approach | For | Against |
|---|---|---|
| **M1 first, then M6 (chosen 2026-12-27)** | Learn on something that already runs; small cost before the big decision | Needs a spare M1 Air |
| M1 only | Cheapest, shortest | Never reaches the M6 |
| M6 only | Straight to the goal | No drivers, no working example, high chance of failing |

## Rules

1. Each stage starts only after you say yes to it. You are told first what it will do.
2. Your main M6 MacBook's disk is never repartitioned, and its startup security is never changed. It is only used
   to build software and to control the test Mac over USB.
3. The test Mac holds no personal data and is backed up first. A mistake can erase it, including macOS.
4. Apple's drivers are not copied. New drivers are written from published information and from watching how the
   hardware behaves.
5. Windows comes only from Microsoft's official download, with your own licence.
6. The other M1 project, NWOAS, is not used. Its licence excludes Claude.

## Stages

Sizes are time limits, not promises. When a limit is reached, work stops and you decide whether to go on. The M6
limits (W9 to W13) are budgets: nobody has done this work, so there is no reliable estimate.

| # | Stage | Gives | Size | Waits on you |
|---|---|---|---|---|
| W1 | Build check on your M6 | **Done 2026-12-27** Proof that the M1 software can be built. The August version builds completely; the newest one still lacks the missing piece. No Mac is modified beyond installing build tools | 3 days | Nothing |
| W2 | Get the test Mac | **Started 2026-12-27** A spare 2020 M1 MacBook Air and accessories. The checklist is ready; the Mac is not bought yet | 1 week | Buy or borrow the items in `M1-AIR-BUYING-CHECKLIST.md` |
| W3 | Back up and make space | A tested backup, free space for Windows, and proof that macOS still starts | 1 day | Your password and the power button on the test Mac; yes before the disk is changed |
| W4 | Windows on its own | Windows 11 starts from the M1's own SSD with basic graphics | 2 days | Your Windows licence; yes before Windows partitions are created |
| W5 | Windows with full drivers | Graphics, Wi-Fi and fast SSD, with your M6 connected by USB. Wi-Fi and the fast SSD need the developer's missing piece | 1 week | The developer's reply (asked on 2026-12-27) |
| W6 | M1 report and decision | What works, speed against macOS, and a clear stop or continue | 2 days | Decide whether to go on to M6 |
| W7 | M6 study on paper | List of what differs from M1, what can be reused from M4 and M5 work, and a cost range | 1 week | Nothing |
| W8 | Get a spare M6 | A second M6 Mac for testing. A Mac mini is simpler: no built-in screen, keyboard, trackpad or battery to support | 1 week | Buy a spare M6, or stop here |
| W9 | First start on M6 | `m1n1` starts on the spare M6 and shows text on a screen | 4 weeks | Decide to continue or stop |
| W10 | Windows desktop on M6 | SSD, interrupts and startup firmware work; Windows reaches its desktop with basic graphics | 12 weeks | Decide to continue or stop |
| W11 | Everyday parts on M6 | USB, keyboard, trackpad, network | 12 weeks | Decide to continue or stop |
| W12 | Comfort parts on M6 | Sound, battery, sleep | 12 weeks | Decide to continue or stop |
| W13 | M6 graphics driver | Real graphics speed. The hardest part, and it may not succeed | 26 weeks | Decide to continue or stop |

## What you need for M1

The full list, with prices and checks to do before paying, is in `M1-AIR-BUYING-CHECKLIST.md`. In short:

- 2020 M1 MacBook Air (model A2337, identifier `MacBookAir10,1`), 8 GB memory and 256 GB storage. No other M1 Mac will do.
  This matches the developer's Mac. More memory gains little: on its own, this version gives Windows at most 8 GB.
- USB-C hub with Ethernet, wired USB keyboard and mouse, Ethernet cable. This version has no Wi-Fi in Windows.
- USB stick, 32 GB or larger, that can be erased.
- USB-C cable that carries data and charging, to connect it to your M6.
- External disk for the backup.
- A Windows 11 licence, bought only when W4 starts.

## W1 result (2026-12-27): passed

**What was built:** the developer's August version, `j313-8core-native-input-v1`: Windows with all 8 cores and the
built-in keyboard and trackpad, basic graphics.

| Check | Result |
|---|---|
| Main firmware against the developer's published, hardware-tested file | Identical |
| Stand-alone startup image (`boot.bin`) made and accepted by the project's checker | Yes |
| Project's own tests | All passed: 306 Python tests and all of `m1n1`'s self-tests |
| `m1n1` startup layer against the developer's published file | Different. It passes its tests, but the reason is not proven. A newer Rust compiler is the likely cause |
| Tried on a real M1 Mac | No. That is W3 and W4 |

The developer tested this version with a second Mac connected. Starting this exact version on its own was not tested.

**What can't be built yet:** the newest version, which adds Wi-Fi and the fast SSD. All of its firmware versions with
those parts need the missing piece. A September to October version with early graphics uses only public pieces and may
build; this was not tried.

**Where things are**

- `windows-on-m1/dist/j313/release/`: the startup image for a Mac on its own.
- `windows-on-m1/dist/j313/debug-monitor/`: the image for testing with a second Mac.
- `message-to-developer.md`: the message to the developer, [posted 2026-12-27](https://github.com/paulsmir/windows-on-m1/issues/4#issuecomment-8112871451). No reply yet.
- `logs/`: full build logs. `tools/`: two small helper scripts for the build.

**What was added to your M6:** LLVM 22 with its linker (`llvm@22`, `lld@22`), `dtc`, Homebrew's small helper packages for
them, one Rust add-on (`aarch64-unknown-none-softfloat`), and a separate build container named `winonmac`, now stopped.
The disk layout and startup security were not touched.

## Risks

| Risk | What we do |
|---|---|
| The missing piece never arrives | The August version still works for W3 and W4. W5 would then have no Wi-Fi or fast SSD |
| The test Mac is erased | Backup first, no personal data; macOS can be restored from a second Mac |
| Some games and secure programs refuse to run | The drivers are test-signed, which anti-cheat software often rejects. Checked in W6 |
| M6 security blocks the method used on M1 | Apple changed this from M4 on. W7 studies it before you buy a spare M6 |
| M6 work never reaches good graphics | You can stop after every stage |
| You want to share the result | `m1n1` is under GPL 2.0, so its changed source must be published with it |

## Not included

- Running Windows and macOS at the same time.
- Intel Macs, and any M1 Mac other than the 2020 Air.
- Touch ID and the Neural Engine in Windows.

## Sources

- [windows-on-m1: status](https://github.com/paulsmir/windows-on-m1),
  [install guide](https://github.com/paulsmir/windows-on-m1/blob/main/documentation/INSTALL.md),
  [build guide](https://github.com/paulsmir/windows-on-m1/blob/main/documentation/BUILD.md),
  [known limits](https://github.com/paulsmir/windows-on-m1/blob/main/documentation/LIMITATIONS.md),
  [starting on its own](https://github.com/paulsmir/windows-on-m1/blob/main/docs/STANDALONE_BOOT.md)
- [Asahi Linux: what works on each chip](https://asahilinux.org/docs/platform/feature-support/overview/)
- [Asahi Linux progress report, Linux 7.3](https://asahilinux.org/2026/11/progress-report-7-3/)
- [m1n1](https://github.com/AsahiLinux/m1n1)
