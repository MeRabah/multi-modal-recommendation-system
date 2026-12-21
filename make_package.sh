#!/bin/bash
# Build the folder required on the flash drive: dist/PROJECT_<group>_Multimodal_Recommendation
# Usage: ./make_package.sh <group number>
set -euo pipefail
cd "$(dirname "$0")"
[ $# -eq 1 ] || { echo "usage: ./make_package.sh <group number>"; exit 1; }
if [ -n "$(git status --porcelain)" ]; then
  echo "Commit your changes first: only committed files are packaged."; exit 1
fi
out="dist/PROJECT_$1_Multimodal_Recommendation"
[ ! -e "$out" ] || { echo "$out already exists; move it away first."; exit 1; }
mkdir -p "$out"

# every committed file except the code
git archive HEAD -- 01_REPORT 02_DOCUMENTATION 04_DEFENSE 05_DATASETS 06_PEER_EVALUATION 07_EXTRA | tar -x -C "$out"

# the code as its own Git repository, with its full history
code=$(git subtree split --quiet --prefix=03_CODE HEAD)
git init --quiet -b main "$out/03_CODE"
git -C "$out/03_CODE" fetch --quiet "$PWD" "$code"
git -C "$out/03_CODE" reset --quiet --hard FETCH_HEAD

# files that stay out of Git
for f in 04_DEFENSE/demo_video.mp4 06_PEER_EVALUATION/member1_evaluation.pdf 06_PEER_EVALUATION/member2_evaluation.pdf 06_PEER_EVALUATION/member3_evaluation.pdf; do
  if [ -f "$f" ]; then cp "$f" "$out/$f"; else echo "missing: $f"; fi
done
if command -v rar >/dev/null; then
  (cd dist && rar a -r "$(basename "$out").rar" "$(basename "$out")" >/dev/null) && echo "created $out.rar"
else
  echo "rar is not installed: compress $out with WinRAR (.zip is refused)."
fi
echo "ready: $out"
