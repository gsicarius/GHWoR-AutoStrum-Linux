#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/game"
exec ./GHWoRRecomp --ui.debug_hotkeys=true "$@"
