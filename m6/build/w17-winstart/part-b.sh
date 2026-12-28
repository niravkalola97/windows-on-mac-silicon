#!/bin/bash
# W17 part B, guided. Runs the same four commands as commands.txt, in the same
# order, and stops at the first result that is not as expected.
# For recoveryOS: bash 3.2, no grep, cat or dirname.
ID=60ABEC72-E501-418F-8F1E-5CD5B2273747      # WinStart. Never Macintosh HD.
NAME=winstart      # the account name; "WinStart" is only its display name
SUM=6e5f1fb11aa318e3aef877c18ef9477a
case "$0" in */*) HERE="${0%/*}" ;; *) HERE="$PWD" ;; esac
OBJ="$HERE/aura-boot-padded.macho"
ENROLL="$HERE/enroll-stage1.sh"
LOG="$HERE/part-b.log"
OPTS=(--no-rollback --compress --group "$ID" WinStart "$OBJ" "$SUM")

note() { echo "$(date) $*" >> "$LOG"; }
stop() {
    note "stopped: $1"; sync
    echo; echo "STOPPED: $1"
    [ -z "${2:-}" ] || echo "$2"
    echo "Take a photo of this screen. Then choose Apple menu > Shut Down."
    exit 1
}
status() {
    STATUS=$(bputil -d -v "$ID" 2>&1)
    echo "$STATUS" >> "$LOG"
}
lowered() { [[ "$STATUS" =~ Kernel\ CTRR\ Status:\ *Disabled ]]; }

echo "=== W17 part B, for WinStart only. Macintosh HD is not touched."
note "started" || { echo "STOPPED: cannot write to $HERE. Nothing was changed."; exit 1; }

echo; echo "1 of 4. Looking only"
[ "$(md5 -q "$OBJ")" = "$SUM" ] || stop "our startup file is damaged or missing. Nothing was changed."
echo "  ok  our file is complete"
status
[[ "$STATUS" == *"one true recoveryOS"* ]] ||
    { echo "$STATUS"; stop "this is not the Recovery you get by holding the power button. Nothing was changed."; }
[[ "$STATUS" == *": Paired"* ]] ||
    { echo "$STATUS"; stop "this Recovery does not belong to WinStart. Nothing was changed."; }
echo "  ok  this is the right Recovery, and it belongs to WinStart"

echo; echo "2 of 4. Lower the security of WinStart"
if lowered; then
    echo "  ok  already lowered, nothing to do"
else
    read -r -p "Type yes to lower security for WinStart only: " answer
    [ "$answer" = yes ] || stop "you did not type yes. Nothing was changed."
    echo "Now it asks for the password of $NAME. Nothing shows while you type."
    echo "If it asks for a user name, type  $NAME  in small letters."
    bputil -nc -v "$ID"
    rc=$?; note "bputil -nc exit $rc"
    [ $rc -eq 0 ] || stop "Apple's tool did not accept it. Our file was not added."
    status
    lowered || stop "the security of WinStart is not as expected. Our file was not added."
    echo "  ok  lowered, for WinStart only"
fi

echo; echo "3 of 4. Checking everything"
bash "$ENROLL" --check "${OPTS[@]}" || stop "a check failed. Our file was not added."

echo; echo "4 of 4. Add our file to WinStart. It asks four things. Type:"
echo "     yes"
echo "     y"
echo "     $NAME   (all small letters)"
echo "     the WinStart password (nothing shows while you type)"
bash "$ENROLL" "${OPTS[@]}" || stop "our file was not added." \
    "Was the user name not exactly  $NAME ? Then type  /Volumes/WinS*Data/go  and try again. If it was:"
status
[[ "$STATUS" == *"(coih): "* && "$STATUS" != *"(coih): absent"* ]] || stop "WinStart's policy does not show our file."
echo "  ok  WinStart's policy shows our file"

note "all done"; sync
echo; echo "ALL DONE. Take a photo, then:"
echo "  1. Apple menu > Shut Down."
echo "  2. Hold the power button. Select Macintosh HD, hold Option, click Always Use."
