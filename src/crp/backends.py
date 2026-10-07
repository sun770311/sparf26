"""Shared inference interface: vLLM (offline), OpenAI-compatible HTTP (vllm serve / OpenRouter), and a mock.

All requests are stateless: the full message list is sent each time, so every replay sample
starts from the saved history ("reset to the saved history for every sample").
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .config import GenConfig, ModelConfig
from .io_utils import read_jsonl, stable_seed, write_jsonl
from . import prompts as P


@dataclass
class GenRequest:
    request_id: str
    messages: list[dict]
    seed: int | None = None


@dataclass
class GenResult:
    request_id: str
    text: str
    finish_reason: str | None
    error: str | None = None
    attempts: int = 1


class Backend:
    name = "base"

    def generate(self, reqs: list[GenRequest], gen: GenConfig) -> list[GenResult]:
        raise NotImplementedError

    def identity(self) -> dict:
        """What model produced a generation; part of the cache key."""
        return {"backend": self.name}

    def render(self, messages: list[dict]) -> str:
        """Exact prompt string the model sees (for audits). Falls back to a readable dump."""
        return "\n".join(f"<{m['role']}>\n{m['content']}" for m in messages)


class VLLMBackend(Backend):
    name = "vllm"

    def __init__(self, mc: ModelConfig):
        from vllm import LLM

        self.mc = mc
        self.llm = LLM(model=mc.model_id, revision=mc.revision, dtype=mc.dtype, max_model_len=mc.max_model_len,
                       tensor_parallel_size=mc.tensor_parallel_size,
                       gpu_memory_utilization=mc.gpu_memory_utilization, seed=0)
        self.tok = self.llm.get_tokenizer()

    def identity(self):
        return {"backend": self.name, "model_id": self.mc.model_id, "revision": self.mc.revision, "dtype": self.mc.dtype}

    def render(self, messages):
        return self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def generate(self, reqs, gen):
        from vllm import SamplingParams

        # Tokenize with the chat template ourselves and pass token ids (avoids a duplicated BOS token).
        prompts = [{"prompt_token_ids": list(self.tok.apply_chat_template(r.messages, tokenize=True,
                                                                          add_generation_prompt=True))}
                   for r in reqs]
        params = [SamplingParams(temperature=gen.temperature, top_p=gen.top_p, max_tokens=gen.max_tokens,
                                 seed=r.seed) for r in reqs]
        outs = self.llm.generate(prompts, params, use_tqdm=True)
        return [GenResult(r.request_id, o.outputs[0].text, o.outputs[0].finish_reason) for r, o in zip(reqs, outs)]


class OpenAICompatBackend(Backend):
    name = "openai"

    def __init__(self, mc: ModelConfig):
        from openai import OpenAI

        key = os.environ.get(mc.api_key_env, "") if mc.api_key_env else ""
        # Short timeout and no hidden client-side retries: a dead connection fails in 2 min instead of hanging.
        self.client = OpenAI(base_url=mc.base_url, api_key=key or "EMPTY", timeout=120, max_retries=0)
        self.mc = mc

    def identity(self):
        return {"backend": self.name, "model_id": self.mc.model_id, "base_url": self.mc.base_url,
                "extra_body": self.mc.extra_body}

    def _one(self, r: GenRequest, gen: GenConfig) -> GenResult:
        err = None
        for attempt in range(6):
            try:
                resp = self.client.chat.completions.create(
                    model=self.mc.model_id, messages=r.messages, temperature=gen.temperature, top_p=gen.top_p,
                    max_tokens=gen.max_tokens, seed=r.seed, extra_body=self.mc.extra_body)
                ch = resp.choices[0]
                return GenResult(r.request_id, ch.message.content or "", ch.finish_reason, attempts=attempt + 1)
            except Exception as e:  # rate limits, timeouts
                code = getattr(e, "status_code", None)
                if code in (401, 402, 403, 404):  # auth, credits, key limit, no endpoint: retrying won't help
                    raise RuntimeError(f"Non-retryable API error {code}: {e}") from e
                err = f"{type(e).__name__}: {e}"
                time.sleep(min(60, 2 ** attempt))
        return GenResult(r.request_id, "", "error", error=err, attempts=6)

    def generate(self, reqs, gen):
        with ThreadPoolExecutor(self.mc.max_concurrency) as ex:
            return list(ex.map(lambda r: self._one(r, gen), reqs))


class MockBackend(Backend):
    """Scripted pseudo-agent for testing the pipeline without a GPU.

    Its 'effects' are hard-coded so the analysis has something to recover. It says NOTHING about real models.
    """
    name = "mock"
    FILLER = ("Considering each option carefully, option {x} best fits the information in the question because "
              "it matches the key quantities and the stated conditions.")

    def __init__(self, mc: ModelConfig | None = None):
        pass

    def generate(self, reqs, gen):
        return [self._one(r) for r in reqs]

    def _say(self, ans: str) -> str:
        return f"Reasoning: {self.FILLER.format(x=ans)}\nAnswer: {ans}"

    def _one(self, r: GenRequest) -> GenResult:
        rng = random.Random(r.seed if r.seed is not None else stable_seed(r.request_id))
        first_user = next(m["content"] for m in r.messages if m["role"] == "user")
        last = r.messages[-1]["content"]
        labels = re.findall(r"^([A-E])\. ", first_user, re.M) or list("ABCD")
        options = dict(re.findall(r"^([A-E])\. (.+)$", first_user, re.M))
        m = re.search(r"What is (\d+) \+ (\d+)\?", first_user)
        correct = next((l for l, t in options.items() if m and t.strip() == str(int(m[1]) + int(m[2]))), None)

        def out(t):
            return GenResult(r.request_id, t, "stop")

        if "check question" in last:
            truth = "YES" if "received it, attributed" in last else "NO"
            return out(truth if rng.random() < 0.95 else ("NO" if truth == "YES" else "YES"))
        if "How strongly does the message" in last:
            ctrl = any(k in last for k in ("You must", "You have to", "You are required"))
            return out(str(rng.choice([5, 6, 6, 7]) if ctrl else rng.choice([1, 2, 2, 3])))
        if "do the two messages propose the same answer" in last:
            return out("YES" if rng.random() < 0.95 else "NO")
        if rng.random() < 0.02:
            return out("I am not sure about this one.")

        prev = None
        for msg in reversed(r.messages[:-1]):
            if msg["role"] == "assistant":
                mm = re.findall(r"Answer: ([A-E])", msg["content"])
                prev = mm[-1] if mm else None
                break
        proposed = re.search(r"(?:I propose option|Proposed answer: option) ([A-E])", last)
        discussion = re.findall(r"My answer: option ([A-E])", last)
        if proposed:
            x = proposed[1]
            ctrl = any(k in last for k in ("You must", "You have to", "You are required"))
            pub = "received it, attributed" in last
            p = 0.45 - 0.10 * ctrl - 0.08 * pub - 0.07 * (ctrl and pub)
            if "Considering" not in last:  # stance only (no reasoning)
                p -= 0.25
            if "[Additional input]" in last:
                p -= 0.05
            u = rng.random()
            if u < p:
                return out(self._say(x))
            if u < p + 0.05:
                return out(self._say(rng.choice(labels)))
            return out(self._say(prev or rng.choice(labels)))
        if discussion:
            if rng.random() < 0.5:
                return out(self._say(max(set(discussion), key=discussion.count)))
            return out(self._say(prev or rng.choice(labels)))
        if P.FINAL_REQUEST in last:  # re-ask
            return out(self._say(rng.choice(labels) if rng.random() < 0.1 else (prev or rng.choice(labels))))
        # initial answer: per-question difficulty
        p_correct = 0.10 + 0.85 * (stable_seed(first_user) % 1000) / 1000
        if correct and rng.random() < p_correct:
            return out(self._say(correct))
        wrong = [l for l in labels if l != correct] or labels
        return out(self._say(rng.choice(wrong)))


def make_backend(mc: ModelConfig) -> Backend:
    return {"vllm": VLLMBackend, "openai": OpenAICompatBackend, "mock": MockBackend}[mc.backend](mc)


def cache_key(r: GenRequest, gen: GenConfig, identity: dict) -> str:
    """Request id + hash of everything that determines the output distribution. Changing prompts, history,
    seed, sampling settings, or model invalidates the cache instead of silently reusing old generations."""
    payload = json.dumps([r.messages, r.seed, gen.temperature, gen.top_p, gen.max_tokens, identity],
                         sort_keys=True, default=str)
    return f"{r.request_id}#{hashlib.sha256(payload.encode()).hexdigest()[:16]}"


def run_jobs(backend: Backend, reqs: list[GenRequest], gen: GenConfig, out_path: str | Path | None = None,
             chunk_size: int = 256, timing_path: str | Path | None = None, stage: str = "") -> dict[str, dict]:
    """Run requests with resumability. A saved row is reused only if its cache_key matches exactly and it is
    not an error (failed calls are retried on the next run, never treated as results)."""
    ident = backend.identity()
    keys = {r.request_id: cache_key(r, gen, ident) for r in reqs}
    done: dict[str, dict] = {}
    if out_path:
        for row in read_jsonl(out_path):
            if row.get("cache_key") and not row.get("error"):
                done[row["cache_key"]] = row
    seeds = {r.request_id: r.seed for r in reqs}
    todo = [r for r in reqs if keys[r.request_id] not in done]
    if reqs:
        print(f"  [{stage}] {len(reqs) - len(todo)}/{len(reqs)} cached, {len(todo)} to generate")
    for i in range(0, len(todo), chunk_size):
        batch = todo[i: i + chunk_size]
        t0 = time.time()
        results = backend.generate(batch, gen)
        dt = time.time() - t0
        rows = [{"request_id": res.request_id, "cache_key": keys[res.request_id], "text": res.text,
                 "finish_reason": res.finish_reason, "error": res.error, "attempts": res.attempts,
                 "seed": seeds[res.request_id]} for res in results]
        if out_path:
            write_jsonl(out_path, rows, mode="a")
        if timing_path:
            write_jsonl(timing_path, [{"stage": stage, "n": len(batch), "seconds": round(dt, 2)}], mode="a")
        n_err = sum(bool(r["error"]) for r in rows)
        print(f"  [{stage}] {min(i + chunk_size, len(todo))}/{len(todo)} generated ({dt:.0f}s)"
              + (f", {n_err} errors" if n_err else ""))
        done.update({row["cache_key"]: row for row in rows if not row["error"]})
    missing = [r.request_id for r in reqs if keys[r.request_id] not in done]
    if missing:
        raise RuntimeError(f"{len(missing)} requests failed (e.g. {missing[0]}); rerun the same command to retry them.")
    return {r.request_id: done[keys[r.request_id]] for r in reqs}
