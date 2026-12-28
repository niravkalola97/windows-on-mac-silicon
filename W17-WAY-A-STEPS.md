# W17, way A: the exact change

_Status: part A approved 2026-12-27. **Part A is done: steps 1 to 5 (2026-12-27).** **Part B is done: steps 6 and 7 (2026-12-27, 22:01).** **Part C is done: steps 8 and 9 (2026-12-27, 22:18). Our file started on this Mac.** Part D (removal) is not approved._

**Goal:** our startup file shows text on your screen, then the Mac goes back to your normal macOS. No Windows yet.

**How:** a second, empty macOS called `WinStart` in the free space you already have. Only `WinStart` gets our startup file and lower security.

## What changes, and what doesn't

| | Now | After |
|---|---|---|
| Disk partitions | 3 | The same 3, same sizes. Nothing is shrunk |
| Inside the macOS partition | Macintosh HD | Macintosh HD, plus `WinStart` |
| Free space | About 120 GB | About 75 GB (measured after the install; the estimate was 85 to 95 GB) |
| Security of Macintosh HD | Full Security, FileVault on | The same. It is checked before and after |
| Security of `WinStart` | Doesn't exist | Permissive (Apple's lowest level) |
| Normal startup disk | Macintosh HD | Macintosh HD |

Apple says security is set for each installed macOS separately, so lowering it for `WinStart` should leave Macintosh HD alone.

## Know this before you say yes

1. **Nobody has written about doing it exactly this way.** The project uses a small startup area in its own partition. Its own Recovery tool
   refuses a normal macOS, so we use its separate hand script, which allows it.
2. **The two systems share one disk area.** The Linux developers say sharing is possible but chose not to, because separate is less error-prone
   and easier to delete. A fault in that shared area could affect both systems. This is why the backup comes first.
3. **`WinStart` stops working as a macOS** once it has our startup file. That is expected.
4. **While `WinStart` exists,** a person holding your Mac could start our file and connect a computer by USB. FileVault keeps your files unreadable,
   but they could be damaged or erased. If we don't continue, remove `WinStart`.
5. **It doesn't avoid shrinking for ever.** Windows itself (W19) still needs its own partition.
6. **What it proves:** that our own startup file runs on your Mac and that you can get back. It says nothing yet about Windows.

## Before starting

- [ ] Charger connected with **MagSafe**. Nothing in the USB-C ports later, in step 6.
- [x] A place that could rescue the Mac: **an Apple service centre** (your answer, 2026-12-27). Ask them to *revive* it, which keeps your files, before they *restore* it, which erases it. The other way would be: another Mac with macOS 14 or later, about 60 GB free and a USB-C cable that carries data, or an Apple service centre.
- [ ] This page open on your phone or printed. The Mac is off or restarting for parts of this, and Claude is not there then.
- [ ] Your work saved and apps closed.

## The steps

"You" means only you can do it. Claude never types your password.

### 1. Last backup (Claude, then you)

**Done 2026-12-27.** The newest backup succeeded at 20:43. "Ex Volume" and "My Passport" are unplugged. Keep them unplugged until step 9.

Claude starts one more backup to "Ex Volume" and checks that it succeeded. **Then you eject and unplug "Ex Volume"**, so nothing that follows can touch it.

### 2. Download Apple's macOS (Claude, needs your yes)

**Done 2026-12-27, 14:06.** Apple's package signature is valid, all 5 parts match their checksums, and it contains 27.3.1 (26C91) for `Mac18,1`.

- File: Apple's installer for macOS 27 Golden Gate, version **27.3.1**, the same as yours, so the Mac's own firmware should not change.
- Source: Apple, through macOS's own update tool. Size: **18.0 GB**. It lands in Applications.

```text
softwareupdate --fetch-full-installer --full-installer-version 27.3.1
```

Claude checks Apple's signature on it. If the tool asks for a password, you type it.

**Undo:** delete the installer.

### 3. Add the empty volume (Claude, needs your yes)

**Done 2026-12-27, 14:08.** `WinStart` was `disk3s7`; the installer has since changed that number and added `WinStart - Data`, so always look it up by name. The three partitions, FileVault and Full Security are the same as before. About 115 GB is free.

This is the first change to the disk. It adds a volume and resizes nothing.

```text
diskutil apfs addVolume disk3 APFS WinStart
```

Claude looks at the disk list just before and after. If `disk3` is not the container with Macintosh HD at that moment, it stops.

**Undo:** delete the volume `WinStart`.

### 4. Install macOS on it (you)

**Done 2026-12-27, 21:03.** macOS 27.3.1 (26C91), the same version as yours, is on `WinStart` with its own account and without FileVault.
You did the setup and started your normal macOS again. "Copy account settings" was left off.
Opening the installer leaves a broken seal on the working copy of Macintosh HD. The copy the Mac runs from stays sealed, and a plain restart cleared it before (20:13).

1. The charger is connected and your work is saved. Open **Install macOS 27 Golden Gate** in Applications.
   Read Apple's licence; accepting it is your decision.
2. Click **Show All Disks** and choose **WinStart**. **Not Macintosh HD.** If WinStart isn't offered, or you see an error,
   quit the installer and tell Claude. If it asks for your Mac password, type it yourself.
3. The Mac restarts several times. Leave it alone until it asks for a language.
4. In the setup: make a simple local account with its own password, and write that password down.
   Skip Apple Account, FileVault, Touch ID, moving data and Time Machine. If it asks to unlock another disk, click Cancel.
   If it asks for the Apple Account this Mac is linked to, that is Apple's theft protection; only you can answer it.
   Connect to Wi-Fi if it asks; the Mac may need it to activate. If it offers automatic updates, choose the option that does **not** install them by itself,
   and don't update `WinStart` later: a newer macOS could also change the Mac's own firmware.
5. Choose Apple menu > **System Settings > General > Startup Disk > Macintosh HD > Restart**.
   If that doesn't work: shut down, hold the power button until the startup options, select **Macintosh HD**, hold **Option**, and click **Always Use**.
   Your normal macOS then asks for your **normal** Mac password, not the new one from `WinStart`.
6. Back in your normal macOS, open the Claude app and this chat, and say it's installed.

**Stop here if** your normal macOS doesn't come back as usual. **Undo:** as in "Remove everything" below.

### 5. Check and prepare (Claude, in your normal macOS)

**Done 2026-12-27, 21:04.** Macintosh HD: Full Security, FileVault on, three partitions, all as before. Both files are on `WinStart - Data`
and match their checksums. The real IDs are filled in below.
Added 21:07: `commands.txt` in the same folder, with the four commands of step 6, so you can copy them instead of typing.
The originals stay in `m6/build/w17-winstart`.

- Macintosh HD still has Full Security and FileVault, and the three partitions are the same.
- Claude makes the startup file and puts it with the hand script on `WinStart - Data`, which Recovery should be able to read without your FileVault password.
- Filled in from the real disk:
  ID of `WinStart` = `60ABEC72-E501-418F-8F1E-5CD5B2273747`
  Folder with the two files = `/Volumes/WinStart - Data/Users/Shared/w17`

| File | MD5, checked again by the script |
|---|---|
| `aura-boot-padded.macho` (153 MB, mostly empty) | `6e5f1fb11aa318e3aef877c18ef9477a` |
| `enroll-stage1.sh` | `4acd63d9880fe50d5b66f62b203316b8` |

### 6. Lower the security of WinStart and add our file (you, needs your separate yes)

**Done 2026-12-27, 21:57.** Security was lowered at 21:46 and our file added at 21:57, for `WinStart` only. Its policy now names our file, and the file is in place. The steps below are kept as a record.

**Claude can't answer while the Mac is in Recovery.** Your messages arrive only when normal macOS is running again. So go on by yourself until `ALL DONE` or `STOPPED`.

Recovery only allows this for the system that is the normal startup disk, so `WinStart` is that for a few minutes.

1. `WinStart` must be the startup disk (**System Settings > General > Startup Disk**). It is, since 21:29. Then choose Apple menu > **Shut Down**. Not Restart.
2. When the screen is black, hold the power button until **"Loading startup options"**. Choose **Options > Continue** and sign in with the account you made on `WinStart`.
   That is the only account that can approve changes to `WinStart`, so its password is the one to type below too.
3. First open **Disk Utility**: `WinStart` and `WinStart - Data` must both be mounted. If one is grey, select it and click **Mount**. Then quit Disk Utility.
4. In the menu bar: **Utilities > Terminal**. Type this **one line**. It starts with `/` and has no spaces. Then press Return:

```text
/Volumes/WinS*Data/go
```

   If nothing starts, use these two lines instead. In each there is one space, after the first word:

```text
cd /Volumes/WinS*Data/Users/Shared/w17
bash part-b.sh
```

5. The guide runs the four commands below and checks each result itself. Security is already lowered, so it skips that part. For our file, type these four answers:

| It asks | Type |
|---|---|
| `Type yes to enroll` | `yes` |
| `Are you sure` | `y` |
| `Username:` | `winstart` (**all small letters**) |
| Password | the WinStart password (nothing shows while you type) |

6. **`ALL DONE`:** take a photo and go to step 7. **`STOPPED`:** take a photo, go to step 7 and show Claude the photo.

If it says `No such file or directory`: open **Disk Utility**, select `WinStart - Data`, click **Mount**, quit Disk Utility and type the line again.

First try, 2026-12-27, 21:20: the spaces after `cd` and `echo` were missing, so nothing ran and nothing changed. 
Second try, 21:31 to 21:39: the word `bash` at the start of the line was missing, so the guide didn't start. The list of commands did show, but none of them was run. Nothing changed. The line no longer needs that word.
Third try, 21:44 to 21:51: **security of `WinStart` is lowered (21:46)**. Our file was not added: Apple's tool wants the account name `winstart` in small letters and refused `WinStart`, which is only the display name. The guide now shows this.
The guide was practised in a terminal with stand-ins for Apple's tools: 19 of 19 checks pass (`tools/practice-w17-guide.py`). In normal macOS it refuses, as it should. In the real Recovery, parts 1 to 3 worked; part 4 worked on the fourth try, with the name `winstart`.

**The four commands it runs,** if you ever need to type them yourself. Keep the quotation marks and the spaces.

Look only. It must say `one true recoveryOS` and `Paired`. If not, stop and shut down:

```text
bputil -d -v 60ABEC72-E501-418F-8F1E-5CD5B2273747
```

Lower the security, for `WinStart` only. Type the password when it asks:

```text
bputil -nc -v 60ABEC72-E501-418F-8F1E-5CD5B2273747
```

Check everything, changing nothing. It must end with `All checks passed`:

```text
cd "/Volumes/WinStart - Data/Users/Shared/w17"
bash enroll-stage1.sh --check --no-rollback --compress --group 60ABEC72-E501-418F-8F1E-5CD5B2273747 WinStart aura-boot-padded.macho 6e5f1fb11aa318e3aef877c18ef9477a
```

The same line without `--check`. Type `yes`, then the password. It must end with `DONE`:

```text
bash enroll-stage1.sh --no-rollback --compress --group 60ABEC72-E501-418F-8F1E-5CD5B2273747 WinStart aura-boot-padded.macho 6e5f1fb11aa318e3aef877c18ef9477a
```

**Stop at any message that is different.** Take a photo, shut down, and go to step 7.

> The ID in every line must be the one for `WinStart`. It must **never** be `8CA63485-7D96-409D-B339-5805256841D2`: that is your Macintosh HD.

### 7. Make Macintosh HD the normal startup disk again (you)

**Done 2026-12-27, 22:01,** from System Settings (Claude clicked, you confirmed with Touch ID). Checked: Macintosh HD still has Full Security, SIP and FileVault, and the partitions are the same.

1. Apple menu > **Shut Down**.
2. Hold the power button until the startup options. Select **Macintosh HD**, hold the **Option** key, and click **Always Use**.
3. Your normal macOS starts. Claude checks that it still has Full Security and FileVault.

From here, just pressing the power button always starts your normal macOS.

### 8. First start (you, approved 2026-12-27)

**Done 2026-12-27, between 22:07 and 22:17. It worked.** Photo: `m6/logs/w17-first-start.jpg`. What it shows:

- Our file runs with full control of the processor (`Running in EL2`), and it knows the model (`J804`) and the chip (`T8152`).
- The screen works at 3024 x 1964, with the project's logo.
- The first USB port is ready for a second computer (`USB0 CDC up, proxy on USB`).
- It finds nothing to start (`No more payloads`) and waits (`Running proxy...`).

To do it again:

1. Unplug everything from the USB-C ports. MagSafe stays in.
2. Shut down. Hold the power button until the startup options. Select **WinStart** and click **Continue**. Don't hold Option.
3. Expected: the logo and the text, ending with `Running proxy...`. Then it waits, for as long as you leave it.
4. Hold the power button until the screen goes dark (about 10 seconds). Let go, then press it once. Your normal macOS starts.

- **Black screen for a minute:** do point 4 anyway. On your model the file switches its restart timers off, so it does not restart by itself.
- The Mac counts starts that don't finish, and after several it opens Recovery. A normal macOS start should clear that.

From reading its code: with nothing to start, our file does not open the SSD at all.

**A wrong correction.** From 22:05 to 22:20 this page said that the Mac restarts by itself after 10 seconds. That is the general part of the source. Your model has its own part (`j804_run_proxy` in `main.c`), and that one waits. The first start showed it.

### 9. Record and stop (Claude)

**Done 2026-12-27, 22:18.** Compared with the state just before: security, FileVault, partitions and both systems' startup policies are the same. Macintosh HD is the startup disk.

Claude checks security, FileVault and the partitions once more, writes the result in the plan, and stops. W18 needs its own yes.

## Remove everything

Deleting can't be undone, so Claude asks again first. From your normal macOS, with the real ID of `WinStart`:

```text
diskutil apfs deleteVolumeGroup 60ABEC72-E501-418F-8F1E-5CD5B2273747
```

Apple's tool also removes its startup and Recovery entries. Then delete the installer from Applications. Macintosh HD is not touched.

To only take our file off and keep `WinStart`: repeat step 6, points 1 to 4, with `bputil -f -v 60ABEC72-E501-418F-8F1E-5CD5B2273747`. By Apple's manual that returns it to Full
Security. We haven't tried it.

**Never delete:** Macintosh HD, or the partitions `disk0s1` and `disk0s3` (Apple's startup area and Recovery).

## If the Mac doesn't start normally

Try in this order, and stop as soon as it works:

1. Hold the power button until the startup options, and choose **Macintosh HD**.
2. Choose **Options**, then Apple menu > **Startup Disk** > Macintosh HD.
3. **Revive** from another Mac ([Apple's steps](https://support.apple.com/108900)). This keeps your files. On your model, use the **right-hand USB-C port on the left side**.
4. **Restore** the same way. This **erases the Mac**. Your files then come back from "Ex Volume".

## The yeses

| Yes | Covers |
|---|---|
| **A** | Steps 1 to 5: last backup, the 18.0 GB download, the new volume, installing macOS on it, and checks. No security change |
| **B** | Steps 6 and 7: lower security for `WinStart` only, and add our file. Asked after step 5, with the real IDs filled in |
| **C** | Step 8: the first start |
| **D** | Removing `WinStart`, if you want it gone |

## How this was checked

- The hand script was run on this Mac with stand-ins for Apple's tools: 7 of 7 tests pass. It stops when it is not in Recovery, in the wrong Recovery,
  when security was not lowered first, when the file is damaged, and without a typed `yes`. Run for real against Macintosh HD, check only, it stopped.
- Apple's own tool accepts the startup file's format (`kcbz : 0`). The padded form is used because the script was used that way on an M6 Mac mini.
- **Done for real on 2026-12-27:** the install, the lower security and adding our file.
- **Also done for real:** the start itself, on a model the project lists as not yet tested on a real Mac.

Sources: [Apple: more than one macOS](https://support.apple.com/118282), [Apple: installer download](https://support.apple.com/102662),
[Apple: security per system](https://support.apple.com/guide/security/startup-disk-security-policy-control-sec7d92dc49f/web),
[Apple: Recovery and startup options](https://support.apple.com/guide/mac-help/start-up-your-mac-in-recovery-mchl82829c17/mac),
[Apple: rescue port](https://support.apple.com/en-us/120694), [Asahi Linux: sharing a disk area](https://asahilinux.org/docs/platform/open-os-interop/),
[the installer's Recovery notes](https://github.com/aurora-silicon/aurora-installer/blob/main/macOS/Recovery/README.md), and in the downloaded project
`m6/aura/docs/recovery-enroll.md`, `m6/aura/docs/macho-boot-object.md`, `m6/aura/src/main.c`. Also Apple's manuals for `bputil`, `kmutil` and `diskutil` on this Mac.
