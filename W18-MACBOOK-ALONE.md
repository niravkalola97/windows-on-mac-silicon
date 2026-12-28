# W18 with only your MacBook

_Status: stopped 2026-12-28, on the owner's word. Parts 1, 2 and 3 done 2026-12-28. Part 4, first try 2026-12-28: our startup file started, but stopped at `Running proxy...` before Windows. The cause: a fault in the project's code finds no memory for Windows on this Mac. The fix is built and tested since 2026-12-28, files only. Since the second visit to Recovery (10:53) `WinStart` uses it. Second try at 11:03: the fix works and the Windows firmware started, then stopped after a moment with a memory error. Where it comes from is narrowed down, not proven; the next file has to show the address. Windows has not started._

**Goal:** the same as W18: see Microsoft's own Windows screen once, running from memory. But without a second computer.

**How:** Windows sits on a USB stick. The M6 firmware goes inside our startup file on `WinStart`. Your Mac starts that file, and the firmware reads Windows from the stick.

## The short answer

| Question | Answer |
|---|---|
| Can it work? | **Not known.** All the parts exist in the project's software. I found no report of them starting Windows this way on an M6 |
| Is your disk changed? | **No new partition, and macOS isn't made smaller.** Better than I said on the card. See "What I found" |
| What do you need? | A USB stick of 4 to 256 GB that may be **erased**, with a USB-C plug or adapter. Your backup disk for a fresh backup |
| What must you do yourself? | One more visit to Recovery, then the start |
| Weak point | **Nothing records what happens.** If Windows stops, we only have your photo and film |

## What I found

1. **macOS can't be made smaller today.** Apple's tool says the smallest size is the size it has now: 994.6 GB. Files and Time Machine's short-term copies on this Mac block it. So the small new area from the card can't be made now.
2. **It isn't needed either.** The firmware can start from a USB stick. The project added that on 2026-12-09, and our firmware has it, with a part written for the M6.
3. **The firmware is small.** Packed, it is 1.8 MB (31 MB unpacked). It fits inside the startup file.

A correction: my W18 page said your Mac could only do it alone with a new area on the SSD. I had missed the USB stick.

## Six things that were missing (all built in part 1)

| # | What was missing | What it does now |
|---|---|---|
| 1 | The start-alone way doesn't switch on the setting your chip needs. Without it, fix 1116 does nothing either | Switched on for chips like yours only |
| 2 | **Our SSD lock isn't in the start-alone way.** It is in the program for the second computer | Written again inside the startup file. It reads the lock back, and refuses to start Windows if the SSD is still open |
| 3 | The startup file looks for the firmware on the SSD | It takes the packed firmware from inside itself, and nothing else |
| 4 | The two USB ports for a stick may have no power. On an M6 Mac mini they have none at that moment | It wakes them the way our file already wakes the left-front port. **Whether they then power a stick on your Mac is only known after part 4** |
| 5 | The project's code can open the SSD, for other uses | Those uses are off in this file, and I checked the finished file for them |
| 6 | The start-alone build was made before fix 1116 | Built new, with everything above |

## The four parts

Each part needs its own yes. "You" means only you can do it. Claude never types your password.

### Part 1: build files only. DONE 2026-12-28

| Check | Result |
|---|---|
| New tests, written first and seen to fail | 49 of 49 pass |
| The project's whole test suite | 2,761 pass. 26 don't: the same 26 as before my changes |
| The SSD lock on your Mac's real address list | All 8 SSD areas closed and read back. Nothing else leaves the list, and the USB ports stay |
| Is the lock really tested? | I broke each protection once on purpose. The tests noticed every one |
| The packed firmware | The project's own code, run here on the finished file, unpacks exactly the firmware we built |
| Apple's tool | Accepts the file's format |
| A firmware setting that blocks a stick | None. It tries USB first, and looks at all the ports |
| The Recovery text | Practised 26 ways with stand-ins for Apple's tools, wrong answers included. All 26 end as they should |

**The first full test run found a mistake of mine:** five older tests failed because of how I had written two changes. I rewrote both, built the file again and repeated the checks. The numbers above are from after that.

**Tests on paper can't show** whether the ports power your stick, whether the firmware finds it, and whether Windows starts.

The files are in `m6/build/w18-stick`:

| File | MD5 |
|---|---|
| `aura-stick-padded.macho`, the new startup file (153 MB, mostly empty) | `629f87ae5422519084ceb144d16f2d0f` |
| `visit.sh`, the guide for Recovery | `c9e2d08c5b6bb249c4e59098212ea49e` |
| `go` and `back`, the lines you type | `1e5a18daa46d24fd28b9026a48be3c16`, `2f79cd64b46aeb17ae487093e115fd8f` |

They are not on `WinStart` yet. That is part 3. **Undo:** delete the new files.

### Part 2: the USB stick. DONE 2026-12-28

- **The stick:** SanDisk "Ultra", 61.5 GB. It held an Umbrel OS installer of 2 October 2026 and no personal files that I could find. Erased after your yes. It is now called `WINSTICK`.
- **On it:** 84 of Microsoft's files, 678 MB. All were read back from the stick and are the same as in Microsoft's download.
- Microsoft's big install file (7.6 GB) isn't on it. It is only needed to install Windows, not to start it.
- **The script,** `tools/w18/fill_stick.py`, fills it again if needed. It erases only the USB disk whose name and size you said yes to. Its 46 tests pass.
- **The firmware** reads this kind of stick, and Microsoft's signature on the start file is on its list. I read that in its source code; it isn't tried on the Mac.

**Until part 4:** don't save or change anything on the stick. **Undo:** erase it and use it as before. The Umbrel installer would have to be made again.

### Part 3: one visit to Recovery (you). DONE 2026-12-28

**Result:** the visit ended with `ALL DONE` at 09:16 (photo: `m6/logs/w18-recovery-visit.jpg`). Checked afterwards in normal macOS:

- `WinStart` now names the new startup file (its code starts with `62E8F2D5`, the W17 one with `7B3CF8AA`), and the file is in place.
- Macintosh HD still has Full Security, FileVault is on, and the three partitions are the same.
- `WinStart` was still the startup disk. Since 09:21 it is Macintosh HD again, approved by you.
- The W17 file for the way back is still there and intact.

The steps below are kept as a record.

**Done by Claude on 2026-12-28:**

- **Backup** to "Ex Volume" at 08:51, finished without errors. Tested: 8 files taken back from it in Finder are the same as the originals. This tests one folder, not a restore of the whole Mac. A check of the disk itself wasn't possible, because macOS doesn't let Claude read "Ex Volume".
- **Automatic macOS updates are off.** Security updates stay on. No update was waiting. **To do after W18: switch "Install macOS updates" on again** (System Settings > General > Software Update > Automatic Updates).
- **The files are on `WinStart`,** each compared with the original. The W17 file for the way back is intact.

**Before the Mac goes off:** save your work. Unplug everything from the USB-C ports: "Ex Volume", the stick and the hub. MagSafe stays connected.

**The visit.** Claude can't answer while the Mac is in Recovery. Go on by yourself until `ALL DONE` or `STOPPED`.

1. Screen black: hold the power button until **"Loading startup options"**. Choose **Options > Continue**. Sign in with the `WinStart` account.
2. Menu bar: **Utilities > Terminal**. Type this one line, without spaces, then press Return:

   ```text
   /Volumes/WinS*Data/go
   ```

   If it says `No such file or directory`: open **Disk Utility**, select `WinStart - Data`, click **Mount**, quit it and type the line again.
3. It asks four things: `yes`, then `y`, then `winstart` (all small letters), then the `WinStart` password (nothing shows while you type). Security was already lowered in W17, so it isn't asked again.
4. **`ALL DONE` or `STOPPED`:** take a photo.
5. Apple menu > **Shut Down**. Then hold the power button again, select **Macintosh HD**, hold **Option** and click **Always Use**. Your normal macOS starts.

Only `WinStart` changes. Macintosh HD keeps Full Security. Claude checked it before (`m6/logs/w18-before-recovery.txt`) and checks it again after.

**Undo:** type `/Volumes/WinS*Data/back` in Recovery. It puts the W17 file back. Or remove `WinStart`.

### Part 4: the start (you, about 15 minutes)

**Second try, 2026-12-28 (Mac off 11:03, back in macOS 11:09), with the corrected file: the memory fix works, and the Windows firmware started for the first time.** It ran for about 44 thousandths of a second. Then the processor reported a memory error, and our file stopped and restarted the Mac, as it should (`m6/logs/w18-second-file-stop.webp`). Windows itself has not started. Afterwards the Mac is unchanged: security, FileVault, partitions. `WinStart` is still the startup disk.

| What the photo and the source show | How sure |
|---|---|
| The firmware has its 25 GB, printed 697 characters and was in the middle of the words "Invalidating data cache" | Certain |
| The error came in while `aura` was handling one small step for the firmware (reading the state of the text port), exactly at the return from it | Certain: the error's address is the instruction right after that step |
| So `aura`'s side caused it, not the firmware, the stick, the hub or Windows | Very likely. Such errors arrive late, so the place alone doesn't prove it |
| The project met the same error (`0xbe000000`) on this chip in November 2026. The address lay in memory that Apple closes off, and only `aura`'s own map covered it. That area has been taken off the map since | Certain, from the project's history |
| Which memory it was this time | **Not known.** The processor keeps the address, but our file doesn't show it on an M6. The part that did was removed from the project on 2026-12-26 |

The project's newest version (looked at on 2026-12-28) has no fix for this and doesn't show the address either. On the M1 the same code notes such an error, clears it and goes on, at most 16 times. On the M6 it stops at the first one.

**Starting again now changes nothing useful:** the photo would not name the address either.

**Next step, needs a yes: a third startup file, files only.** Two changes, for the M6 only:

1. Show the address of the error and the name of the memory area it belongs to.
2. Clear the error and go on, at most 16 times, as on the M1. The SSD stays closed to Windows, as before. This doesn't remove the cause. It lets one visit to Recovery tell us more, and perhaps the start goes further. Not tried on an M6: the error may come back at once, then our file stops with the address on the screen.

After that, each with its own yes: copy it to `WinStart`, a third short visit to Recovery, the next start.

**First try, 2026-12-28 (Mac off 09:46, back in macOS 10:03): stopped at `Running proxy...`.** A second start at about 10:09, only for the photo, stopped at the same place (`m6/logs/w18-first-start-stop.jpg`).

- A third start (Mac off 10:34, back in macOS 10:36) stopped there too. It still used the first file: the corrected one was not on `WinStart` yet, so it says nothing about the fix. `WinStart` is the startup disk since then.
- That line means: our file runs, but its step to Windows gave up. It prints the reason just above that line. The Mac keeps no other trace of it (the progress note works only on the M5).
- Ruled out: an incomplete file. What Apple's tool stored on `WinStart` was unpacked and is the same as our file, byte for byte, with the whole firmware in it.
- Afterwards the Mac is unchanged: startup disk Macintosh HD, Full Security, FileVault on.

**The cause (found 2026-12-28).** The photo says `standalone guest RAM window [0x10042000000, 0x10042000000) too small`: start and end are the same, so there was no memory for Windows.

- Apple reserves many areas in memory; this Mac lists 179 (`m6/logs/w18-memory-map.txt`). The code expects them only at the very bottom and the very top. On this Mac some lie in the middle, at about 1 GB, and there it cuts off everything above.
- Proof: the project's own code, run with this Mac's list, gives exactly the two numbers in the photo. In 200,000 other orders of the list it never left more than 384 MB (`m6/logs/w18-memory-proof.c`).
- It isn't the stick, the hub or our own changes. The project's newest version (branch `unified-windows`, looked at on 2026-12-28) has the same lines.
- Everything before this step worked: 12 processor cores found, firmware unpacked. Everything after it has never run on this Mac.

**The fix (built 2026-12-28, files only; started at 11:03, it works).** One place in `m6/aura/src/hv/windows/hv.c`, for the M6 only: it looks at all reserved areas together and takes the largest free stretch.

- Result with this Mac's list: `0x1014c000000` to `0x1078d500000`, **25 GB of the 32 GB** for Windows. It touches no reserved area, and the firmware's own fixed address (`0x10220000000`) lies inside it.

| Check | Result |
|---|---|
| New test with this Mac's own list, written first | Failed with the old code, with the photo's numbers. All 8 parts pass now |
| Is it really tested? | I broke the new code in eight ways. Seven are noticed. The eighth changes nothing in the result, only the number of rounds |
| The project's whole test suite | 2,769 pass. 26 don't: the same 26 as before the change |
| What differs from the first file | This one place, and the version text (`…-stick2`). The firmware inside is the same |
| The Recovery text | Practised 27 ways. All 27 end as they should |

**Two things found on the way.** The old Recovery text would have said `ALL DONE` even if the first file had stayed in place; the new one stops. And one older test looked for the old lines by their text, so I changed it to look for the new ones.

**Known since 11:03:** the firmware starts now. It stopped at another place, see the second try above.

The files are in `m6/build/w18-stick2` (the first file stays in `m6/build/w18-stick`):

| File | MD5 |
|---|---|
| `aura-stick-padded.macho` | `a0932bbeda3cc3a27bb4a5a577c98477` |
| `visit.sh` | `4c3237a5ed28b473a28e43b5905a4a9c` |
| `go` and `back` | `aeadc8a2efc5f082952390d45fda72f4`, `d57e47b8a5f523ea4141e5752aa1b847` |

**Next, each with its own yes:**

1. **Copied 2026-12-28, 10:38,** and compared: the folder is `w18-stick2` on `WinStart`, the older folders are untouched. `WinStart` is the startup disk. **The visit is done (10:53, `ALL DONE`,** photo `m6/logs/w18-second-visit.webp`). Checked afterwards: `WinStart` names the new file (its code starts with `21F75C5F`), and what Apple's tool stored is our file, byte for byte. Macintosh HD keeps Full Security, FileVault is on, the partitions are the same. All 84 files on the stick are still right. `WinStart` is still the startup disk. **Undo:** `/Volumes/WinS*Data/back` puts the W17 file back.
2. **The start is done (11:03).** Result: the second try above.

**The start itself:**

1. MagSafe connected. The USB hub, with **only the stick** in it, in the **left-rear** USB-C port (next to MagSafe). "Ex Volume" and everything else is unplugged. The hub is used because the stick has the wide plug and there is no separate adapter. Read in the firmware's source on 2026-12-28: it has a hub driver, shows its logo for about 4 seconds, and searches again after 6 seconds. Not tried on this Mac yet. If it isn't found, the right port is the second try. The left-front port doesn't work for this.
2. Phone ready: **film the screen from the start.**
3. Hold the power button, choose `WinStart` and click **Continue** (not "Always Use"). It should go on by itself. Look whether a light on the hub or the stick goes on: that shows the port gives power.
4. Take a photo of whatever appears. **The keyboard and trackpad don't work in Windows this time.** That is on purpose: fewer parts that can go wrong.
5. **To stop:** hold the power button about 10 seconds. Press it once: your normal macOS starts.

## Risks

| Risk | How likely | What we do |
|---|---|---|
| Windows stops at its logo | **Likely at the first try.** Someone with an M5 Air started alone too, from the SSD, and hangs there today without a solution. It may be point 1 above; I can't tell | A photo and the film. We may not find the reason |
| Nothing shows where it stopped | **Likely** | Our own lines stay on the screen until something draws over them. The film catches them. Our file also keeps one number that says how far it got, and shows it at the next start, if it survives switching off |
| The stick isn't found | Possible. The project saw a stick work in this firmware on another MacBook Pro (M3 Pro), not on an M6 | The firmware then shows its own screen. Nothing is changed. We try the other port |
| Each change to our file needs Recovery again | **Certain.** The file on `WinStart` holds everything except Windows | More careful tests before the visit. Windows on the stick can change freely |
| Windows reaches your files | Very unlikely | Three locks: the firmware doesn't offer the SSD, it is taken off the hardware list, and its addresses are closed and read back |
| macOS doesn't start afterwards | Unlikely: nothing in macOS is changed | Hold the power button and choose Macintosh HD. If that fails: the Apple service centre, and the backup |

## The other ways

| Way | Answer |
|---|---|
| **Borrow a Mac or Linux computer for an evening** | **Still the easiest.** Everything for it is ready on "My Passport". No visit to Recovery, and it records what happens |
| A small new area on the SSD (my idea on the card) | Not possible today, and riskier. It would need the short-term copies removed and macOS made smaller. W19 needs such an area later |
| An Android phone in place of the computer | Perhaps. It needs a small program first. I found nobody who did it with this project |

## What I advise

The short visit to Recovery next, then the start, when you have about 15 minutes and a phone to film with. If you meet someone with a Mac or Linux computer, use that first.

**For later:** W19 needs a lot of room on the SSD. About 103 GB was free on 2026-12-28 (57.6 GB the evening before; I didn't look into why).

## Where this comes from

- Your Mac: `diskutil apfs resizeContainer disk3 limits`, the snapshot list and the free space, read on 2026-12-27.
- Our copy of `aura`: `src/payload.c` (the start-alone way), `src/hv/windows/hv.c` (`hv_boot_windows_mu_standalone`), `src/main.c` (the USB ports on your model), `docs/j873g.md` (port power on the M6 mini).
- Our copy of `mu`: `AppleUsbTypeCBringupDxe.c` (the M6 part), `MsBootPolicyLib.c` (USB starting), and the finished firmware file.
- The project's pages, read on 2026-12-27: [starting from USB](https://github.com/aurora-silicon/mu/pull/39), [the stick on an M3 Pro](https://github.com/aurora-silicon/mu/pull/89), [M5 Air stops at the Windows logo](https://github.com/aurora-silicon/aura/issues/1128), [fix 1116](https://github.com/aurora-silicon/aura/pull/1116).
- Part 1: the changes are in `m6/patches/aura-windows-stick-start.patch`, the build in `m6/build/aura/standalone-usb-1116` (first file) and `m6/build/aura/standalone-usb-memory` (the fix of part 4). `tools/w18/make_stick_file.py` makes and checks the file again, `tools/practice-w18-stick.py` repeats the Recovery practice.
- The project's newest version of 2026-12-27 doesn't switch on point 1 either.
- Our question to the developers has no answer yet: [Glass 297](https://github.com/aurora-silicon/Glass/issues/297).
