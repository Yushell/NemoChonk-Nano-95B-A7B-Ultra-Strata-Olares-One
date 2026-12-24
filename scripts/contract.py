#!/usr/bin/env python3
"""Contract checks for a live OpenAI-compatible Strata lane.

Usage:
  python3 contract.py --url http://127.0.0.1:8001
  python3 contract.py --url http://127.0.0.1:8001 --model <id> --ctx 131072

The model id is read from /v1/models when --model is omitted.

Runs, in order: served id, served context, prefill/decode rate on a ~3K-token prompt,
one chat generation, one forced tool call, one vision OCR read of a rendered text image.
Prints 'CHECK <name> PASS|FAIL <detail>' per check plus a SUMMARY line; exits 1 on any
failure. Skip legs with --no-tools / --no-vision.

Notes: the vision leg needs Pillow and a vision-capable model. The tool leg sends
chat_template_kwargs enable_thinking=false; the chat leg forwards --effort when given.
"""
import argparse
import base64
import io
import json
import sys
import time
import urllib.request


def build(args):
    def post(path, payload, timeout=300):
        req = urllib.request.Request(
            args.url + path,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())

    def get(path, timeout=30):
        with urllib.request.urlopen(args.url + path, timeout=timeout) as r:
            body = r.read()
        try:
            return json.loads(body)
        except Exception:
            return body.decode(errors="replace")

    return post, get


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8001")
    ap.add_argument("--model", default="", help="served id expected from /v1/models (default: the served id)")
    ap.add_argument("--ctx", type=int, help="expected n_ctx (optional)")
    ap.add_argument("--effort", help="reasoning_effort for the chat leg (optional)")
    ap.add_argument("--vision-text", default="BLUE-FALCON-42")
    ap.add_argument("--no-tools", action="store_true")
    ap.add_argument("--no-vision", action="store_true")
    args = ap.parse_args()
    post, get = build(args)
    fails = []

    def check(name, ok, detail=""):
        print(f"CHECK {name} {'PASS' if ok else 'FAIL'} {detail}")
        if not ok:
            fails.append(name)

    # 1. served id
    try:
        m = get("/v1/models")
        ids = [d.get("id") for d in m.get("data", [])]
        ctx = (m.get("data") or [{}])[0].get("meta", {}).get("n_ctx")
        if not args.model and ids:
            args.model = ids[0]
        check("served_id", args.model in ids, f"ids={ids} n_ctx={ctx} model={args.model}")
    except Exception as e:
        check("served_id", False, repr(e))

    # 2. served context
    if args.ctx:
        try:
            p = get("/props")
            n_ctx = p.get("default_generation_settings", {}).get("n_ctx") or p.get("n_ctx")
            check("props_ctx", str(n_ctx) == str(args.ctx), f"n_ctx={n_ctx} want={args.ctx}")
        except Exception as e:
            check("props_ctx", False, repr(e))

    # 3. prefill + decode rate on a ~3K-token prompt
    try:
        filler = "The quick brown fox jumps over the lazy dog. " * 360
        prompt = "Summarise the following text in one sentence.\n\n" + filler
        t0 = time.time()
        try:
            r = post("/completion", {"prompt": prompt, "n_predict": 128,
                                     "temperature": 0.0, "cache_prompt": False})
        except Exception as e:
            # Strata and other OpenAI-only servers do not expose llama.cpp's
            # legacy /completion route (404); use chat-completions timings.
            if "404" not in str(e):
                raise
            r = post("/v1/chat/completions", {
                "model": args.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 128, "temperature": 0.0})
        wall = time.time() - t0
        t = r.get("timings", {})
        check("prefill_decode", t.get("prompt_per_second", 0) > 100,
              f"prompt_n={t.get('prompt_n')} prefill={t.get('prompt_per_second'):.1f} t/s "
              f"decode={t.get('predicted_per_second'):.1f} t/s wall={wall:.1f}s")
    except Exception as e:
        check("prefill_decode", False, repr(e))

    # 4. plain chat generation
    try:
        payload = {"model": args.model,
                   "messages": [{"role": "user", "content": "Reply with the single word READY."}],
                   "max_tokens": 400, "temperature": 0.0}
        if args.effort:
            payload["chat_template_kwargs"] = {"reasoning_effort": args.effort}
        r = post("/v1/chat/completions", payload)
        msg = r["choices"][0]["message"]
        content = (msg.get("content") or "").strip()
        reasoning = (msg.get("reasoning_content") or "")[:60]
        check("chat_generation", "READY" in content.upper(),
              f"content={content[:60]!r} reasoning={reasoning!r}")
    except Exception as e:
        check("chat_generation", False, repr(e))

    # 5. tool call
    if not args.no_tools:
        try:
            tools = [{"type": "function", "function": {
                "name": "get_weather",
                "description": "Get the current weather for a city",
                "parameters": {"type": "object",
                               "properties": {"city": {"type": "string"}},
                               "required": ["city"]}}}]
            r = post("/v1/chat/completions", {
                "model": args.model,
                "messages": [{"role": "user",
                              "content": "What is the weather in Paris? Use the tool."}],
                "tools": tools, "max_tokens": 400, "temperature": 0.0,
                "chat_template_kwargs": {"enable_thinking": False}})
            calls = r["choices"][0]["message"].get("tool_calls") or []
            ok = bool(calls) and calls[0].get("function", {}).get("name") == "get_weather"
            check("tool_call", ok, f"calls={json.dumps(calls)[:160]}")
        except Exception as e:
            check("tool_call", False, repr(e))

    # 6. vision OCR of a rendered text image
    if not args.no_vision:
        try:
            from PIL import Image, ImageDraw, ImageFont
            img = Image.new("RGB", (640, 240), "white")
            d = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
            except Exception:
                font = ImageFont.load_default()
            d.text((30, 80), args.vision_text, fill="black", font=font)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode()
            r = post("/v1/chat/completions", {
                "model": args.model,
                "messages": [{"role": "user", "content": [
                    {"type": "text",
                     "text": "Read the exact text in this image. Reply with only that text."},
                    {"type": "image_url",
                     "image_url": {"url": "data:image/png;base64," + b64}}]}],
                "max_tokens": 128, "temperature": 0.0,
                "chat_template_kwargs": {"enable_thinking": False}})
            content = r["choices"][0]["message"].get("content") or ""
            want = args.vision_text.upper().replace(" ", "").replace("-", "")
            got = content.upper().replace(" ", "").replace("-", "")
            check("vision_ocr", want in got, f"content={content.strip()[:80]!r}")
        except Exception as e:
            check("vision_ocr", False, repr(e))

    print("SUMMARY", "ALL_PASS" if not fails else "FAILED:" + ",".join(fails))
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
