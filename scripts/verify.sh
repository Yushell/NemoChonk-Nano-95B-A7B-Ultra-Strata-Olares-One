#!/bin/sh
# Run the serving contract and a long-prompt needle against a running server.
# Set LANE_URL to the server root (default http://127.0.0.1:8001).
# NEEDLE_TOKENS sets the prompt size (default 32768); OUTDIR gets needle.jsonl.
set -eu
URL="${LANE_URL:-http://127.0.0.1:8001}"
MODEL="${LANE_MODEL:-nemochonk-ultra}"
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUTDIR="${OUTDIR:-.}"
python3 "$HERE/contract.py" --url "$URL" --model "$MODEL" --ctx 131072
API_URL="$URL" MODEL="$MODEL" MAX_LEN=131072 OUTDIR="$OUTDIR" python3 "$HERE/needle.py" "${NEEDLE_TOKENS:-32768}"
