#!/bin/zsh
# Compare a folder restored from Time Machine with the original, byte for byte. Reads only.
# Usage: check-restore.sh ORIGINAL RESTORED
set -u
a=${1:?original folder}; b=${2:?restored folder}; [[ -d $a && -d $b ]] || { print "missing folder"; exit 2 }
cd $a; n=0 bad=0
while IFS= read -r -d '' f; do (( n++ )); cmp -s -- "$f" "$b/$f" || { (( bad++ )); print "DIFFERENT OR MISSING: $f" }; done < <(find . -type f ! -name .DS_Store -print0)
extra=$(cd $b && find . -type f ! -name .DS_Store -print0 | while IFS= read -r -d '' f; do [[ -e $a/$f ]] || print "$f"; done | wc -l | tr -d ' ')
print "$((n-bad)) of $n files the same, $extra extra"; (( n > 0 && bad == 0 && extra == 0 ))
