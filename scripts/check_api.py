"""Send one request to the pinned provider. Prints 'Response: OK' or the API error (401 key, 402 credits)."""
import os
from openai import OpenAI

c = OpenAI(base_url="https://openrouter.ai/api/v1",
           api_key=os.environ["OPENROUTER_API_KEY"], timeout=30, max_retries=0)
r = c.chat.completions.create(
    model="meta-llama/llama-3.1-8b-instruct",
    messages=[{"role": "user", "content": "Say OK"}],
    max_tokens=5,
    extra_body={"provider": {"order": ["CoreWeave"], "allow_fallbacks": False}},
)
print("Response:", r.choices[0].message.content)
