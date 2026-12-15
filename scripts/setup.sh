#!/usr/bin/env bash
# One-time (re-runnable) setup for macOS on Apple Silicon. Downloads about 1.7 GB. No accounts, no API keys.
# Everything lands inside this folder; your own Blender profile is not touched.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/tools"; M="$ROOT/models"; mkdir -p "$TOOLS" "$M" "$ROOT/assets"
fetch() { [ -s "$2" ] || { curl -fL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }

[ -x "$ROOT/studio_kit/.venv/bin/python" ] || uv venv --python 3.12 "$ROOT/studio_kit/.venv"
uv pip install -q --python "$ROOT/studio_kit/.venv/bin/python" -r "$ROOT/requirements.txt"

K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do fetch "$K/$f" "$M/$f"; done
(cd "$M" && shasum -a 256 -c - <<'SUMS'
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  voices-v1.0.bin
SUMS
)

# Piper Hindi voices (optional engine, offline), checked against the hashes of the files used when this was written
mkdir -p "$M/piper"
P=https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN
for v in pratham priyamvada rohan; do
  for ext in onnx onnx.json; do fetch "$P/$v/medium/hi_IN-$v-medium.$ext" "$M/piper/hi_IN-$v-medium.$ext"; done
done
(cd "$M/piper" && shasum -a 256 -c - <<'SUMS'
169964b0871667f6793416d4b35e97357a68ba1ad01df8580c28048989ee7693  hi_IN-pratham-medium.onnx
aa63bcf2cd493b55a450f280e23cf77f03afc9af7015e6e5acd43b652f166c88  hi_IN-priyamvada-medium.onnx
e82106e40596a508ee0fabea75cdcd0386cb2a7df87a26e81aef9b08d79eb592  hi_IN-rohan-medium.onnx
SUMS
)

B="$TOOLS/Blender.app/Contents/MacOS/Blender"
if [ ! -x "$B" ]; then
  work="$(mktemp -d)"; U=https://download.blender.org/release/Blender5.2
  fetch "$U/blender-5.2.5-macos-arm64.dmg" "$work/blender-5.2.5-macos-arm64.dmg"
  fetch "$U/blender-5.2.5.sha256" "$work/sums"
  (cd "$work" && grep macos-arm64.dmg sums | shasum -a 256 -c -)
  hdiutil attach -nobrowse -readonly -mountpoint "$work/mnt" "$work/blender-5.2.5-macos-arm64.dmg" >/dev/null
  cp -R "$work/mnt/Blender.app" "$TOOLS/"; hdiutil detach "$work/mnt" >/dev/null; rm -rf "$work"
fi

export BLENDER_USER_RESOURCES="$TOOLS/blender_user"
if [ ! -d "$BLENDER_USER_RESOURCES/extensions/user_default/mpfb" ]; then
  # MPFB2 2.0.18 (GPL add-on) from Blender's extension site
  S=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
  fetch "https://extensions.blender.org/download/sha256:$S/add-on-mpfb-v2.0.18.zip" "$TOOLS/mpfb.zip"
  echo "$S  $TOOLS/mpfb.zip" | shasum -a 256 -c -
  "$B" --command extension install-file -r user_default -e "$TOOLS/mpfb.zip"; rm "$TOOLS/mpfb.zip"
fi

if [ ! -d "$ROOT/assets/makehuman/skins" ]; then
  # MakeHuman system assets (CC0): skins, hair, clothes, eyes
  fetch https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip "$TOOLS/mh.zip"
  mkdir -p "$ROOT/assets/makehuman"; (cd "$ROOT/assets/makehuman" && unzip -q -o "$TOOLS/mh.zip"); rm "$TOOLS/mh.zip"
fi
echo ready
