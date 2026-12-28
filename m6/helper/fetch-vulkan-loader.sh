#!/bin/bash
# Khronos Vulkan-Loader and Vulkan-Headers source, at the exact versions Glass gpu/vulkan-loader-port/build-windows.sh requires.
set -eu; . "$(dirname "$0")/env.sh"; P=$W/Glass/gpu/vulkan-loader-port/build-windows.sh
get(){ local d=$H/src/$1 pin=$3; mkdir -p "$d"; cd "$d"; [ -d .git ] || git init -q .; git -c protocol.version=2 fetch -q --depth 1 "https://github.com/KhronosGroup/$2.git" "$pin"; git checkout -q --detach FETCH_HEAD
 [ "$(git rev-parse HEAD)" = "$pin" ] && echo "$2 $pin $(git log -1 --format=%cs) fetched $(du -sh .git | cut -f1)"; ls LICENSE* | tr '\n' ' '; echo; }
get vulkan-loader Vulkan-Loader "$(sed -nE 's/^loader_pin=//p' $P)"; get vulkan-headers Vulkan-Headers "$(sed -nE 's/^headers_pin=//p' $P)"
