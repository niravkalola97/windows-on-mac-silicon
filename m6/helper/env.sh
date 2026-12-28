# Settings for building the four graphics helper files. Use: . m6/helper/env.sh
H=/Users/mac/Documents/WinonMac/m6/helper; W=${H%/helper}; LV=/opt/homebrew/opt/llvm@22/bin
export TOOLCHAINS=$H/toolchains BUILD_ROOT=$W/build/helper DXVK_SOURCE=$H/src/dxvk MESA_SOURCE=$H/src/mesa
export LLVM_READOBJ=$LV/llvm-readobj LLVM_OBJDUMP=$LV/llvm-objdump LLVM_NM=$LV/llvm-nm LLVM_STRIP=$TOOLCHAINS/llvm-mingw/bin/llvm-strip NINJA=/opt/homebrew/bin/ninja
export GLSLANG=/opt/homebrew/bin/glslangValidator GLSLANG_VALIDATOR=/opt/homebrew/bin/glslangValidator
export WDK_ROOT=$W/workspace/build/deps/wdk-arm64-26100.6584/package/c SDK_ROOT=$W/workspace/build/deps/windows-sdk-cpp-26100.6584/package/c
export PATH=$H/toolchains/mesa-venv/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1; unset CCACHE
