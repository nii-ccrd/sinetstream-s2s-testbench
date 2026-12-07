#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone --quiet https://github.com/nii-ccrd/sinetstream-s2s.git "$tmp/toolkit"
git -C "$tmp/toolkit" checkout --quiet "$(cat TOOLKIT_COMMIT)"
sh "$tmp/toolkit/scripts/verify-sport.sh" "$PWD" "$tmp/verify" "${SPORT_REPOSITORY:-$(git remote get-url origin | sed -E 's#.*github.com[:/]##;s#\.git$##')}"
