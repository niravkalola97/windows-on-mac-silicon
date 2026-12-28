#!/bin/bash
# The Recovery visit of W18-MACBOOK-ALONE.md, part 4. Puts the second stick file on
# WinStart in place of the first one; "visit.sh back" puts the W17 one back. Stops at
# the first result that is not as expected.
# For recoveryOS: bash 3.2, no grep, cat or dirname.
ID=60ABEC72-E501-418F-8F1E-5CD5B2273747      # WinStart. Never Macintosh HD.
NAME=winstart      # the account name; "WinStart" is only its display name
case "$0" in */*) cd "${0%/*}" || exit 1 ;; esac
HERE="$PWD"
ENROLL="$HERE/enroll-stage1.sh"
LOG="$HERE/visit.log"

NEW="$HERE/aura-stick-padded.macho" NEWSUM=a0932bbeda3cc3a27bb4a5a577c98477
OLD="${HERE%/*}/w17/aura-boot-padded.macho" OLDSUM=6e5f1fb11aa318e3aef877c18ef9477a
# WinStart's policy names the file it starts by a hash. coih-w17 is the one seen in
# W17, coih-first the one of the first stick file; coih-new is noted here once the
# new file is in place.
if [ "${1:-}" = back ]; then
    TEXT="the W17 startup file" AGAIN=back
    OBJ="$OLD" SUM=$OLDSUM KEEP="$NEW" KEEPSUM=$NEWSUM MINE="$HERE/coih-w17" OTHER="$HERE/coih-new"
else
    TEXT="the new startup file" AGAIN=go
    OBJ="$NEW" SUM=$NEWSUM KEEP="$OLD" KEEPSUM=$OLDSUM MINE="$HERE/coih-new" OTHER="$HERE/coih-w17"
fi
OPTS=(--keep "$KEEP" "$KEEPSUM" --compress --group "$ID" --log "$LOG" WinStart "$OBJ" "$SUM")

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
    COIH=""
    [[ "$STATUS" =~ \(coih\):\ *([0-9A-Fa-f]+) ]] && COIH="${BASH_REMATCH[1]}"
    [[ "$STATUS" == *"(coih): absent"* ]] && COIH=""
}
lowered() { [[ "$STATUS" =~ Kernel\ CTRR\ Status:\ *Disabled ]]; }
is() { [ -n "$COIH" ] && [ -f "$1" ] && [ "$COIH" = "$(<"$1")" ]; }
end() {
    note "all done"; sync
    echo; echo "ALL DONE. Take a photo, then:"
    echo "  1. Apple menu > Shut Down."
    echo "  2. Hold the power button. Select Macintosh HD, hold Option, click Always Use."
    exit 0
}

echo "=== W18: $TEXT, for WinStart only. Macintosh HD is not touched."
note "started: $TEXT" || { echo "STOPPED: cannot write to $HERE. Nothing was changed."; exit 1; }

echo; echo "1 of 4. Looking only"
[ "$(md5 -q "$OBJ" 2>&1)" = "$SUM" ] || stop "$TEXT is damaged or missing. Nothing was changed."
[ "$(md5 -q "$KEEP" 2>&1)" = "$KEEPSUM" ] || stop "the file for the way back is damaged or missing. Nothing was changed."
echo "  ok  both startup files are complete"
status
[[ "$STATUS" == *"one true recoveryOS"* ]] ||
    { echo "$STATUS"; stop "this is not the Recovery you get by holding the power button. Nothing was changed."; }
[[ "$STATUS" == *": Paired"* ]] ||
    { echo "$STATUS"; stop "this Recovery does not belong to WinStart. Nothing was changed."; }
echo "  ok  this is the right Recovery, and it belongs to WinStart"
if is "$MINE" && lowered; then
    echo "  ok  $TEXT is already in place, nothing to do"
    end
fi

echo; echo "2 of 4. The security of WinStart"
if lowered; then
    echo "  ok  still lowered from last time, nothing to do"
else
    read -r -p "Type yes to lower security for WinStart only: " answer
    [ "$answer" = yes ] || stop "you did not type yes. Nothing was changed."
    echo "Now it asks for the password of $NAME. Nothing shows while you type."
    echo "If it asks for a user name, type  $NAME  in small letters."
    bputil -nc -v "$ID"
    rc=$?; note "bputil -nc exit $rc"
    [ $rc -eq 0 ] || stop "Apple's tool did not accept it. The startup file was not changed."
    status
    lowered || stop "the security of WinStart is not as expected. The startup file was not changed."
    echo "  ok  lowered, for WinStart only"
fi

echo; echo "3 of 4. Checking everything"
bash "$ENROLL" --check "${OPTS[@]}" || stop "a check failed. The startup file was not changed."

echo; echo "4 of 4. Put $TEXT on WinStart. It asks four things. Type:"
echo "     yes"
echo "     y"
echo "     $NAME   (all small letters)"
echo "     the WinStart password (nothing shows while you type)"
bash "$ENROLL" "${OPTS[@]}" || stop "$TEXT was not put in place." \
    "Was the user name not exactly  $NAME ? Then type  /Volumes/WinS*Data/$AGAIN  and try again. If it was:"
status
[ -n "$COIH" ] || stop "WinStart's policy shows no startup file of ours."
if is "$OTHER" || is "$HERE/coih-first"; then stop "WinStart's policy still shows the old startup file."; fi
echo "$COIH" > "$MINE"
echo "  ok  WinStart's policy shows $TEXT"
end
