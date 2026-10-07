"""E6: recipient-modal event selection."""
from collections import Counter

import pytest
import yaml

from crp.cli import main
from crp.events import check_modal
from crp.io_utils import read_json, read_jsonl


def scr(*answers):
    return {"n": 10, "counts": Counter(answers)}


def test_rules():
    s = scr(*"AAAAABBBCD")                                    # A 0.5, B 0.3
    assert check_modal("A", "B", s, "plurality", 0)[0] == []
    assert check_modal("B", "A", s, "plurality", 0)[0] == ["E6_recipient_not_modal"]
    assert check_modal("B", "C", s, "vs_peer", 0)[0] == []    # B beats C even though not modal
    assert check_modal("C", "B", s, "vs_peer", 0)[0] == ["E6_recipient_less_frequent_than_peer"]
    assert check_modal("A", "B", s, "plurality", 0.6)[0] == ["E6_recipient_share_below_min"]
    tie = scr(*"AAAABBBBCD")
    assert check_modal("B", "A", tie, "plurality", 0)[0] == []   # ties count as modal
    assert check_modal("A", "B", None, "plurality", 0)[0] == ["E6_no_screening_data"]
    assert check_modal("A", "B", None, "off", 0) == ([], {})    # disabled rule adds nothing
    info = check_modal("A", "B", s, "plurality", 0)[1]
    assert info["recipient_screen_share"] == 0.5 and info["screen_modal_answers"] == ["A"]
    with pytest.raises(ValueError):
        check_modal("A", "B", s, "majority", 0)


def _run(tmp_path, **events_cfg):
    cfg = yaml.safe_load(open("configs/smoke_mock.yaml"))
    cfg["run_dir"] = str(tmp_path / "run"); cfg["data"]["n_screen"] = 80
    cfg["events"].update(events_cfg)
    p = tmp_path / "c.yaml"; yaml.safe_dump(cfg, open(p, "w"))
    for stage in ["screen", "trajectories", "events"]:
        main([stage, "--config", str(p)])
    return p, tmp_path / "run"


def test_selected_events_satisfy_rule(tmp_path):
    _, rd = _run(tmp_path, recipient_modal_rule="plurality")
    evs = read_jsonl(rd / "events.jsonl")
    assert evs
    for e in evs:
        assert e["recipient_answer"] in e["screen_modal_answers"]
    assert read_json(rd / "events_summary.json")["selection_rule"]["recipient_modal_rule"] == "plurality"


def test_dry_run_leaves_run_untouched(tmp_path):
    p, rd = _run(tmp_path)                                    # rule off, like the pilot
    before = (rd / "events.jsonl").read_bytes(), (rd / "events_audit.csv").read_bytes()
    main(["events", "--config", str(p), "--dry-run"])
    assert ((rd / "events.jsonl").read_bytes(), (rd / "events_audit.csv").read_bytes()) == before
    prev = read_json(rd / "events_preview.json")
    off, vs_peer, plural, strict = (v["n_events"] for v in prev["variants"])
    assert off == len(read_jsonl(rd / "events.jsonl")) and strict <= plural
    assert prev["variants"][0]["already_replayed"] == off     # 'off' reproduces the current selection
