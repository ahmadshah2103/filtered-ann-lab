#!/usr/bin/env bash
# Build the Stanford ACORN FAISS fork and the v14 CLI. Optional; CI does not run this.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORKDIR="${ACORN_WORKDIR:-/tmp/v14_ext}"
SRC="${WORKDIR}/ACORN"
mkdir -p "$WORKDIR"
if [[ ! -d "$SRC/.git" ]]; then
  git clone --depth 1 https://github.com/stanford-futuredata/ACORN.git "$SRC"
fi
# CMake 3.28 rejects PUBLIC include dirs that live under the build tree.
python3 - <<'PY'
from pathlib import Path
p = Path("/tmp/v14_ext/ACORN/CMakeLists.txt")
text = p.read_text()
old = "target_include_directories(faiss PUBLIC ${nlohmann_json_SOURCE_DIR}/include)"
new = "target_include_directories(faiss PUBLIC $<BUILD_INTERFACE:${nlohmann_json_SOURCE_DIR}/include>)"
if old in text:
    p.write_text(text.replace(old, new, 1))
PY
cmake -S "$SRC" -B "$SRC/build" \
  -DFAISS_ENABLE_GPU=OFF \
  -DFAISS_ENABLE_PYTHON=OFF \
  -DFAISS_ENABLE_C_API=OFF \
  -DBUILD_TESTING=OFF \
  -DBUILD_SHARED_LIBS=ON \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_COMPILER="${CXX:-g++}"
cmake --build "$SRC/build" -j"$(nproc)" --target faiss
LIB="$(find "$SRC/build" -name 'libfaiss.so' | head -1)"
if [[ -z "$LIB" ]]; then
  echo "libfaiss.so not found after ACORN build" >&2
  exit 1
fi
g++ -O3 -std=c++17 -I"$SRC" \
  "$ROOT/scripts/acorn_v14_cli.cpp" \
  -L"$(dirname "$LIB")" -lfaiss -Wl,-rpath,"$(dirname "$LIB")" \
  -o "$WORKDIR/acorn_v14_cli"
echo "built $WORKDIR/acorn_v14_cli linked against $LIB"
