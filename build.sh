#!/bin/sh
# Builds the C++ solvers into bin/ with the system compiler (Clang on a Mac).
# Set CXX to use another one.
set -e
cd "$(dirname "$0")"
mkdir -p bin
for s in hc3 hinit hsyl; do "${CXX:-c++}" -O2 -std=c++17 -o "bin/$s" "solvers/$s.cpp"; done
echo "solvers built in bin/"
