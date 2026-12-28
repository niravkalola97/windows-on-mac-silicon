#!/bin/bash
# Runs the startup layer's full test suite on Linux, in a private copy. Results go to /out.
mkdir -p /w && cp -a /src/. /w && cd /w && rm -rf build && git config --global --add safe.directory '*'
export PATH=/v/bin:$PATH
mkdir -p build && cp /src/build/build_cfg.h /src/build/build_tag.h build/ 2>/dev/null
(python -m pytest -q -n 7 -p no:cacheprovider tests/python tests/test_t8122_gpu_reader.py tests/test_t8122_gpu_resources.py > /out/linux-pytest.log 2>&1; echo "pytest exit $?") &
(ls tests/run-*.sh | xargs -P 4 -n 1 sh -c 'n=$(basename $0 .sh); if sh $0 > /out/linux-$n.log 2>&1; then echo "ok   $n"; else echo "FAIL $n"; fi' > /out/linux-shell.txt) &
wait
