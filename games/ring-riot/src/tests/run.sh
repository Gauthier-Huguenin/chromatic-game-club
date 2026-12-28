#!/bin/sh
set -eu
cd "$(dirname "$0")"
engine=../plugins/ring-riot/engine
out=$(mktemp -d .native.XXXXXX)
trap 'rm -f "$out/rulescheck" "$out/savecheck"; rmdir "$out"' EXIT
compile_test() {
    "${CC:-cc}" -std=c11 -Wall -Wextra -Werror -Wno-unknown-pragmas -I. -I"$engine/include" "$@"
}
compile_test "$engine/src/riot_rules.c" rulescheck.c -o "$out/rulescheck"
"$out/rulescheck"
compile_test savecheck.c -o "$out/savecheck"
"$out/savecheck"
