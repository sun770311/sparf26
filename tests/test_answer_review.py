import csv
import json
from pathlib import Path

import pytest

from crp.answer_review import export_existing_reviews, review_fingerprint
from crp.backends import Backend, GenResult, CachedOnlyBackend, GenRequest
from crp.config import Config, ModelConfig, GenConfig
from crp.hotpot import resolve_answers
from crp.validation import gate_inputs
from crp.io_utils import write_jsonl, read_jsonl
from tests.test_hotpot import item


class UncertainJudge(Backend):
    def __init__(self):
        self.calls = 0

    def generate(self, reqs, gen):
        self.calls += len(reqs)
        return [GenResult(r.request_id, json.dumps({"decision": "UNCERTAIN", "reason": "Alias unclear"}), "stop") for r in reqs]


def edit(path, decision, reason="Same country abbreviation"):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)
    rows[0].update(review_decision=decision, review_reason=reason, reviewer="Reviewer")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_review_overrides_cached_judgment_and_preserves_provenance(tmp_path, monkeypatch):
    cfg = Config.from_dict({"run_dir": str(tmp_path), "data": {"name": "hotpotqa"},
        "answer_judge": {"model": {"backend": "mock"}}})
    judge = UncertainJudge()
    monkeypatch.setattr("crp.hotpot.make_backend", lambda mc: judge)
    it = item()
    args = ([it], {it.item_id: ["USA"]}, None, cfg, "screen")
    assert resolve_answers(*args)[it.item_id]["usa"] is None
    before = gate_inputs(cfg, [])["answer_reviews"]
    sheet = tmp_path / "answer_review.csv"
    edit(sheet, "SAME")
    from crp.analysis import analyze
    from crp.validation import run_validation

    with pytest.raises(SystemExit, match="rescore"):
        analyze(cfg)
    with pytest.raises(ValueError, match="upstream scoring"):
        run_validation([], judge, cfg)
    resolved = resolve_answers(*args)
    assert resolved[it.item_id]["usa"] == "united states"
    assert judge.calls == 1  # second pass used cached model response
    audit = read_jsonl(tmp_path / "answer_judgments_screen.jsonl")[0]
    assert audit["decision"] == audit["judge_decision"] == "UNCERTAIN"
    assert audit["effective_decision"] == "SAME" and audit["decision_source"] == "review"
    assert gate_inputs(cfg, [])["answer_reviews"] != before
    write_jsonl(tmp_path / "screened_items.jsonl", [it.to_dict()])
    export_existing_reviews(cfg)
    assert "SAME" in sheet.read_text()
    edit(sheet, "DIFFERENT", "Different country")
    assert resolve_answers(*args)[it.item_id]["usa"] != "united states"
    edit(sheet, "UNCERTAIN", "Cannot establish equivalence")
    assert resolve_answers(*args)[it.item_id]["usa"] is None
    edit(sheet, "SAME", "")
    with pytest.raises(ValueError, match="review_reason"):
        resolve_answers(*args)


def test_override_does_not_transfer_to_changed_context(tmp_path, monkeypatch):
    cfg = Config.from_dict({"run_dir": str(tmp_path), "answer_judge": {"model": {"backend": "mock"}}})
    monkeypatch.setattr("crp.hotpot.make_backend", lambda mc: UncertainJudge())
    it = item()
    resolve_answers([it], {it.item_id: ["USA"]}, None, cfg, "screen")
    edit(tmp_path / "answer_review.csv", "SAME")
    it.question = "Different question with the same ID"
    assert resolve_answers([it], {it.item_id: ["USA"]}, None, cfg, "screen")[it.item_id]["usa"] is None


def test_cache_only_backend_never_generates():
    backend = CachedOnlyBackend(ModelConfig(model_id="fixed", base_url="example"))
    assert backend.identity()["model_id"] == "fixed"
    with pytest.raises(RuntimeError, match="No API calls"):
        backend.generate([GenRequest("missing", [])], GenConfig())
