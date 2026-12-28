# Settings for building the Windows drivers on this Mac. Use: . m6/driver-env.sh
export AURORA_ASAHI_WORKSPACE=/Users/mac/Documents/WinonMac/m6/workspace
export CLANG_CL=/opt/homebrew/opt/llvm@22/bin/clang-cl LINKER=/opt/homebrew/opt/lld@22/bin/lld-link LLVM_READOBJ=/opt/homebrew/opt/llvm@22/bin/llvm-readobj LLVM_LIB=/opt/homebrew/opt/llvm@22/bin/llvm-lib
export LLVM_DLLTOOL=/opt/homebrew/opt/llvm@22/bin/llvm-dlltool LLVM_OBJDUMP=/opt/homebrew/opt/llvm@22/bin/llvm-objdump OSSLSIGNCODE=/opt/homebrew/bin/osslsigncode
export SDK_LIB_ROOT=/Users/mac/Documents/WinonMac/m6/workspace/build/deps/windows-sdk-cpp-arm64-26100.6584/package/c
export SDK_UM_LIB=/Users/mac/Documents/WinonMac/m6/workspace/build/deps/windows-sdk-cpp-arm64-26100.6584/package/c/um/arm64
export SDK_ROOT=/Users/mac/Documents/WinonMac/m6/workspace/sdk-merged
