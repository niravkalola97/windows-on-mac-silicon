#!/bin/bash
# vulkan-1.dll for Windows on Arm, from Khronos's unchanged source, with the project's own script. No network.
. "$(dirname "$0")/env.sh"; export CMAKE=/usr/local/bin/cmake VULKAN_LOADER_SOURCE=$H/src/vulkan-loader VULKAN_HEADERS_SOURCE=$H/src/vulkan-headers CMAKE_BUILD_PARALLEL_LEVEL=12
exec sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip))' $W/Glass/gpu/vulkan-loader-port/build-windows.sh arm64
