#!/bin/bash
# usage: build.sh <original Glass> <changed Glass> <output folder>
set -u; D=$(cd "$(dirname "$0")" && pwd); OLD=$1; NEW=$2; O=$3; mkdir -p "$O"; CC=/opt/homebrew/opt/llvm@22/bin/clang
b(){ local glass=$1 out=$2; shift 2; local c=$glass/drivers/AppleAgxWddm/core inc=()
  for h in agx_uat.h kmd_uapi.h; do inc+=(-I "$(dirname "$(find "$glass" -name $h -not -path '*/build/*' | head -1)")"); done
  "$CC" -std=c11 -w "$@" -I "$c" "${inc[@]}" -o "$O/$out" "$D/compare.c" "$c"/agxw_agx3_*.c "$c"/agxw_g18_render.c -Wl,-dead_strip -Wl,-undefined,dynamic_lookup > "$O/$out.log" 2>&1 && echo "built $out" || { echo "FAILED $out"; grep -E 'error' "$O/$out.log" | head -5; }; }
b "$OLD" old -O2 & b "$NEW" new -O2 -DNEW & b "$NEW" newws -O2 -DNEW -DWS &
b "$NEW" newsan -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined -DNEW -DWS & wait
