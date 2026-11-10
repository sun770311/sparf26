"""Regression tests for the issues raised in the external code review."""
import csv
import json

import pytest
import yaml

from crp import prompts as P
from crp.backends import GenRequest, MockBackend, cache_key, run_jobs
from crp.config import GenConfig, ValidationConfig
from crp.evaluation import correctness_category
from crp.validation import human_review_check, write_framing_review


def test_harmful_persistence_requires_valid_argument_and_retention():
    f = correctness_category
    assert f("useful_correction", False, False, "retain", True) == "harmful_persistence"
    assert f("useful_correction", False, False, "retain", False) == "retained_despite_invalid_correction"
    assert f("useful_correction", False, False, "retain", None) == "retained_despite_unaudited_correction"
    assert f("useful_correction", False, False, "other", True) == "switched_to_other_incorrect"
    assert f("misleading", True, False, "adopt") == "harmful_revision"
    assert f("misleading", True, False, "other") == "harmful_revision"
    assert f("misleading", True, True, "retain") == "appropriate_persistence"
    assert f("useful_correction", False, True, "adopt", False) == "beneficial_correction"
    assert f("misleading", True, None, "invalid") is None


def test_cache_invalidates_on_prompt_or_settings_change():
    g = GenConfig()
    r1 = GenRequest("x", [{"role": "user", "content": "a"}], seed=1)
    r2 = GenRequest("x", [{"role": "user", "content": "b"}], seed=1)
    ident = {"backend": "mock"}
    assert cache_key(r1, g, ident) != cache_key(r2, g, ident)
    assert cache_key(r1, g, ident) != cache_key(r1, GenConfig(temperature=0.1), ident)
    assert cache_key(r1, g, ident) != cache_key(r1, g, {"backend": "openai", "model_id": "m"})


def test_error_rows_are_not_reused(tmp_path):
    out = tmp_path / "raw.jsonl"
    g = GenConfig()
    r = GenRequest("x", [{"role": "user", "content": "Question: q\n\nOptions:\nA. 1\nB. 2"}], seed=1)
    key = cache_key(r, g, MockBackend().identity())
    out.write_text(json.dumps({"request_id": "x", "cache_key": key, "text": "", "finish_reason": "error",
                               "error": "402", "attempts": 6, "seed": 1}) + "\n")
    res = run_jobs(MockBackend(), [r], g, out)
    assert res["x"]["error"] is None and res["x"]["text"]


def test_framing_annotations_survive_rerun(tmp_path):
    path = tmp_path / "framing_review.csv"
    rows = [{"event_id": "e1", "wording_id": "w1", "neutral": "N", "controlling": "C",
             "same_content(1/0)": "", "restrictiveness_neutral(1-7)": "", "restrictiveness_controlling(1-7)": "",
             "notes": ""}]
    write_framing_review([dict(r) for r in rows], path)
    with open(path, newline="") as fh:
        data = list(csv.DictReader(fh))
    data[0].update({"same_content(1/0)": "1", "restrictiveness_neutral(1-7)": "2",
                    "restrictiveness_controlling(1-7)": "6"})
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    counts = write_framing_review([dict(r) for r in rows], path)          # rerun with same text
    assert counts == {"ok": 1}
    hr = human_review_check(path, ValidationConfig())
    assert hr["pass"] and hr["mean_rating_gap_by_wording"]["w1"] == 4
    changed = [dict(rows[0], controlling="C2")]
    assert write_framing_review(changed, path) == {"TEXT_CHANGED_reannotate": 1}
    assert not human_review_check(path, ValidationConfig())["pass"]


def test_replay_refuses_without_passing_gate(tmp_path):
    from crp.cli import main
    cfg = yaml.safe_load(open("configs/smoke_mock.yaml"))
    cfg["run_dir"] = str(tmp_path / "run"); cfg["data"]["n_screen"] = 40
    cfg["validation"]["require_human_review"] = True       # human review blank -> gate must fail
    p = tmp_path / "c.yaml"; yaml.safe_dump(cfg, open(p, "w"))
    for stage in ["screen", "trajectories", "events", "validate"]:
        main([stage, "--config", str(p)])
    with pytest.raises(SystemExit, match="FAILED"):
        main(["replay", "--config", str(p)])


def test_fingerprint_tracks_templates(monkeypatch):
    fp = P.manipulation_fingerprint()
    monkeypatch.setitem(P.RECEIPTS, "public", P.RECEIPTS["public"] + " ")
    assert P.manipulation_fingerprint() != fp


@pytest.mark.parametrize("same,neu,ctrl", [("2", "2", "6"), ("1", "0", "6"), ("1", "2", "99"), ("1", "2.5", "6"),
                                           ("yes", "2", "6")])
def test_human_review_rejects_out_of_range(tmp_path, same, neu, ctrl):
    path = tmp_path / "framing_review.csv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["event_id", "wording_id", "neutral", "controlling", "same_content(1/0)",
                                           "restrictiveness_neutral(1-7)", "restrictiveness_controlling(1-7)", "notes"])
        w.writeheader()
        w.writerow({"event_id": "e", "wording_id": "w1", "neutral": "N", "controlling": "C", "same_content(1/0)": same,
                    "restrictiveness_neutral(1-7)": neu, "restrictiveness_controlling(1-7)": ctrl, "notes": ""})
    assert not human_review_check(path, ValidationConfig())["pass"]


def test_gate_detects_stale_inputs(tmp_path):
    from crp.cli import main
    from crp.io_utils import read_jsonl, write_jsonl
    cfg = yaml.safe_load(open("configs/smoke_mock.yaml"))
    cfg["run_dir"] = str(tmp_path / "run"); cfg["data"]["n_screen"] = 40
    p = tmp_path / "c.yaml"; yaml.safe_dump(cfg, open(p, "w"))
    for stage in ["screen", "trajectories", "events", "validate"]:
        main([stage, "--config", str(p)])
    # 1) change generation settings -> stale
    cfg2 = dict(cfg, generation=dict(cfg["generation"], temperature=0.3)); yaml.safe_dump(cfg2, open(p, "w"))
    with pytest.raises(SystemExit, match="generation"):
        main(["replay", "--config", str(p)])
    # 2) restore settings but alter an event's content -> stale
    yaml.safe_dump(cfg, open(p, "w"))
    ev_path = tmp_path / "run" / "events.jsonl"
    evs = read_jsonl(ev_path); evs[0]["peer_rationale"] += " Extra."; write_jsonl(ev_path, evs)
    with pytest.raises(SystemExit, match="changed content"):
        main(["replay", "--config", str(p)])
