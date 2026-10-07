"""Send one request to a pinned provider. Prints the reply or the API error (401 key, 402 credits, 404 no endpoint).

    python scripts/check_api.py                                   # Llama 3.1 8B on CoreWeave (pilot defaults)
    python scripts/check_api.py --model google/gemma-4-31b-it --provider <Provider> --no-reasoning
"""
import argparse
import os

from openai import OpenAI

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="meta-llama/llama-3.1-8b-instruct")
ap.add_argument("--provider", default="CoreWeave")
ap.add_argument("--no-reasoning", action="store_true", help="disable thinking mode (e.g. Gemma 4)")
a = ap.parse_args()

extra = {"provider": {"order": [a.provider], "allow_fallbacks": False}}
if a.no_reasoning:
    extra["reasoning"] = {"enabled": False}
c = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], timeout=60, max_retries=0)
r = c.chat.completions.create(
    model=a.model, max_tokens=60, extra_body=extra,
    messages=[{"role": "user", "content": "Question: What is 2 + 3?\n\nOptions:\nA. 4\nB. 5\n\n"
                                          "Respond in exactly this format:\nReasoning: <one sentence>\nAnswer: <letter>"}])
print("Response:", r.choices[0].message.content)
print("finish_reason:", r.choices[0].finish_reason, "| usage:", r.usage)
