#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORK_DIR="${ROOT_DIR}/_work"
SRC_DIR="${WORK_DIR}/finufft"
BUILD_DIR="${SRC_DIR}/build-gcc13"
PERFTEST_DIR="${BUILD_DIR}/perftest"
RESULT_DIR="${ROOT_DIR}/results"
CSV_BOUND="${RESULT_DIR}/finufft_3d_bound_threads.csv"
CSV_DEFAULT="${RESULT_DIR}/finufft_3d_default_48_96.csv"

THREADS=(1 2 4 8 16 24 32 48 64 96)
N_RUNS=5
N1=192
N2=192
N3=192
M=8E6
TOL=1E-6

if [[ ! -x "${PERFTEST_DIR}/perftest" ]]; then
  echo "Missing ${PERFTEST_DIR}/perftest. Run ./scripts/build_finufft.sh first." >&2
  exit 1
fi

mkdir -p "${RESULT_DIR}"
module load gcc/13.3.0 fftw openmpi cmake/3.31.6

run_case() {
  local type="$1"
  local threads="$2"
  local mode="$3"
  local result

  if [[ "${mode}" == "socket0_local" ]]; then
    result=$(numactl --physcpubind="0-$((threads - 1))" --membind=0 \
      "${PERFTEST_DIR}/perftest" \
      --prec d --type "${type}" --n_runs "${N_RUNS}" \
      --N1 "${N1}" --N2 "${N2}" --N3 "${N3}" \
      --M "${M}" --tol "${TOL}" --threads "${threads}")
  else
    result=$(numactl --physcpubind="0-$((threads - 1))" --interleave=all \
      "${PERFTEST_DIR}/perftest" \
      --prec d --type "${type}" --n_runs "${N_RUNS}" \
      --N1 "${N1}" --N2 "${N2}" --N3 "${N3}" \
      --M "${M}" --tol "${TOL}" --threads "${threads}")
  fi

  local setpts execs amort
  setpts=$(printf '%s\n' "${result}" | awk -F, '$1=="setpts"{printf "%s,%s", $4,$5}')
  execs=$(printf '%s\n' "${result}" | awk -F, '$1=="execute"{printf "%s,%s", $4,$5}')
  amort=$(printf '%s\n' "${result}" | awk -F, '$1=="amortized"{printf "%s", $4}')
  printf "%s,%s,%s,%s,%s,%s\n" "${type}" "${threads}" "${mode}" "${setpts}" "${execs}" "${amort}"
}

echo "type,threads,policy,setpts_mean_ms,setpts_min_ms,execute_mean_ms,execute_min_ms,amortized_mean_ms" > "${CSV_BOUND}"
for type in 1 2; do
  for threads in "${THREADS[@]}"; do
    if [[ "${threads}" -le 48 ]]; then
      policy="socket0_local"
    else
      policy="dual_interleave"
    fi
    run_case "${type}" "${threads}" "${policy}" | tee -a "${CSV_BOUND}"
  done
done

echo "type,threads,setpts_mean_ms,setpts_min_ms,execute_mean_ms,execute_min_ms,amortized_mean_ms" > "${CSV_DEFAULT}"
for type in 1 2; do
  for threads in 48 96; do
    result=$("${PERFTEST_DIR}/perftest" \
      --prec d --type "${type}" --n_runs "${N_RUNS}" \
      --N1 "${N1}" --N2 "${N2}" --N3 "${N3}" \
      --M "${M}" --tol "${TOL}" --threads "${threads}")
    setpts=$(printf '%s\n' "${result}" | awk -F, '$1=="setpts"{printf "%s,%s", $4,$5}')
    execs=$(printf '%s\n' "${result}" | awk -F, '$1=="execute"{printf "%s,%s", $4,$5}')
    amort=$(printf '%s\n' "${result}" | awk -F, '$1=="amortized"{printf "%s", $4}')
    printf "%s,%s,%s,%s,%s\n" "${type}" "${threads}" "${setpts}" "${execs}" "${amort}" | tee -a "${CSV_DEFAULT}"
  done
done
