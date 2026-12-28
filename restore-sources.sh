#!/bin/bash
# Fetches aura, Glass and mu at the versions used here and applies our changes.
# Usage: bash restore-sources.sh [TARGET FOLDER]     (default: m6 next to this file)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
base="${SOURCE_BASE:-https://github.com/aurora-silicon}"
target="${1:-$here/m6}"
mkdir -p "$target"

get() { # name, version, patch or nothing
    if [ -e "$target/$1" ]; then echo "$1: already there, left as it is"; return; fi
    git clone --quiet --no-checkout "$base/$1" "$target/$1"
    git -C "$target/$1" checkout --quiet --detach "$2"
    if [ -n "${3:-}" ]; then git -C "$target/$1" apply --whitespace=nowarn "$here/m6/patches/$3"; fi
    echo "$1: ready"
}

get aura  ebaa91f3cee1f59e10c79fc3e8aa1d5738b425f5 aura-complete.patch
get Glass 0443d8358cfb8b88c2110b2afab7a8de48dc7c51 Glass-complete.patch
get mu    76db83f7dcf87f401565a5153e3014ecc9f67797
echo "mu also needs its parts:  git -C \"$target/mu\" submodule update --init"
