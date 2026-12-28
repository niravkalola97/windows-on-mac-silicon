# W18: the first Windows start

_Status: stopped 2026-12-28, on the owner's word. Part A done 2026-12-27, files only. Fix 1116 is added. Part B has started: the folder is on "My Passport". You have no second computer (your answer, 2026-12-27), so its check is not done. The way with only your MacBook is in [W18-MACBOOK-ALONE.md](W18-MACBOOK-ALONE.md): its part 1, the startup file, is built and tested since 2026-12-28 (files only), its parts 2 (the USB stick) and 3 (the visit to Recovery) are done too, and its part 4, the first start, was tried on 2026-12-28 and stopped before Windows; the cause is found and fixed. With the corrected file the Windows firmware started at 11:03, then stopped with a memory error; the next step, a third startup file, waits for your yes. Part C needs its own yes._

**Goal:** see Microsoft's own Windows screen on your Mac, once. It runs from memory only. Nothing is installed, and it is gone when the Mac is switched off.

**How:** your Mac starts the file we added in W17 and waits, as it did in your photo. A second computer then sends Windows to it over a USB-C cable.

## The short answer

| Question | Answer |
|---|---|
| Can your Mac do it alone? | **Not with what is built today, but perhaps with a USB stick.** See [W18-MACBOOK-ALONE.md](W18-MACBOOK-ALONE.md) |
| What must you find? | A Mac or Linux computer you trust, for an evening, and a USB-C cable that carries data |
| What must be downloaded? | Done: Windows 11 for Arm from Microsoft, 8.5 GB. Nothing else on this Mac |
| Does it change your disk? | No new partition, no change to macOS, no visit to Recovery |
| Will it work? | **Not known.** No report was found of Windows running on your model. A failed start still tells us what to fix |

## What the screen should show, in order

1. Our startup text, as in W17, ending with `Running proxy...`
2. The firmware's screen
3. Microsoft's boot screen
4. **Success: a Windows Setup window, or a Windows error screen drawn by Windows itself.** Both prove that Windows runs on your Mac

Keyboard and trackpad will **not** work there. Their drivers come in W19. We only look, take a photo, and switch off.

## What we have, and what's missing

| Part | State |
|---|---|
| Our startup file, added to `WinStart` | Have it. It waits for a computer on the **left-front USB-C port** |
| The Windows version of the startup layer (4.9 MB) | Have it |
| Firmware for your model (31 MB) | Have it. It contains the part that starts Windows from memory |
| Start settings for your model | Tried on paper today with our real firmware: accepted. Three deliberately wrong versions were refused |
| The small Windows | Have it. Taken from Microsoft's file, unchanged, and packed (823 MB) |
| The SSD lock (below) | Have it, with 26 tests |
| The folder for the second computer | Have it: `m6/build/w18-second-computer` (863 MB) |
| Fix 1116 (below) | Have it. Added, built and tested on paper |
| Second computer and cable | **Missing.** From you |

**Good news from today's check:** on your chip the startup layer handles interrupts itself. So the small Windows should not need our own driver, and the question
"does Windows accept our signature?" moves to W19. It also means no extra tools are needed on this Mac.

## Your SSD: how it is kept safe

This is the most important part, so here is exactly what I found.

- **The project's own note is out of date.** A comment in the code says the SSD is hidden from Windows on your chip. The code itself does not do that.
- **Lock 1, added 2026-12-27, and stronger than first planned.** It does three things before Windows starts:
  1. The SSD is taken out of the hardware list, so the firmware and Windows don't find it.
  2. All 8 areas that control the SSD are closed. A program in Windows that tries them anyway gets an error, not the SSD.
  3. The start program reads the Mac's own map back and checks all 1,094 pages of those areas. If one is still open, Windows is not started.

  An independent check found a gap in my first version: one area was closed only in part, and one shared area with the SSD's message box was still open. Both are closed now.
- **Lock 2, already there:** the firmware can only write to partitions of the type "EFI". Your Mac has none.
- **Lock 3, already there:** the small Windows doesn't get our SSD driver.
- **What stays open:** the lock was tested on paper with your Mac's real address list, not yet on the running Mac. The startup layer itself could still reach the SSD; I found
  no place in our build where it writes to it. In theory, another part of the Mac that Windows controls could be misused to reach the SSD. The second computer has
  full control while it is connected. That is why a fresh backup comes first.

## Why a second computer

**Corrected 2026-12-27:** there is a third way that I had missed: Windows on a USB stick, with the firmware inside our start file. See [W18-MACBOOK-ALONE.md](W18-MACBOOK-ALONE.md).

The start file itself can only load Windows from an EFI partition on the SSD. Your Mac has none, and adding one means shrinking macOS. The start file also refuses files over 256 MB.
Both can be solved later (W19 needs that partition anyway), but a first test should not begin with a disk change.

The second computer also **records what happens**. Without it, a black screen tells us nothing.

| Computer | Works? |
|---|---|
| Another Mac | Yes, best choice |
| Linux computer | Yes |
| Windows PC | Not directly: the project's tool needs Mac or Linux |

**Only use a computer you trust.** While it is connected and our file is waiting, it has full control over your Mac. FileVault keeps your files unreadable, but they could be damaged.

## The three parts

### Part A: files only, on this Mac (Claude). Done 2026-12-27

1. Download **Windows 11 for Arm** (ISO) from Microsoft's own page. Microsoft lists it as the 2026 Update, version 26H2.
   The page doesn't state the size; my estimate is 5 to 8 GB. I show you the real size first, and compare the file with the checksum Microsoft publishes.
2. Take the small Windows out of it and pack it for the firmware. The limit is 1 GB for everything together. If Microsoft's part is too big, I stop and tell you.
3. Add the SSD lock, with a test that fails first and passes after.
4. Read the project's changes of today (one fixes how the firmware chooses what to start) and tell you if any is needed.
5. Run all checks on paper and put everything in one folder for the second computer. Our private signing keys are **not** in it.

Nothing was started.

**Result**

| Step | Result |
|---|---|
| Download | 8,528,523,264 bytes, version 26H2, build 26300.9457, English (United States). The checksum is the same as Microsoft's |
| Small Windows | 630 MB, packed to 823 MB. With the firmware 855 MB; the limit is 1,074 MB. Every file compared with Microsoft's: identical |
| SSD lock | Built. The tests noticed all 7 faults that I put in on purpose. In the project's whole suite, the same 26 tests fail or can't run with and without my change |
| Folder | 863 MB, no private keys. The check passes with Apple's own Python. Four wrong settings were refused |
| Changes of today | One was needed: 1116. It is added |

**Fix 1116, added 2026-12-27.** Our copy had a fault that the project found today. On chips like yours, Windows then stops before any driver starts. The project saw this on an M5 Air:
it stopped in 1 of 1 starts without the fix, and started in 3 of 3 with it. The project's reviewer approved the fix, but it isn't in the project's main version yet, and I found no test of it on an M6.

| Check | Result |
|---|---|
| The fix's own test | Failed on our copy before, passes now |
| Whole test suite | 2,712 pass. The same 26 fail or can't run as before the fix |
| What changed in the built file | 2 of 2,454 functions: the one that the fix changes, and the length of the version name, now ending in `-1116` |
| Folder `w18-second-computer` | Only `aura.bin` is new. The check passes, and it refuses the old `aura.bin` |

The file that is on `WinStart` doesn't change: the second computer sends the new one.

### Part B: the second computer (you, with my text to copy). Started 2026-12-27

**So far:** the folder is on your disk "My Passport", as `w18-second-computer`. All 335 files were read back from the disk and are right. The check also passes from the disk with Python 3.9.
On this Mac, the check passes with Python 3.9, 3.12 and 3.14. **Not done:** the check on the second computer, because there is none yet. Linux is not tried.

**Good to know:** the other files on "My Passport" can be seen on the computer that you connect it to. Leave "Ex Volume" at home; it is your backup.

1. Connect "My Passport" to it and copy the folder `w18-second-computer` to its desktop (863 MB). A Mac and most Linux computers can read the disk.
2. It needs Python 3.9 or newer. On a Mac it comes with Apple's free command line tools; macOS offers them if they are missing. The two small add-ons are already in the folder.
3. Run one check that doesn't need your Mac connected: `python3 w18.py check`. It must say **ALL FILES ARE RIGHT**.

### Part C: the start (you, about 30 minutes)

1. A fresh backup, checked. Then unplug the backup disks.
2. MagSafe charger connected. **Turn off automatic macOS updates** until W18 is done: they are on now, and an update could change the Mac's own firmware.
3. Shut down. Start `WinStart` as in W17: hold the power button, choose `WinStart`. Wait for `Running proxy...`
4. Connect the cable: **left-front port** of your Mac to the second computer.
5. On the second computer, run `python3 w18.py start` and type `START`. Film your Mac's screen.
6. Whatever appears: take a photo. Don't press anything in Windows.
7. **To stop:** hold the power button about 10 seconds. Then press it once: your normal macOS starts.
8. Back in macOS, I run the same before-and-after check as in W17, and read the recording.

## What can go wrong

| What | How likely | What then |
|---|---|---|
| Black screen or a stop halfway | **Likely** at the first try | Hold the power button. The recording shows where it stopped. We fix and try again |
| The Mac hangs and gets warm | Possible | Hold the power button. Don't leave it alone during the test |
| Windows starts, then shows an error | Possible | That is still a success for W18: Windows ran |
| macOS doesn't start afterwards | Unlikely: nothing in macOS is changed | Hold the power button and choose Macintosh HD. If that fails: the Apple service centre (your answer in W17), and the backup |
| Files on the SSD damaged | Very unlikely with the three locks, but not zero | The backup |

## What is not known

- Whether Windows runs on this model at all. The project's notes describe two tries on your chip in November 2026. In the first, Microsoft's start program ran
  and then failed. In the second, Windows took over from the firmware and then hung. Our copy has a fix for both faults, but I found no later result.
- Whether version 26H2 works. The project's notes mostly name the two versions before it.
- Whether your question to the developers gets an answer. It has none yet. An answer could save us tries.
- Microsoft allows this small Windows only for installing and repairing Windows. We use it as the first step towards installing Windows here (W19), and for nothing else.

## Your answers needed

1. The way: only your MacBook ([W18-MACBOOK-ALONE.md](W18-MACBOOK-ALONE.md), its parts 1 to 3 are done), or a borrowed computer after all.
2. With a borrowed computer: a USB-C cable that carries data, the check there, then a separate yes to part C.
