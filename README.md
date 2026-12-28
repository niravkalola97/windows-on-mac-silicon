# Windows on Mac silicon

Real Windows 11 on a 14-inch M6 MacBook Pro. The working name in the files is `WinonMac`.

Start real Windows 11 for Arm directly on an M6 MacBook Pro (`Mac18,1`, board `J804`, chip `T8152`), with macOS
switched off while Windows runs and no virtual machine.

**By:** Nirav Kalola ([niravkalola97](https://github.com/niravkalola97)): idea, decisions, and every start and test on the Mac.
Code, tools and notes were written with [Claude Code](https://claude.com/claude-code).

**Status: stopped on 2026-12-28. Windows has not started yet.**

| | Result |
|---|---|
| Works | Our own startup file runs on this Mac (2026-12-27) |
| Works | A fault that left no memory for Windows is found and fixed: 25 of 32 GB are free for it now |
| Works | The Windows firmware started for the first time (2026-12-28, 11:03) |
| Open | It stopped after about 44 ms with a memory error (`guest SError`, ESR `0xbe000000`). The address is not known |
| Built, never tried in Windows | 30 drivers, the graphics helper files and 31 installer packages |

macOS stayed intact in all of this.

## Where to read

| File | What it is |
|---|---|
| [WINDOWS-ON-MAC-PLAN.md](WINDOWS-ON-MAC-PLAN.md) | The whole plan: goal, rules, stages, risks |
| [W18-MACBOOK-ALONE.md](W18-MACBOOK-ALONE.md) | The starts from a USB stick, the faults found, and **the next step** (part 4) |
| [W18-FIRST-WINDOWS-START.md](W18-FIRST-WINDOWS-START.md) | What the first Windows start needs |
| [W17-WAY-A-STEPS.md](W17-WAY-A-STEPS.md) | The separate startup volume, step by step, and how to undo it |
| [m6/SAFETY-RESULTS.md](m6/SAFETY-RESULTS.md) | What the software can write to the disk, tests and checksums |
| [question-to-developers.md](question-to-developers.md) | Our question to the project ([Glass issue 297](https://github.com/aurora-silicon/Glass/issues/297)), no answer by 2026-12-28 |

| Folder | What is in it |
|---|---|
| `m6/patches` | All our code changes. `aura-complete.patch` and `Glass-complete.patch` hold everything; the others show single topics |
| `m6/signing` | Makes certificates, catalogs and signed driver packages on a Mac, without Windows |
| `m6/helper` | Builds the graphics helper files |
| `m6/build` | Our small scripts for Recovery and tests, and checksum lists. No built files |
| `m6/logs`, `logs` | Records and photos of each start |
| `test-logs.tar.gz` | The raw logs of all builds and tests, packed. `tar -xzf test-logs.tar.gz` puts them back in their folders |
| `tools` | Fills the USB stick, builds the startup file, practises the Recovery steps |

## Get the source back

```bash
bash restore-sources.sh
```

It fetches the three open projects at the exact versions used here and applies our changes:

| Project | Version | Our changes |
|---|---|---|
| [aura](https://github.com/aurora-silicon/aura), startup layer | `ebaa91f3` | 19 files |
| [Glass](https://github.com/aurora-silicon/Glass), Windows drivers | `0443d835` | 19 files |
| [mu](https://github.com/aurora-silicon/mu), firmware | `76db83f7` | None |

The scripts contain the original folder, `/Users/mac/Documents/WinonMac`. Change it if yours is elsewhere.

## Left out on purpose

- **Private signing keys.** They stay on the owner's Mac. `m6/signing/make-certificates.sh` makes new ones.
- **Windows and Microsoft's driver kit.** Microsoft's terms don't allow sharing them. The plan names the exact versions.
- **Built files** (startup file, firmware, drivers). They can be built again from the source.
- **The other projects' own source.** See above.

## Careful

This changes startup security for one separate volume, and the drivers are test-signed. Don't try it without a tested
backup. The volume IDs in the scripts belong to one Mac; on another Mac the scripts stop.

## Licences

The changes to `aura` are under GPL-2.0-only, like `aura`. The changes to `Glass` are under MIT, like `Glass`.
`enroll-stage1.sh` comes from `aura` (GPL-2.0-only). No licence has been chosen for the rest.
