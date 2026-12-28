#!/bin/bash
# mesa_clc, vtn_bindgen2 and asahi_clc for this Mac, from the same Mesa source as the Vulkan driver. No network.
# Options follow Glass tools/one-tree/build-native-tools.py; LLVM 22 is used in place of its LLVM 23.
set -eu; . "$(dirname "$0")/env.sh"; B=$BUILD_ROOT/clc; NN='(version 1)(allow default)(deny network-outbound (remote ip))'
export PATH=$H/toolchains/mesa-venv/bin:/opt/homebrew/opt/llvm@22/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin CC=$LV/clang CXX=$LV/clang++ OBJC=$LV/clang
export PKG_CONFIG_PATH=$TOOLCHAINS/spirv-llvm-translator/lib/pkgconfig:/opt/homebrew/opt/spirv-tools/lib/pkgconfig PKG_CONFIG=/opt/homebrew/bin/pkgconf
rm -rf "$B"; sandbox-exec -p "$NN" meson setup "$B" $MESA_SOURCE --wrap-mode=nodownload --buildtype=release -Db_ndebug=true -Dllvm=enabled -Dshared-llvm=enabled -Dmesa-clc=enabled -Dinstall-mesa-clc=true \
 -Dprecomp-compiler=enabled -Dinstall-precomp-compiler=true -Dtools=${ASAHI_TOOLS:-asahi} -Dgallium-drivers= -Dvulkan-drivers= -Dplatforms= -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dzstd=disabled -Dvalgrind=disabled -Dbuild-tests=false
T=$(sandbox-exec -p "$NN" $NINJA -C "$B" -t targets all | sed -nE 's/^([^:]*\/(mesa_clc|vtn_bindgen2|asahi_clc|aurora_clc)): .*/\1/p' | sort -u); echo "targets: $T"
sandbox-exec -p "$NN" $NINJA -C "$B" $T; mkdir -p $TOOLCHAINS/mesa-clc-native/bin; for t in $T; do cp "$B/$t" $TOOLCHAINS/mesa-clc-native/bin/; done; ls -la $TOOLCHAINS/mesa-clc-native/bin
