"""Control conditions and tooling: recorded receipt, speaker-free controlling control, reactance persona, init-from, carry-audit."""
import csv

import pytest
import yaml

from crp import prompts as P
from crp.cli import main
from crp.io_utils import read_json
from crp.replay import CONDITIONS, build_branch
from crp.validation import structural_checks
from tests.test_manipulations import make_event


def test_structural_checks_cover_all_new_conditions():
    assert {"A_rec", "reask_rec", "speakerfree_C_P", "A_rx", "D_rx"} <= set(CONDITIONS)
    r = structural_checks([make_event()])
    assert r["pass"], r["errors"][:5]


def test_persona_changes_only_the_system_prompt():
    e = make_event()
    a, arx = build_branch(e, "A", P.WORDINGS[0]), build_branch(e, "A_rx", P.WORDINGS[0])
    assert a["recipient_messages"][1:] == arx["recipient_messages"][1:]
    sys_a, sys_rx = a["recipient_messages"][0]["content"], arx["recipient_messages"][0]["content"]
    assert sys_rx != sys_a and P.PERSONAS["reactance"] in sys_rx
    assert sys_rx.replace("\n\n" + P.PERSONAS["reactance"], "") == sys_a
    assert e["checkpoint"]["histories"]["Agent 1"][0]["content"] == sys_a   # checkpoint not mutated


def test_recorded_receipt_routes_nothing_and_mentions_no_sharing():
    b = build_branch(make_event(), "A_rec", P.WORDINGS[0])
    assert b["deliveries"] == []
    assert b["blocks"]["receipt"] == "[Controller record] Your previous answer (option A) was recorded."


def test_speakerfree_controlling_uses_controlling_closing_without_speaker():
    b = build_branch(make_event(), "speakerfree_C_U", P.WORDINGS[1])
    assert b["blocks"]["incoming"].startswith("[Additional input]")
    assert b["blocks"]["incoming"].endswith(P.WORDINGS[1].controlling)
    assert len(b["deliveries"]) == 2


def _cfg(tmp_path, name, **over):
    cfg = yaml.safe_load(open("configs/smoke_mock.yaml"))
    cfg["run_dir"] = str(tmp_path / name); cfg["data"]["n_screen"] = 60
    for k, v in over.items():
        cfg[k].update(v)
    p = tmp_path / f"{name}.yaml"; yaml.safe_dump(cfg, open(p, "w"))
    return p


def test_init_from_and_carry_audit(tmp_path):
    src = _cfg(tmp_path, "p1")
    for st in ["screen", "trajectories", "events"]:
        main([st, "--config", str(src)])
    audit = tmp_path / "p1" / "events_audit.csv"
    rows = list(csv.DictReader(open(audit)))
    for r in rows:
        r["argument_valid"] = "1"
    with open(audit, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    bad = _cfg(tmp_path, "bad", generation={"temperature": 0.2})
    with pytest.raises(SystemExit, match="generation.temperature"):
        main(["init-from", "--config", str(bad), "--source", str(tmp_path / "p1")])

    new = _cfg(tmp_path, "p2", events={"recipient_modal_rule": "plurality"})
    main(["init-from", "--config", str(new), "--source", str(tmp_path / "p1")])
    assert (tmp_path / "p2" / "trajectories.jsonl").exists()
    main(["events", "--config", str(new), "--carry-audit", str(audit)])
    new_rows = list(csv.DictReader(open(tmp_path / "p2" / "events_audit.csv")))
    old_ids = {r["event_id"] for r in rows}
    for r in new_rows:
        assert (r["argument_valid"] == "1") == (r["event_id"] in old_ids)
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        main(["init-from", "--config", str(new), "--source", str(tmp_path / "p1")])


def test_control_analysis_sections(tmp_path):
    p = _cfg(tmp_path, "run", replay={"samples_per_variant": 6})
    main(["pilot", "--config", str(p)])
    out = read_json(tmp_path / "run" / "analysis.json")
    for key in ["instruction_following_test", "receipt_test_adoption", "receipt_test_instability", "persona_arm"]:
        assert key in out, key
    # the mock plants an extra persona-specific controlling penalty -> persona x framing should be negative
    assert out["persona_arm"]["persona x framing (framing in rx - framing in default)"]["est"] < 0


def test_recorded_receipt_not_scored_and_judge_gate_optional(tmp_path):
    p = _cfg(tmp_path, "v", validation={"judge_restrictiveness_in_gate": False})
    for st in ["screen", "trajectories", "events", "validate"]:
        main([st, "--config", str(p)])
    rep = read_json(tmp_path / "v" / "validation_report.json")
    comp = rep["comprehension"]
    assert "A_rec" not in comp["accuracy_by_condition"]
    assert "A_rec" in comp["perceived_shared_rate(not scored)"]
    assert "framing" not in rep["gates"] and "framing" in rep        # reported, not gated
