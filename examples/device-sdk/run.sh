#!/bin/sh
# Build only the pinned SDK sources. Leave both worktrees untouched.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
repo=${1:?usage: sh examples/device-sdk/run.sh /path/to/sinetstream-s2s}
rev=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$here/sdk.lock.json")
if ! git -C "$repo" cat-file -e "$rev^{commit}" 2>/dev/null; then
    echo "S2S checkout must contain Device SDK commit $rev. See examples/device-sdk/README.md." >&2
    exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git -C "$repo" archive -o "$tmp/src.tar" "$rev" scripts/build-device-sdk.py \
    packages/device-micropython/s2s publisher/_/atoms3r-motion/v1/archive
tar -xf "$tmp/src.tar" -C "$tmp"
python3 -I "$tmp/scripts/build-device-sdk.py" "$tmp/kit"
python3 -I "$here/demo.py" "$tmp/kit"
