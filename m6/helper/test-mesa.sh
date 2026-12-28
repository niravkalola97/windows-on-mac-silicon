#!/bin/bash
# Mesa's own tests for the Apple GPU code, built for and run on this Mac. No network, no GPU use.
set -u; . "$(dirname "$0")/env.sh"; B=$BUILD_ROOT/mesa-tests; NN='(version 1)(allow default)(deny network-outbound (remote ip))'
export PATH=$H/toolchains/mesa-venv/bin:/opt/homebrew/opt/llvm@22/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin CC=$LV/clang CXX=$LV/clang++ OBJC=$LV/clang
export PKG_CONFIG_PATH=$TOOLCHAINS/spirv-llvm-translator/lib/pkgconfig:/opt/homebrew/opt/spirv-tools/lib/pkgconfig PKG_CONFIG=/opt/homebrew/bin/pkgconf
# An empty stand-in for the Vulkan loader: tests that really call it fail to link and are listed.
mkdir -p $BUILD_ROOT/test-stubs; echo 'int winonmac_empty_vulkan_stub;' | $CC -x c -dynamiclib -o $BUILD_ROOT/test-stubs/libvulkan.dylib - ; export LIBRARY_PATH=$BUILD_ROOT/test-stubs
[ -f $B/build.ninja ] || sandbox-exec -p "$NN" meson setup "$B" $MESA_SOURCE --wrap-mode=nodownload --buildtype=debugoptimized -Db_ndebug=false -Dllvm=enabled -Dshared-llvm=enabled -Dmesa-clc=enabled -Dprecomp-compiler=enabled \
 -Dtools=asahi -Dgallium-drivers= -Dvulkan-drivers=${VKD:-} -Dplatforms= -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dzstd=disabled -Dvalgrind=disabled -Dbuild-tests=true || exit 9
sandbox-exec -p "$NN" $NINJA -C "$B" -k 0 all; echo "build exit $?"
