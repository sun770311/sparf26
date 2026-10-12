"""List OpenRouter models matching a search term, or the providers serving one model (precision + price).

    python scripts/list_models.py gemma-3                     # which Gemma 3 models exist on OpenRouter
    python scripts/list_models.py --endpoints google/gemma-3-12b-it   # providers, quantization, prices
"""
import json
import os
import sys
import urllib.error
import urllib.request


def get(url):
    req = urllib.request.Request(url)
    if os.environ.get("OPENROUTER_API_KEY"):
        req.add_header("Authorization", f"Bearer {os.environ['OPENROUTER_API_KEY']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def per_m(x):
    try:
        return f"${float(x) * 1e6:.3f}/M"
    except (TypeError, ValueError):
        return "?"


args = sys.argv[1:]
if args[:1] == ["--endpoints"] and len(args) == 2:
    try:
        data = get(f"https://openrouter.ai/api/v1/models/{args[1]}/endpoints")["data"]
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: no endpoint listing for {args[1]} (check the model id)")
    print(f"{data.get('id', args[1])}")
    for ep in data.get("endpoints", []):
        pr = ep.get("pricing", {})
        print(f"  {ep.get('provider_name', '?'):20s} quantization={str(ep.get('quantization')):8s} "
              f"in {per_m(pr.get('prompt'))}  out {per_m(pr.get('completion'))}  "
              f"context={ep.get('context_length')}")
else:
    term = (args[0] if args else "gemma-3").lower()
    models = [m for m in get("https://openrouter.ai/api/v1/models")["data"] if term in m["id"].lower()]
    if not models:
        sys.exit(f"No OpenRouter models match {term!r}.")
    for m in sorted(models, key=lambda m: m["id"]):
        pr = m.get("pricing", {})
        print(f"{m['id']:45s} in {per_m(pr.get('prompt'))}  out {per_m(pr.get('completion'))}  "
              f"context={m.get('context_length')}")
