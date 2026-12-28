#!/bin/bash
# usage: run.sh <original Glass> <changed Glass> <work folder>   (about a minute, 12 processes)
set -u; D=$(cd "$(dirname "$0")" && pwd); OLD=$1; NEW=$2; C=$3; mkdir -p "$C"; "$D/build.sh" "$OLD" "$NEW" "$C"; cd "$C" || exit 1; bad=0
for s in 1 2 3 4; do for v in old new newws; do ./$v $s 300000 > $v.$s.out 2> $v.$s.err & done; done; wait
for s in 1 2 3 4; do for v in new newws; do if [ -s old.$s.out ] && cmp -s old.$s.out $v.$s.out; then echo "seed $s: $v identical to the original ($(grep -vc '^#' $v.$s.out) cases)"; else echo "seed $s: $v DIFFERS"; bad=1; fi; done; done
cat old.?.out | grep '^#' | awk '{k=$2; i=3; if($2=="M6"){k=$2" "$3;i=4} c[k]+=$(i+1); a[k]+=$(i+3)} END{for(k in c) if(k!="depth_or_stencil") printf "%-22s %9d calls, %9d accepted\n",k,c[k],a[k]; printf "accepted with a depth or stencil buffer: %d single-layer, %d layered\n",c["depth_or_stencil"],a["depth_or_stencil"]}' | sort
for n in 0 1 2 3 4 5 6; do ( m=$C/m$n; mkdir -p $m; "$D/plant.sh" "$OLD" "$NEW" "$m" $n > $m/msg 2>&1; $m/o/newws 1 20000 > $m/out; d=$(paste <(head -20000 old.1.out) <(head -20000 $m/out) | awk '$1!=$2' | wc -l | tr -d ' '); [ "$(grep -vc '^#' $m/out)" = 20000 ] && [ "$d" -gt 0 ] && echo "$(tail -1 $m/msg) -> caught ($d of 20000)" || { echo "$(tail -1 $m/msg) -> NOT CAUGHT"; }
 ) & done
( ./newsan 9 40000 > san.out 2> san.err; e=$?; ./old 9 40000 > san.ref; [ $e = 0 ] && cmp -s san.out san.ref && [ ! -s san.err ] && echo "memory checker: identical, no complaints (40000 cases)" || echo "memory checker: PROBLEM (exit $e): $(head -3 san.err)" ) & wait; exit $bad
