#!/bin/sh
# Run from the source directory. Never reuse or overwrite an existing run.
set -eu
src=$(pwd)
dir=${1:-run}
mkdir -- "$dir"
cd -- "$dir"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
export PYTHONDONTWRITEBYTECODE=1
for prog in mid last check; do
    "${CXX:-g++}" -std=c++17 -O3 -fopenmp "$src/$prog.cpp" -o "$prog"
done
python3 "$src/build.py"
./mid
./last
sha256sum -c "$src/SHA256SUMS"
./check > checked.txt
cat checked.txt
diff -u "$src/checked.txt" checked.txt
