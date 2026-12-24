#!/bin/bash
# nemochonk-serve.sh: starts the NemoChonk Ultra server for nemochonk-serve.service.
#
# Reads the env file: CONFIG (Strata run config JSON), HOST, PORT, EXTRA_ARGS.
# The Control bundle is resolved at every start (the vendor's active.json, then the newest complete folder), so a
# `strata update` needs no edit here. The last line execs the server: systemd's main PID is the server itself, a stop
# reaches it first (KillMode=mixed) and it can tell the engine to finish and save its conversations.
set -u
ENV_FILE="${NEMOCHONK_ENV:-$HOME/.config/nemochonk-serve.env}"
# shellcheck disable=SC1090
source "$ENV_FILE"
COMPONENTS="$HOME/.local/share/strata/components"
# A long-lived server must not inherit an agent shell's pruned scratch dir.
export TMPDIR=/tmp TMP=/tmp TEMP=/tmp

complete() { [[ -n "$1" && -x "$1/python/bin/python3.12" && -f "$1/serve/server.py" ]]; }

control_dir() {
    local cand="${STRATA_CONTROL_DIR:-}" d
    complete "$cand" && { printf '%s\n' "$cand"; return 0; }
    cand=$(python3 -c "
import json
try:
    d = json.load(open('$COMPONENTS/control/active.json')); print(d.get('folder') or d.get('version') or '')
except Exception:
    print('')" 2>/dev/null)
    [[ -n "$cand" ]] && complete "$COMPONENTS/control/$cand" && { printf '%s\n' "$COMPONENTS/control/$cand"; return 0; }
    cand=""
    while read -r d; do complete "$COMPONENTS/control/$d" && cand="$COMPONENTS/control/$d"; done < <(ls "$COMPONENTS/control" | sort -V)
    [[ -n "$cand" ]] && printf '%s\n' "$cand"
}

[[ -f "${CONFIG:-}" ]] || { echo "[nemochonk-serve] run config not found: ${CONFIG:-unset} (set CONFIG in $ENV_FILE)" >&2; exit 78; }
CTL=$(control_dir)
[[ -n "$CTL" ]] || { echo "[nemochonk-serve] no complete Strata Control bundle under $COMPONENTS/control" >&2; exit 78; }

# At boot the user manager can start before the NVIDIA driver answers.
for _ in $(seq 1 60); do nvidia-smi -L >/dev/null 2>&1 && break; sleep 2; done

cd "$CTL" || exit 78
echo "[nemochonk-serve] $(date '+%F %T') control=$(basename "$CTL") config=$CONFIG port=${PORT:-8001}"
# shellcheck disable=SC2086
exec ./python/bin/python3.12 serve/server.py --engine strata --config "$CONFIG" --host "${HOST:-0.0.0.0}" --port "${PORT:-8001}" ${EXTRA_ARGS:-}
