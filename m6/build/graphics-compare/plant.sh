#!/bin/bash
# Copies the changed driver into $3, plants bug number $4 there and builds it. Never touches the real source.
OLD=$1; NEW=$2; M=$3; N=$4; rm -rf "$M/drivers" "$M/o"; mkdir -p "$M/drivers"; cp -R "$NEW/drivers/AppleAgxWddm" "$M/drivers/"
for h in agx_uat.h kmd_uapi.h; do p=$(cd "$NEW"; find . -name $h -not -path '*/build/*' | head -1); mkdir -p "$M/$(dirname "$p")"; cp "$NEW/$(dirname "$p")"/*.h "$M/$(dirname "$p")/"; done
python3 -I - "$M" "$N" > "$M/what" <<'PY'
import sys
c='/drivers/AppleAgxWddm/core/'
M=[('agxw_agx3_compute.c','r[i].value &= ~(UINT64_C(1) << 25);',';'),('agxw_agx3_render.c','store_p->tile_config |= UINT64_C(0x10000);',';'),('agxw_agx3_render.c','*load_p = *p;',';'),
('agxw_agx3_translate.c','p->depth_stride = 0;',';'),('agxw_agx3_render.c','ws->common_parameters.layermeta = p->layermeta != 0u ? p->layermeta : p->heapmeta;',''),
('agxw_agx3_translate.c','p->stencil_aux_stride = 0;',';'),('agxw_agx3_compute.c','put_program_register(raw, &reg_count, &r_17e9);',';')]
f,a,b=M[int(sys.argv[2])]; p=sys.argv[1]+c+f; s=open(p).read(); assert a in s,(f,a); open(p,'w').write(s.replace(a,b,1)); print(f'planted bug {int(sys.argv[2])+1} ({f}, "{a[:44]}")')
PY
"$(dirname "$0")/build.sh" "$OLD" "$M" "$M/o" > "$M/b.log" 2>&1; cat "$M/what"
