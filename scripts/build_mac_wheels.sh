#!/usr/bin/env bash
# Build and test the macOS (Apple silicon) wheels from the committed state of
# this checkout: scripts/build_mac_wheels.sh OUTPUT_DIR
#
# Needs, in an environment on PATH: pip install cibuildwheel==4.4.0
# and Homebrew gcc, and every Python below from python.org (cibuildwheel names
# the installer that is missing).
#
# To release, from the branch that is released:
#   scripts/build_mac_wheels.sh OUTPUT_DIR
#   gh release create vX.Y.Z --draft --target BRANCH OUTPUT_DIR/*.whl
# then publish the draft. release_gfs.yml builds the Linux wheels, and publishes
# nothing if a macOS wheel is missing.
set -euo pipefail

mkdir -p "$1"
out=$(cd "$1" && pwd)
repo=$(cd "$(dirname "$0")/.." && pwd)
source=$(mktemp -d)
trap 'rm -rf "$source"' EXIT
git -C "$repo" archive HEAD | tar xf - -C "$source"

brew_bin=$(brew --prefix)/bin
CC=$(ls "$brew_bin"/gcc-[0-9]* | sort -V | tail -1)
FC=$(ls "$brew_bin"/gfortran-[0-9]* | sort -V | tail -1)
export CC FC F77="$FC"

export CIBW_BUILD="cp311-* cp312-* cp313-* cp314-*"
export CIBW_ARCHS_MACOS=arm64
# delocate copies Homebrew's libgfortran, libgomp and libquadmath into the wheel.
# They are built for a macOS version of their own, 15.0 for gcc 15.2, and the
# wheel cannot support an older one: delocate stops if they need a newer one.
# GFS_ARCH_FLAGS: the M1 is the oldest Apple silicon Mac.
export CIBW_ENVIRONMENT="CLIMT_ARCH=Darwin MACOSX_DEPLOYMENT_TARGET=15.0 SDKROOT=$(xcrun --show-sdk-path) GFS_ARCH_FLAGS=-mcpu=apple-m1"
# Runs on every wheel, outside the source tree, in a fresh environment with the
# newest climt on PyPI: what a user who installs the wheel gets.
export CIBW_TEST_COMMAND="python {project}/tests/check_installed_wheel.py"

cd "$source"
cibuildwheel --platform macos --output-dir "$out"
ls -l "$out"
