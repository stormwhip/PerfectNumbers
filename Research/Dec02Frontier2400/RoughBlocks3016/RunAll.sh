#!/usr/bin/env bash
# Run with bash from Linux/WSL. No installation or network access is performed.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd -- "$here"
# Local executables are build artifacts, not certificate inputs.
${CXX:-g++} -O3 -std=c++17 Rough.cpp -lgmp -o Rough
${CXX:-g++} -O3 -std=c++17 -fopenmp RoughIndependent.cpp -o RoughIndependent
for verifier in Verify.py Verify5218.py Verify2818.py Verify1618.py VerifyParent46.py; do
    timeout 1100s "${PYTHON:-python3}" -I -S -B "$verifier" --rough ./Rough --independent-rough ./RoughIndependent "$@"
done
# Extra scanner flags are present only if the caller passes them, so consume
# only --repo here, or leave it to the same automatic discovery.
repo_args=()
while (( $# )); do
    case "$1" in
        --repo) repo_args+=("$1" "${2:?missing --repo path}"); shift 2 ;;
        --repo=*) repo_args+=("$1"); shift ;;
        --workers|--independent-seconds) shift 2 ;;
        --workers=*|--independent-seconds=*) shift ;;
        *) echo "Unsupported RunAll option: $1" >&2; exit 2 ;;
    esac
done
timeout 120s "${PYTHON:-python3}" -I -S -B VerifyForestBatch.py "${repo_args[@]}"
timeout 120s "${PYTHON:-python3}" -I -S -B VerifyParent96.py "${repo_args[@]}"
timeout 120s "${PYTHON:-python3}" -I -S -B VerifyParents60.py "${repo_args[@]}"
