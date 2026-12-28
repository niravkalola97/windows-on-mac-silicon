#!/bin/bash
# Practises the four commands of W17 part B on a copy, with stand-ins for Apple's
# bputil and kmutil. The real tools are not on the PATH here, so nothing is changed.
# Usage: bash practice-w17-partb.sh SOURCE_FOLDER NEW_EMPTY_FOLDER
set -u
SRC="$1"; L="$2"
ID=60ABEC72-E501-418F-8F1E-5CD5B2273747
[ -d "$L" ] && [ -z "$(ls -A "$L")" ] || { echo "STOP: $L must be a new, empty folder"; exit 2; }
mkdir "$L/bin" "$L/tmp"
ln -s /sbin/md5 /usr/bin/sed /usr/bin/tee /bin/date /bin/sync /usr/bin/script /bin/bash "$L/bin/"
echo Paired > "$L/pairing"; echo Enabled > "$L/ctrr"; : > "$L/calls"

cat > "$L/bin/bputil" <<EOF
#!/bin/bash
echo "bputil \$*" >> "$L/calls"
[ "\${!#}" = $ID ] || { echo "WRONG ID"; exit 9; }
if [ "\$1" = -nc ]; then echo Disabled > "$L/ctrr"; echo "stand-in: lowered"; exit 0; fi
echo "Current OS environment: one true recoveryOS"
echo "OS Pairing Status : \$(<"$L/pairing")"
echo "Kernel CTRR Status: \$(<"$L/ctrr")"
EOF
cat > "$L/bin/kmutil" <<EOF
#!/bin/bash
echo "kmutil \$*" >> "$L/calls"
if [ "\$1" = inspect ]; then echo "kcbz : 0"; fi
exit 0
EOF
chmod +x "$L/bin/bputil" "$L/bin/kmutil"

W="$L/WinStart - Data/Users/Shared/w17"
mkdir -p "$W"; cp "$SRC"/* "$W/"
clean() { env -i PATH="$L/bin" TMPDIR="$L/tmp" /bin/bash -c "cd \"$W\" && $1"; }
[ "$(clean 'command -v bputil')" = "$L/bin/bputil" ] && [ "$(clean 'command -v kmutil')" = "$L/bin/kmutil" ] ||
    { echo "STOP: the stand-ins are not the ones that would run"; exit 2; }

line() { sed -n "/$1/p" "$W/commands.txt"; }
run() { printf '%s\n' "${2:-}" | clean "$1" 2>&1; }
bad=0
has() { case "$2" in *"$3"*) echo "PASS  $1" ;; *) echo "FAIL  $1"; echo "$2" | tail -5; bad=1 ;; esac; }
none() { case "$(<"$L/calls")" in *configure-boot*) echo "FAIL  $1"; bad=1 ;; *) echo "PASS  $1" ;; esac; }

C1=$(line '^bputil -d'); C2=$(line '^bputil -nc')
C3=$(line '^bash .*--check'); C4=$(line '^bash enroll-stage1.sh --no-rollback')
for c in "$C1" "$C2" "$C3" "$C4"; do [ -n "$c" ] || { echo "FAIL  a command is missing"; exit 1; }; done

has  "command 1 shows Paired"                  "$(run "$C1")" ": Paired"
has  "command 3 before command 2 stops"        "$(run "$C3")" "STOPPED: Kernel CTRR is enabled"
has  "command 2 uses WinStart's ID"            "$(run "$C2")" "stand-in: lowered"
has  "command 3 passes all checks"             "$(run "$C3")" "All checks passed"
none "command 3 adds nothing"
has  "command 4 without yes stops"             "$(run "$C4" no)" "STOPPED: not confirmed"
none "nothing is added without yes"
echo "Not Paired" > "$L/pairing"
has  "the wrong Recovery stops"                "$(run "$C4" yes)" "is not paired"
none "nothing is added in the wrong Recovery"
echo Paired > "$L/pairing"
has  "command 4 with yes ends with DONE"       "$(run "$C4" yes)" "DONE."
has  "it adds our file to WinStart only"       "$(<"$L/calls")" "configure-boot -c $W/aura-boot-padded.macho -v /Volumes/WinStart --compress"
: > "$L/calls"; printf x >> "$W/aura-boot-padded.macho"
has  "a damaged file stops"                    "$(run "$C4" yes)" "is missing or its MD5"
none "nothing is added with a damaged file"
[ $bad -eq 0 ] && echo "ALL PASS" || echo "SOMETHING FAILED"
exit $bad
