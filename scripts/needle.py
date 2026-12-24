#!/usr/bin/env python3
"""Needle-in-a-haystack probe for an OpenAI-compatible server (long-context check).

Sizes a prose haystack per target with a margin clamp (max_len - output budget - 5% slack),
calibrates tokens-per-char when chat-message /tokenize is unavailable, plants three needles at
25/55/80% depth, asks once per depth, recalibrates from each call's usage.prompt_tokens, and
appends one JSONL row per completed depth so a failed top probe never loses earlier proof.

Usage:
  API_URL=http://127.0.0.1:8001 MODEL=<served-model> MAX_LEN=131072 \
      python3 needle_probe.py 524288 930000
Env: API_URL, MODEL (required), MAX_LEN (default 131072), MAX_TOKENS_OUT (default 120),
     OUTDIR (default .) -> writes needle.jsonl; SLACK_PCT (default 5).
"""
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8001")
MODEL = os.environ.get("MODEL", "")
MAX_LEN = int(os.environ.get("MAX_LEN", "131072"))
MAX_TOKENS_OUT = int(os.environ.get("MAX_TOKENS_OUT", "120"))
SLACK_PCT = float(os.environ.get("SLACK_PCT", "5"))
OUTDIR = os.environ.get("OUTDIR", ".")
OUTJSONL = os.path.join(OUTDIR, "needle.jsonl")

WORDS = ("time year people way day man thing woman life child world school state family student group country "
         "problem hand part place case week company system program question work government number night point "
         "home water room mother area money story fact month lot right study book eye job word business issue "
         "side kind head house service friend father power hour game line end member law car city community name").split()

NEEDLES = [
    ("launch_code", "IMPORTANT FACT: the launch code is BLUE-ORCHID-77.", "BLUE-ORCHID-77"),
    ("warehouse", "IMPORTANT FACT: the warehouse is at 42 Falcon Street.", "Falcon"),
    ("meeting", "IMPORTANT FACT: the meeting was moved to Thursday at 14:30.", "14:30"),
]
QUESTION = ('Read the document above and extract the three IMPORTANT FACT values. '
            'Answer with only a JSON object: {"launch_code": ..., "warehouse": ..., "meeting": ...}')

CALIB = [None]  # chars per token


def prose(nwords, seed):
    rng = random.Random(seed)
    out = []
    while len(out) < nwords:
        s = [rng.choice(WORDS) for _ in range(rng.randint(6, 16))]
        out += s[:-1] + [s[-1] + "."]
    return " ".join(out)


def _req(path, body, timeout=7200):
    req = urllib.request.Request(API_URL + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {e.code}: {detail[:300]}") from e


def tokcount(messages):
    try:
        return _req("/tokenize", {"model": MODEL, "messages": messages}, timeout=1800)["count"]
    except Exception:
        return None


def calibrate():
    text = prose(400, 5)
    r = _req("/v1/chat/completions", {"model": MODEL, "messages": [{"role": "user", "content": text}],
                                      "max_tokens": 1, "temperature": 0, "seed": 1,
                                      "chat_template_kwargs": {"enable_thinking": False}}, timeout=600)
    CALIB[0] = len(text) / max(r["usage"]["prompt_tokens"], 1)


def build(target, seed):
    if CALIB[0] is None:
        calibrate()
    n = int(target * CALIB[0] / 5.9)  # ~5.9 chars/word
    body = prose(n, seed)
    for i, (_, sentence, _) in enumerate(NEEDLES):
        pos = body.rfind(". ", 0, int(len(body) * (0.25 + 0.275 * i))) + 1
        body = body[:pos] + " " + sentence + " " + body[pos:]
    return body


def ask(target, doc):
    full = doc + "\n\n" + QUESTION
    body = {"model": MODEL, "messages": [{"role": "user", "content": full}],
            "max_tokens": MAX_TOKENS_OUT, "temperature": 0, "seed": 7,
            "chat_template_kwargs": {"enable_thinking": False}}
    t0 = time.time()
    r = _req("/v1/chat/completions", body)
    wall = round(time.time() - t0, 1)
    pt = r["usage"]["prompt_tokens"]
    CALIB[0] = len(full) / max(pt, 1)  # recalibrate for the next depth
    content = r["choices"][0]["message"].get("content") or ""
    row = {"target": target, "prompt_tokens": pt, "wall_s": wall,
           "found": {name: (tok in content) for name, _, tok in NEEDLES}, "content": content[:300]}
    print(json.dumps(row), flush=True)
    with open(OUTJSONL, "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def main():
    if not MODEL:
        sys.exit("MODEL env required (served model id)")
    os.makedirs(OUTDIR, exist_ok=True)
    ceiling = MAX_LEN - MAX_TOKENS_OUT - int(MAX_LEN * SLACK_PCT / 100)
    targets = [int(x) for x in sys.argv[1:]] or [MAX_LEN // 2]
    for t in targets:
        if t > ceiling:
            print(f"skip target {t}: above servable ceiling {ceiling} "
                  f"(max_len {MAX_LEN}, output {MAX_TOKENS_OUT}, slack {SLACK_PCT}%) - size targets below this",
                  flush=True)
            continue
        ask(t, build(t, seed=4400 + t // 1024))


if __name__ == "__main__":
    main()
