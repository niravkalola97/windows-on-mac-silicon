#!/bin/bash
# Downloads the approved list for the four graphics helper files (W16, 2026-12-27). Fetches exact versions only.
set -u; H=$(cd "$(dirname "$0")" && pwd); cd "$H"; L=$H/logs
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0 GIT_LFS_SKIP_SMUDGE=1
gitat(){ # name url ref
  local d=$H/src/$1; [ -d "$d/.git" ] && { echo "$1 already here"; return; }; mkdir -p "$d"; git -C "$d" init -q && git -C "$d" -c core.hooksPath=/dev/null fetch -q --depth 1 "$2" "$3" && git -C "$d" -c core.hooksPath=/dev/null -c advice.detachedHead=false checkout -q FETCH_HEAD && echo "$1 $(git -C "$d" rev-parse HEAD) $(du -sm "$d/.git" | cut -f1) MB fetched" || echo "$1 FAILED"; }
( gitat mesa https://github.com/aurora-silicon/mesa.git 40be4de10148e923d96fab2198acc43842b893fd
  cd src/mesa && eval "$(grep -E '^(revision|source_hash|source_url|source_fallback_url|source_filename|patch_url|patch_filename|patch_hash|url) *=' subprojects/DirectX-Headers.wrap | sed 's/ *= */=/;s/^/DX_/')"
  echo "DirectX-Headers wanted by Mesa: ${DX_revision:-${DX_source_filename:-?}}"; gitat directx-headers https://github.com/microsoft/DirectX-Headers.git "${DX_revision:-main}" ) > $L/f-mesa.log 2>&1 &
( gitat dxvk https://github.com/doitsujin/dxvk.git 1a5919b7edd111887648d1e8bf0c32733e2e00d3; cd src/dxvk && git -c core.hooksPath=/dev/null submodule update -q --init --recursive --depth 1 -j 6; git submodule status --recursive ) > $L/f-dxvk.log 2>&1 &
( gitat spirv-tools https://github.com/KhronosGroup/SPIRV-Tools.git refs/tags/vulkan-sdk-1.4.370.0; r=$(sed -nE "s/.*'spirv_headers_revision': *'([0-9a-f]{40})'.*/\1/p" src/spirv-tools/DEPS); echo "SPIRV-Headers wanted: $r"; gitat spirv-headers https://github.com/KhronosGroup/SPIRV-Headers.git "$r" ) > $L/f-spirv.log 2>&1 &
( gitat spirv-llvm-translator https://github.com/KhronosGroup/SPIRV-LLVM-Translator.git refs/tags/v22.1.9; echo "headers it was made for: $(cat src/spirv-llvm-translator/spirv-headers-tag.conf)" ) > $L/f-translator.log 2>&1 &
( curl -fsSL --retry 3 -o dl/llvm-mingw.tar.xz https://github.com/mstorsjo/llvm-mingw/releases/download/20260616/llvm-mingw-20260616-ucrt-macos-universal.tar.xz
  s=$(shasum -a 256 dl/llvm-mingw.tar.xz | cut -d' ' -f1); [ "$s" = 2cab02a2e964bd4aae981150a45985d07c657cfa8d244959eb9e2dcc5eedd7b1 ] && echo "llvm-mingw checksum matches GitHub's" && mkdir -p toolchains/llvm-mingw && tar -xJf dl/llvm-mingw.tar.xz -C toolchains/llvm-mingw --strip-components 1 && toolchains/llvm-mingw/bin/aarch64-w64-mingw32-clang --version | head -1 || echo "llvm-mingw FAILED $s" ) > $L/f-mingw.log 2>&1 &
( /usr/local/bin/python3.14 -m venv toolchains/mesa-venv && toolchains/mesa-venv/bin/pip install -q --disable-pip-version-check --only-binary :all: meson==1.13.1 mako==1.4.3 markupsafe==3.0.4 pyyaml==6.0.5 packaging==26.4 && toolchains/mesa-venv/bin/pip list --disable-pip-version-check | tail -n +3 | tr -s ' ' | tr '\n' ',' ) > $L/f-python.log 2>&1 &
( export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_INSTALL_UPGRADE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1 HOMEBREW_NO_ENV_HINTS=1
  /opt/homebrew/bin/brew install --dry-run ninja pkgconf glslang spirv-tools spirv-headers ripgrep pcre2 ) > $L/f-brew-dry.log 2>&1 &
wait; for f in $L/f-*.log; do echo "## $(basename $f)"; tail -12 $f; done
