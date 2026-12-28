FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends clang lld llvm gcc g++ libc6-dev libclang-rt-18-dev make git python3 python3-venv python3-pip qemu-user device-tree-compiler acpica-tools zlib1g-dev mtools ca-certificates file xz-utils
RUN python3 -m venv /v && /v/bin/pip -q install pytest pytest-xdist construct pyserial
RUN apt-get install -y --no-install-recommends curl && curl --proto "=https" --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain 1.99.1 -t aarch64-unknown-none-softfloat
ENV PATH=/root/.cargo/bin:$PATH
