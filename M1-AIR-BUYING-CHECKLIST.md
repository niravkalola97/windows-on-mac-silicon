> **No longer needed (2026-12-27).** The plan now uses only your own M6 MacBook Pro. Do not buy anything from this list.

# Buying checklist: the test Mac (W2)

Written 2026-12-27. Prices are for India. Nothing has been bought.

## Buy this

**A used 2020 MacBook Air with the M1 chip, 8 GB memory, 256 GB storage.** This is the same setup as the Mac the
developer tests on.

| | Choose | Why |
|---|---|---|
| Model | **A2337** (`MacBookAir10,1`) | The software supports no other Mac, not even other M1 Macs |
| Memory | 8 GB | 16 GB should also work, but when Windows runs on its own this version uses at most 8 GB |
| Storage | 256 GB or more | 256 GB is what the developer used. Avoid 128 GB |
| Condition | Scratches are fine | The screen, power button, keyboard, trackpad and both USB-C ports must work |
| macOS | 13.5 or newer, ideally 15 | The developer's Mac used 15. The newest, 27, should work but is less tested here |

## Price today

| Shop | Model | Price | Stock on 27 December |
|---|---|---|---|
| [Cashify](https://www.cashify.in/buy-refurbished-laptops/renewed-macbook-air-2020-a2337-apple-m1-chip-133-inch) | 8 GB / 256 GB, "Fair" | ₹42,899 | In stock |
| Cashify | 16 GB / 256 GB, "Good" | ₹48,699 | In stock, but the extra money gains little |
| [Refurbo](https://refurbo.in/product-details/buy-refurbished-apple-macbook-air-13-m1-ypadp3) | 8 GB / 256 GB | ₹49,000 | Out of stock |
| [Ezyrefurb](https://www.ezyrefurb.com/products/apple-macbook-air-a2337-m1-8gb-ram-256gb-ssd-refurbished) | 8 GB / 256 GB | about ₹36,500 | Not confirmed, their site blocked my check |

Cashify's page lists a 6-month warranty and a 15-day refund. Read the refund conditions before you pay.

Borrowing one is fine too, if the owner accepts that it may be completely erased.

## Accessories

| Item | What to look for | Needed for |
|---|---|---|
| USB-C hub | At least 3 USB-A ports, an Ethernet port, and pass-through charging. Best if it lists the Realtek **RTL8153** network chip, which the developer uses | W4 |
| Wired USB keyboard and mouse | Any basic ones. Not Bluetooth | W4 |
| Ethernet cable | Long enough to reach your router. Windows has no Wi-Fi in this version | W4 |
| USB stick | 32 GB or larger. It will be erased | W4 |
| USB-C to USB-C cable | Must carry **data and charging**. Not a Thunderbolt 3 cable, which Apple says not to use for restoring a Mac | W3, W5 |
| External disk | 256 GB or larger, for the backup | W3 |
| Charger | The Mac's own, or any USB-C charger of 30 W or more | W3 |
| Windows 11 licence | **Don't buy it yet.** Wait until W4 | W4 |

You may already own several of these.

## Ask the seller first

1. Is the model number on the bottom **A2337**?
2. Have you signed out of iCloud and turned off Find My?
3. Did it ever belong to a company or school?
4. Do both USB-C ports and the power button work?
5. Which macOS version is on it?

## Check before you pay

For an online order, do this the day it arrives, while you can still return it.

1. Open Terminal and run these one at a time:

   ```bash
   sysctl -n hw.target
   ```

   Must say `J313AP`.

   ```bash
   system_profiler SPHardwareDataType | grep -E "Identifier|Memory|Activation Lock"
   ```

   Must say `MacBookAir10,1` and `Activation Lock Status: Disabled`.

   ```bash
   profiles status -type enrollment
   ```

   Both lines must say `No`.

   ```bash
   diskutil info disk0 | grep SMART
   ```

   Must say `Verified`.

2. Plug the charger into **each** USB-C port. It must charge from both.
3. Plug a USB stick into **each** port. It must appear both times.
4. Test every key, the trackpad, and the screen on a plain white page.
5. Have the seller erase it: System Settings > General > Transfer or Reset > Erase All Content and Settings.
6. Connect it to Wi-Fi during the first setup. **Walk away** if it asks for the previous owner's Apple Account or shows
   "Remote Management". Those locks come back after every erase.

## After you get it

- Create one normal account with a password you'll remember. Skip signing in to your Apple Account.
- Don't put personal files on it.
- Don't update macOS and don't install anything.
- Tell me it has arrived. W3 (backup and making space) starts only after your yes.

## Sources

- The project's [install guide](https://github.com/paulsmir/windows-on-m1/blob/main/documentation/INSTALL.md),
  [limits](https://github.com/paulsmir/windows-on-m1/blob/main/documentation/LIMITATIONS.md) and
  [first-install equipment list](https://github.com/paulsmir/windows-on-m1/blob/main/docs/installer/RUNSHEET-FIRST-INSTALL.md)
- The 8 GB limit: `windows-on-m1/config/j313-guest-layout.json` and `m1n1_windows/src/hv_autonomous_memory.c`
- Apple: [restoring a Mac and which cable to use](https://support.apple.com/en-us/108900)
- Asahi Linux: [macOS 27 problem and fix](https://asahilinux.org/2026/06/progress-report-7-1/)
- AppleInsider: [buying a used Mac](https://appleinsider.com/articles/25/12/05/how-to-buy-a-used-mac-and-not-get-ripped-off)
