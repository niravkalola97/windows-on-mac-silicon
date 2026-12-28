#!/bin/bash
set -eu; . "$(dirname "$0")/../env.sh"; cd $W; C=Glass/drivers/AppleAgxWddm/core; M=$MESA_SOURCE; O=$BUILD_ROOT/j804-handshake
sources(){ echo helper/tests/j804-handshake.c $M/src/aurora/lib/agx_chip.c $M/src/aurora/lib/agx_d3dkmt_core.c $C/agxw_contract.c $C/agxw_agx3_params.c $C/agxw_profile.c; }
cc -std=gnu11 -O2 -g -fsanitize=address,undefined -fno-sanitize-recover=all -DID_COUNTS=0x00010206u ${EXTRA:-} -DHAVE___BUILTIN_POPCOUNTLL -DHAVE___BUILTIN_POPCOUNT -DHAVE___BUILTIN_CLZ -DHAVE___BUILTIN_CLZLL -DHAVE___BUILTIN_CTZ -DHAVE___BUILTIN_FFS -DHAVE___BUILTIN_FFSLL -DHAVE___BUILTIN_UNREACHABLE -DHAVE_PTHREAD -DHAVE_STRUCT_TIMESPEC \
 -I$M/src/aurora/lib -I$M/src/aurora -I$M/src -I$M/include -I$C -IGlass/drivers/AppleAgxGpu/cores/agx-uat-core $(sources) -o $O; $O
