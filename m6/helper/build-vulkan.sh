#!/bin/bash
# The Vulkan driver (vulkan_asahi.dll) from the public Mesa. No network.
. "$(dirname "$0")/env.sh"; export MESA_CLC_NATIVE=$TOOLCHAINS/mesa-clc-native
exec sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip))' $W/Glass/gpu/honeykrisp-port/build-windows.sh arm64 d3dkmt
