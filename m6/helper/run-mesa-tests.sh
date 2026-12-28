#!/bin/bash
# Relink Mesa's tests with Mesa's own C11 thread library (Linux has it built in), then run every test that built.
. "$(dirname "$0")/env.sh"; B=$BUILD_ROOT/mesa-tests; NN='(version 1)(allow default)(deny network-outbound (remote ip))'; export LIBRARY_PATH=$BUILD_ROOT/test-stubs
export PATH=$H/toolchains/mesa-venv/bin:/opt/homebrew/opt/llvm@22/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin CC=$LV/clang CXX=$LV/clang++ OBJC=$LV/clang PKG_CONFIG=/opt/homebrew/bin/pkgconf
export PKG_CONFIG_PATH=$TOOLCHAINS/spirv-llvm-translator/lib/pkgconfig:/opt/homebrew/opt/spirv-tools/lib/pkgconfig
C=$B/src/c11/impl/libmesa_util_c11.a; sandbox-exec -p "$NN" meson configure $B "-Dc_link_args=$C" "-Dcpp_link_args=$C" >/dev/null || exit 9
sandbox-exec -p "$NN" $NINJA -C $B -k 0 all > $H/logs/t-mesa-build2.log 2>&1; echo "build exit $?; steps that still fail: $(grep -c '^FAILED' $H/logs/t-mesa-build2.log)"
meson introspect $B --tests > $B/tests.json; python3 -I - $B <<'PY'
import json,os,subprocess,sys,concurrent.futures as cf,collections
B=sys.argv[1]; T=json.load(open(B+'/tests.json')); run=[];miss=[]
for t in T:
    need=[a for a in t['cmd'] if a.startswith(B)]
    (run if all(os.path.exists(a) for a in need) else miss).append(t)
def go(t):
    e=dict(os.environ); e.update(t['env'] if isinstance(t['env'],dict) else {})
    try:
        r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network-outbound (remote ip))']+t['cmd'],cwd=t['workdir'] or B,env=e,capture_output=True,text=True,errors='replace',timeout=240)
        return t,r.returncode,(r.stdout+r.stderr)[-600:]
    except subprocess.TimeoutExpired: return t,'timeout',''
with cf.ThreadPoolExecutor(12) as p: R=list(p.map(go,run))
def grp(t): return 'Apple GPU' if any('asahi' in s or 'aurora' in s or 'honeykrisp' in s or 'agx' in s for s in t['suite']) or 'src/aurora' in ' '.join(t['cmd']) else 'shared Mesa'
c=collections.Counter()
for t,rc,o in R: c[grp(t),'pass' if rc==0 else 'skip' if rc==77 else 'FAIL']+=1
for t in miss: c[grp(t),'not built']+=1
for k in sorted(c): print(*k,c[k],sep=' | ')
print('--- failures'); [print(grp(t),t['name'],rc,'|',o.strip().replace('\n',' / ')[-260:]) for t,rc,o in R if rc not in(0,77)]
json.dump({'not_built':sorted(t['name'] for t in miss),'failed':sorted(t['name'] for t,rc,o in R if rc not in(0,77)),'passed':sorted(t['name'] for t,rc,o in R if rc==0)},open(B+'/result.json','w'),indent=1)
PY
