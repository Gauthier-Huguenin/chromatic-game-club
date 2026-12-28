#!/usr/bin/env bash
# Rebuild every GB Studio game from source. Other toolchains are skipped.
#   scripts/build_games.sh setup <dir>   fetch and build the pinned compiler (Linux x64)
#   scripts/build_games.sh build <dir>   compile the games with it
set -euo pipefail

GBS_VERSION=v4.3.2
GBS_COMMIT=ccb891b2670134ba8237416772eea4ed09d34e1e
GBDK_VERSION=4.5.0
GBDK_SHA256=d7857a5f6d135ee4c249043ca26aad9f2ec8ab5d4106d97720d404114f42605c

root=$(cd "$(dirname "$0")/.." && pwd)
mode=$1
gbs=$2

if [ "$mode" = setup ]; then
  git clone --depth 1 --branch "$GBS_VERSION" https://github.com/chrismaltby/gb-studio.git "$gbs"
  cd "$gbs"
  test "$(git rev-parse HEAD)" = "$GBS_COMMIT"
  git submodule update --init --recursive
  export COREPACK_ENABLE_DOWNLOAD_PROMPT=0
  npx -y corepack@0.29 yarn install --immutable
  npx -y corepack@0.29 yarn make:cli
  # GB Studio's own fetch-deps downloads the *latest* GBDK, so pin it here.
  curl -sSfL -o gbdk.tar.gz "https://github.com/gbdk-2020/gbdk-2020/releases/download/$GBDK_VERSION/gbdk-linux64.tar.gz"
  echo "$GBDK_SHA256  gbdk.tar.gz" | sha256sum -c -
  tar -xzf gbdk.tar.gz -C buildTools/linux-x64
  rm gbdk.tar.gz
  exit 0
fi

failed=0
for project in "$root"/games/*/src/project.gbsproj; do
  [ -e "$project" ] || { echo "No GB Studio game to build."; break; }
  game=$(basename "$(dirname "$(dirname "$project")")")
  work=$(mktemp -d)
  cp -R "$(dirname "$project")" "$work/src"
  echo "::group::Build $game"
  if node "$gbs/out/cli/gb-studio-cli.js" make:rom "$work/src/project.gbsproj" "$work/$game.gbc" && [ -s "$work/$game.gbc" ]; then
    echo "::endgroup::"
    echo "$game: built from source"
  else
    echo "::endgroup::"
    echo "$game: BUILD FAILED"
    failed=1
  fi
done
exit $failed
