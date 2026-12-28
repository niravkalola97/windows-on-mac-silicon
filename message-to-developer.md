# Message to the developer (posted 2026-12-27)

Posted here: https://github.com/paulsmir/windows-on-m1/issues/4#issuecomment-8112871451

It is a public comment on
[windows-on-m1, issue 4](https://github.com/paulsmir/windows-on-m1/issues/4), from your GitHub account.

---

Thank you for this project. I hit the same problem on 2026-12-27: `main` pins `MU_BASECORE` at
`636ae5d46b42b6b37d7195f15270999ca620d23d`, and that commit is still not on GitHub.

Some details that may help:

- `investigation/CHANGES.csv` lists the commit as `CHG-20260906-ANS-DXE-GATE`, on the branch
  `feature/j313-ans-native-offline`. Pushing that `MU_BASECORE` branch should be enough.
- For anyone else stuck on this: the tag `j313-8core-native-input-v1` does build from a fresh clone. The
  `J313_EFI.fd` I built has the same SHA-256 as the published one (`4c5e068f…a519b`).
- Homebrew's `llvm` and `lld` are now version 23, so the build needs `llvm@22` and `lld@22`.
- With Apple clang 21, the m1n1 host test `hv_autonomous_manifest_test` fails to compile
  (`-Wunterminated-string-initialization` on `HV_AUTONOMOUS_MAGIC`).

Could you push the missing commit when you have a moment?
