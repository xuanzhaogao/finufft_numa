#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORK_DIR="${ROOT_DIR}/_work"
SRC_DIR="${WORK_DIR}/finufft"
BUILD_DIR="${SRC_DIR}/build-gcc13"

mkdir -p "${WORK_DIR}"

if [[ ! -d "${SRC_DIR}/.git" ]]; then
  git clone https://github.com/flatironinstitute/finufft.git "${SRC_DIR}"
fi

cd "${SRC_DIR}"
module load gcc/13.3.0 fftw openmpi cmake/3.31.6

cmake -S . -B "${BUILD_DIR}" \
  -DCMAKE_BUILD_TYPE=Release \
  -DFINUFFT_BUILD_TESTS=ON

cmake --build "${BUILD_DIR}" --parallel 32
