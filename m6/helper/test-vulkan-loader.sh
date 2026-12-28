#!/bin/bash
# Khronos's own loader tests, built from the same source for this Mac. Pretend drivers only: no GPU, no Windows, no network.
# CMAKE_APPLE_SILICON_PROCESSOR: this cmake is an Intel program, so without it the ARM assembly is left out.
# googletest comes from Mesa's source tree. First argument: plain or asan
set -u
. "$(dirname "$0")/env.sh"
KIND=${1:-plain}
B=$BUILD_ROOT/loader-tests-$KIND-arm64
G=$BUILD_ROOT/gtest-from-mesa-$KIND
CM=/usr/local/bin/cmake
NN='(version 1)(allow default)(deny network-outbound (remote ip))'
LOG=$H/logs/t-loader-$KIND
mkdir -p "$G/googletest" # the loader's setup looks for this folder name
printf '%s\n' \
  "add_library(gtest STATIC $MESA_SOURCE/src/gtest/src/gtest-all.cc)" \
  "target_include_directories(gtest PUBLIC $MESA_SOURCE/src/gtest/include PRIVATE $MESA_SOURCE/src/gtest)" \
  "target_compile_features(gtest PUBLIC cxx_std_17)" > "$G/CMakeLists.txt"
ASAN=OFF
[ "$KIND" = asan ] && ASAN=ON
build() {
  sandbox-exec -p "$NN" "$CM" -S "$H/src/vulkan-headers" -B "$B/headers" -G Ninja -DCMAKE_MAKE_PROGRAM="$NINJA" \
    -DCMAKE_INSTALL_PREFIX="$B/headers-install" -DCMAKE_BUILD_TYPE=Release &&
  "$CM" --install "$B/headers" &&
  sandbox-exec -p "$NN" "$CM" -S "$H/src/vulkan-loader" -B "$B/build" -G Ninja -DCMAKE_MAKE_PROGRAM="$NINJA" \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_APPLE_SILICON_PROCESSOR=arm64 -DCMAKE_C_COMPILER=/usr/bin/clang -DCMAKE_CXX_COMPILER=/usr/bin/clang++ \
    -DVULKAN_HEADERS_INSTALL_DIR="$B/headers-install" -DBUILD_TESTS=ON -DGOOGLETEST_INSTALL_DIR="$G" \
    -DPython3_EXECUTABLE="$TOOLCHAINS/mesa-venv/bin/python3" -DLOADER_ENABLE_ADDRESS_SANITIZER=$ASAN &&
  sandbox-exec -p "$NN" "$NINJA" -C "$B/build" -j 6
}
if ! build > "$LOG-build.log" 2>&1; then
  echo "$KIND: build FAILED"
  grep -nE 'error|Error' "$LOG-build.log" | head -8 | cut -c1-220
  exit 1
fi
cd "$B/build" || exit 1
sandbox-exec -p "$NN" /usr/local/bin/ctest -j 6 --timeout 60 > "$LOG.log" 2>&1
echo "$KIND: ctest exit $?"
grep -E 'tests passed|tests failed' "$LOG.log"
sed -n '/The following tests/,$p' "$LOG.log" | head -20
