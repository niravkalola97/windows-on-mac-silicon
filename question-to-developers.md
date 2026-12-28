<!-- Posted 2026-12-27: https://github.com/aurora-silicon/Glass/issues/297 -->

**Title:** [j804] (MacBook Pro 14-inch M6, Mac18,1): has Windows started on one yet, and how should it be installed?

**Text:**

Hi, and thank you for this work. I have a 14-inch M6 MacBook Pro (`Mac18,1`, `j804`, T8152, 32 GB, macOS 27.3.1). I would like to run Windows 11 on it. It is my main Mac, so I want to get the safe steps right first.

So far I have only built and tested on the host. Nothing has been started on the Mac.

- `aura` `ebaa91f3` and `mu` `76db83f7` (`j804`) both build. The `mu` host tests pass.
- `Glass` `0443d835`: read only, drivers not built yet.

**Questions**

1. **Has Windows started on a real `j804`?** The README says Touch ID is "live-verified on `j804`", but `docs/driver-unification.md` says the `j804` stack is awaiting a physical M6 hardware test. If it has started, which commits were used?
2. **What is the recommended way to install Windows on the internal SSD beside macOS**, without a second computer connected? I could not find a guide.
3. **How should the `AppleNvme` write limit be set?** With no `write_ranges` in `DriverParameter`, the policy code allows writes to the whole SSD, including the macOS and Recovery partitions. I found nothing outside the driver and its tests that sets it. Is something else meant to? Would you accept a change so that the driver refuses writes when no range is set?
4. **If a start hangs on T8152, is holding the power button and choosing macOS enough to recover?** `aura-try` is never taken on this chip.

**One small problem I found**

In `aura` on `unified-windows`, `tests/python/test_nvme_t8152_handover.py` does not compile, on macOS or Linux. `tests/rtkit_boot_host/stubs.h` defines `write32` as a macro, and `tests/nvme_t8152_host/stubs.h` then declares a function with the same name. Adding `#undef write32` after the include fixes it, and all 6 tests pass. I can send that as a pull request if it helps.

I may be able to test on this Mac later, once I have a verified backup and know the safe steps.
