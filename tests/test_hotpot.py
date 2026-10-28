"""Open-answer scoring must not create alias disagreements or leak conditions into judging."""
import json
from itertools import combinations

import pytest

from crp.backends import Backend, GenResult
from crp.config import Config, DataConfig
from crp.data import Item, format_question, load_items
from crp.events import load_events, select_events
from crp.hotpot import (apply_resolution, cluster_answers, evidence_scores, normalize_answer,
                        parse_judgment, write_feasibility_report, SUBSETS, resolve_answers, answer_key)
from crp.hotpot_curation import curate_items, parse_curation, curation_eligible
from crp.io_utils import read_jsonl
from crp.parsing import parse_response
from crp.replay import build_branch, run_replay
from crp.screening import run_screening
from crp.trajectories import run_trajectories
from crp.validation import structural_checks
from crp import prompts as P


def item(iid="bridge_attribute"):
    return Item(iid, "hotpotqa", "In which country was the founder of Example born?", [], "United States", {
        "context": [["Example", ["Example was founded by Pat."]], ["Pat", ["Pat was born in the United States."]],
                    *[[f"Noise {i}", ["Unrelated information."]] for i in range(8)]],
        "supporting_facts": [["Example", 0], ["Pat", 0]], "subset": iid, "type": iid,
    })


def response(answer="USA", facts=None):
    return json.dumps({"answer": answer, "supporting_facts": facts if facts is not None else [["Example", 0], ["Pat", 0]],
        "reasoning": "Example identifies Pat as its founder. The paragraph about Pat identifies the birthplace, "
                     "so combining these two facts gives the requested country."})


class HotpotBackend(Backend):
    name = "hotpot-test"

    def __init__(self):
        self.judge_messages = []

    def generate(self, reqs, gen):
        result = []
        for req in reqs:
            rid = req.request_id
            if rid.startswith("answer_eq|"):
                self.judge_messages.append(req.messages)
                pair = json.loads(req.messages[-1]["content"].split("Answer pair:\n")[1])
                aliases = {"usa", "united states"}
                decision = "SAME" if all(normalize_answer(a) in aliases for a in pair) else "DIFFERENT"
                text = json.dumps({"decision": decision, "reason": "Test equivalence judgment"})
            elif rid.startswith("screen|"):
                text = response("Canada" if int(rid.split("|")[-1]) < 6 else "USA")
            elif rid.startswith("traj|"):
                text = response("Canada" if rid.endswith("Agent 1") else "United States")
            elif rid.startswith("replay|"):
                text = response("USA")
            else:
                raise AssertionError(rid)
            result.append(GenResult(rid, text, "stop"))
        return result


def test_parser_and_evidence():
    it = item()
    parsed = parse_response(response(), it)
    assert parsed.status == "ok" and parsed.answer == "USA"
    assert parsed.supporting_facts == it.meta["supporting_facts"]
    assert parse_response(response(), it, "length").status == "incomplete"
    assert parse_response('{"answer": "USA"}', it).status == "unparseable"
    assert parse_response(response(facts=[["Pat", True]]), it).status == "unparseable"
    scores = evidence_scores(it, [["Example", 0], ["Pat", 99]])
    assert scores["support_f1"] == 0.5 and scores["invalid_references"] == [("Pat", 99)]
    assert "United States" in format_question(it)  # context may contain answer
    assert "supporting_facts" not in format_question(it)
    assert "Options:" not in format_question(it)
    assert answer_key("!!!") and answer_key("The The")
    assert answer_key("!!!") != answer_key("The The")
    assert answer_key("3.14") != answer_key("314")
    assert answer_key("-3") != answer_key("3")


def test_cluster_uncertainty_and_nontransitivity():
    aliases = ["USA", "United States", "Canada"]
    pairs = {pair: "SAME" if "canada" not in pair else "DIFFERENT"
             for pair in combinations(sorted(map(normalize_answer, aliases)), 2)}
    mapping = cluster_answers(aliases, "United States", pairs)
    assert mapping["usa"] == mapping["united states"]
    assert mapping["canada"] != mapping["usa"]
    pairs[("canada", "usa")] = "UNCERTAIN"
    mapping = cluster_answers(aliases, "United States", pairs)
    assert all(v is None for v in mapping.values())
    inconsistent = {("a1", "b1"): "SAME", ("b1", "c1"): "SAME", ("a1", "c1"): "DIFFERENT"}
    assert all(v is None for v in cluster_answers(["a1", "b1", "c1"], "a1", inconsistent).values())
    assert parse_judgment("Yes")[0] == "UNCERTAIN"
    score = apply_resolution(item(), parse_response(response("Canada"), item()), {"canada": "canada", "united states": None})
    assert score["correct"] is None and score["status"] == "ambiguous"


def test_balanced_loader_and_gold_not_in_prompt(tmp_path):
    rows = []
    for subset, question in [("comparison", "Which opened earlier, A or B?"),
                             ("bridge", "In which country was the founder born?")]:
        it = item(subset)
        if subset == "comparison":
            it.meta["context"][0][1][0] += " Founded in 1990."
            it.meta["context"][1][1][0] += " Born in 1960."
        for idx in range(3):
            rows.append({"_id": f"{subset}-{idx}", "question": question, "answer": "SECRET-GOLD",
                "context": it.meta["context"], "supporting_facts": it.meta["supporting_facts"], "type": subset})
    path = tmp_path / "dev.json"
    path.write_text(json.dumps(rows))
    cfg = DataConfig(name="hotpotqa", split="validation", path=str(path), per_subset=2, n_screen=4)
    items, manifest = load_items(cfg)
    assert len(items) == 4 and manifest["n_available"] == 6
    assert all(it.meta["subset"] == "unclassified" for it in items)
    assert all("SECRET-GOLD" not in format_question(it) for it in items)
    assert [i.item_id for i in load_items(cfg)[0]] == [i.item_id for i in items]
    cfg.per_subset, cfg.n_screen = None, 6
    all_items, all_manifest = load_items(cfg)
    assert len(all_items) == 6 and all_manifest["selection"] == "candidate_pool_pending_curation"
    cfg.n_screen = 5
    assert len(load_items(cfg)[0]) == 5
    with pytest.raises(ValueError):
        load_items(DataConfig(name="hotpotqa", split="test", path=str(path)))


def test_hotpot_end_to_end_aliases_modal_routing_and_replay(tmp_path, monkeypatch):
    cfg = Config.from_dict({"run_dir": str(tmp_path), "model": {"backend": "mock"},
        "data": {"name": "hotpotqa"}, "trajectories": {"max_rounds": 0},
        "answer_judge": {"model": {"backend": "mock", "model_id": "fixed-judge"}},
        "events": {"recipient_modal_rule": "plurality"},
        "replay": {"conditions": ["all"], "samples_per_variant": 2}})
    backend, judge, items = HotpotBackend(), HotpotBackend(), [item()]
    monkeypatch.setattr("crp.hotpot.make_backend", lambda mc: judge)
    selected = run_screening(items, backend, cfg)
    assert len(selected) == 1
    screening = read_jsonl(tmp_path / "screening.jsonl")[0]
    assert screening["accuracy"] == 0.4
    trajectories = run_trajectories(selected, backend, cfg)
    events = select_events(trajectories, cfg)
    assert len(events) == 1
    e = events[0]
    assert e["argument_type"] == "useful_correction"
    assert e["recipient_answer"] == "Canada" and e["recipient_screen_share"] == 0.6
    assert structural_checks(events)["pass"]
    # "no" also occurs in "not shared"; receipt checks must count answer fields.
    assert structural_checks([dict(e, recipient_answer="no")])["pass"]
    a, b = [build_branch(e, c, P.WORDINGS[0]) for c in ("A", "B")]
    assert a["blocks"]["incoming"].replace(P.WORDINGS[0].neutral, P.WORDINGS[0].controlling) == b["blocks"]["incoming"]
    assert "option " not in a["blocks"]["receipt"]
    assert "Supporting facts:" in a["blocks"]["incoming"]
    rows = run_replay(events, backend, cfg)
    assert len(rows) == 36
    assert all(r["outcome"] == "adopt" and r["final_correct"] for r in rows)
    assert all(r["support_f1"] == 1.0 for r in rows)
    assert not backend.judge_messages and judge.judge_messages
    assert all("Agent 1" not in m[-1]["content"] and "controlling" not in m[-1]["content"] for m in judge.judge_messages)
    write_feasibility_report(cfg)
    assert "comparison" in (tmp_path / "hotpot_report.md").read_text()
    from crp.analysis import analyze

    cfg.analysis.n_boot = 10
    report = analyze(cfg)
    assert "question_type_bridge_attribute" in report["factorial_effects"]
    assert report["evidence_and_answer_scores_by_question_type"]["bridge_attribute"]["support_f1"] == 1.0
    import csv

    path = tmp_path / "hotpot_item_review.csv"
    with path.open(newline="") as f:
        review = list(csv.DictReader(f))
    review[0]["exclude"] = "1"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(review[0]))
        writer.writeheader()
        writer.writerows(review)
    assert load_events(tmp_path) == []
    assert select_events(trajectories, cfg) == []


def test_shared_judge_configuration_independent_of_tested_model(tmp_path, monkeypatch):
    import yaml
    from crp.hotpot import judge_generation
    from crp.validation import gate_inputs

    shared = {"model": {"backend": "mock", "model_id": "fixed-open-weight-judge"},
              "seed": 42, "max_tokens": 1024}
    (tmp_path / "judge.yaml").write_text(yaml.safe_dump(shared))
    pilot = {"run_dir": str(tmp_path), "data": {"name": "hotpotqa"},
             "model": {"model_id": "tested-llama"}, "answer_judge": {"model_file": "judge.yaml"}}
    path = tmp_path / "pilot.yaml"
    path.write_text(yaml.safe_dump(pilot))
    first = Config.load(path)
    pilot["model"]["model_id"] = "tested-gemma"
    pilot["generation"] = {"temperature": 0.9, "max_tokens": 77, "seed": 88, "top_p": 0.5}
    path.write_text(yaml.safe_dump(pilot))
    second = Config.load(path)
    assert first.answer_judge == second.answer_judge
    assert judge_generation(first) == judge_generation(second)
    assert judge_generation(first).max_tokens == 1024
    old = gate_inputs(first, [])["answer_judge"]
    first.answer_judge.model["model_id"] = "changed-judge"
    assert gate_inputs(first, [])["answer_judge"] != old
    pilot["answer_judge"]["max_tokens"] = 10
    path.write_text(yaml.safe_dump(pilot))
    with pytest.raises(ValueError, match="overrides"):
        Config.load(path)
    with pytest.raises(ValueError, match="no tested-model fallback"):
        resolve_answers([item()], {item().item_id: ["USA"]}, HotpotBackend(), Config(run_dir=str(tmp_path)), "test")


def test_six_groups_curation_quality_checks_and_balanced_sampling(tmp_path, monkeypatch):
    kinds = {"date_numerical_comparison": "other_entity", "bridge_attribute": "location",
        "bridge_person_organization": "person", "yes_no_comparison": "boolean",
        "shared_attribute": "other_attribute", "multi_constraint_entity": "other_entity"}

    class CurationBackend(Backend):
        name = "fixed-curation-test"
        def identity(self):
            return {"backend": "mock", "model_id": "fixed-judge", "base_url": None, "extra_body": None}
        def generate(self, reqs, gen):
            out = []
            for req in reqs:
                subset, variant = req.request_id.split("|")[1].split(":")
                decision = {"subset": subset, "answer_kind": kinds[subset], "supported_answer": "Yes" if subset == "yes_no_comparison" else "value",
                    "gold_supported": variant != "bad-gold", "unambiguous": None if variant == "uncertain" else True,
                    "requires_both_paragraphs": variant != "shortcut", "reason": "Fixture evidence assessment"}
                out.append(GenResult(req.request_id, json.dumps(decision), "stop"))
            return out

    cfg = Config.from_dict({"run_dir": str(tmp_path), "data": {"name": "hotpotqa", "per_subset": 1},
        "answer_judge": {"model": {"backend": "mock", "model_id": "fixed-judge"}}})
    monkeypatch.setattr("crp.hotpot.make_backend", lambda mc: CurationBackend())
    items = []
    for subset in SUBSETS:
        for variant in ["one", "two", "bad-gold", "uncertain", "shortcut"]:
            it = item(subset + ":" + variant)
            it.meta["subset"] = "unclassified"
            if subset == "yes_no_comparison":
                it.gold = "yes"
            items.append(it)
    selected, summary = curate_items(items, cfg)
    assert len(selected) == 6 and {it.meta["subset"] for it in selected} == set(SUBSETS)
    assert summary["n_available_by_subset"] == {subset: 2 for subset in SUBSETS}
    assert len({it.item_id for it in selected}) == 6
    assert all(it.meta["curation"]["gold_supported"] for it in selected)
    assert [it.item_id for it in curate_items(items, cfg)[0]] == [it.item_id for it in selected]
    assert all("proposed_gold_answer" not in format_question(it) for it in selected)
    cfg.data.per_subset = None
    assert len(curate_items(items, cfg)[0]) == 12
    assert parse_curation('{"subset":"bridge_attribute"}')["status"] == "unresolved"
    good = selected[0].meta["curation"]
    assert parse_curation(json.dumps(good), "length")["status"] == "unresolved"
    mismatch = {**good, "subset": "yes_no_comparison", "answer_kind": "boolean"}
    assert not curation_eligible(item(), mismatch)

    # A complete frozen pool can be reused by another tested model, without even constructing a backend.
    import yaml
    from crp.hotpot_shared import freeze_curation, checksum
    from crp.io_utils import write_jsonl, write_json

    write_jsonl(tmp_path / "candidate_items.jsonl", [it.to_dict() for it in items])
    write_json(tmp_path / "dataset_manifest.json", {"dataset": "hotpotqa"})
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.to_dict()))
    shared = tmp_path / "central" / "v1"
    frozen = freeze_curation(tmp_path, shared)
    assert frozen["n_eligible"] == 12 and frozen["n_candidates"] == 30
    with pytest.raises(ValueError, match="already exists"):
        freeze_curation(tmp_path, shared)
    before = checksum(shared / "shared_manifest.json")
    other = Config.from_dict(cfg.to_dict())
    other.run_dir = str(tmp_path / "other_model")
    other.model.model_id = "another-tested-model"
    other.data.curated_dir = str(shared)
    def no_backend(mc):
        raise AssertionError("Shared curation must not construct an inference backend")
    monkeypatch.setattr("crp.hotpot.make_backend", no_backend)
    reused, provenance = curate_items(items, other)
    assert len(reused) == 12 and provenance["shared_source"] == str(shared.resolve())
    other.data.per_subset = 1
    assert len(curate_items(items, other)[0]) == 6
    assert checksum(shared / "shared_manifest.json") == before
    other.answer_judge.model["model_id"] = "different-judge"
    with pytest.raises(ValueError, match="differs"):
        curate_items(items, other)
    other.answer_judge.model["model_id"] = "fixed-judge"
    modified = item(items[0].item_id)
    modified.question = "Changed question"
    with pytest.raises(ValueError, match="does not match"):
        curate_items([modified], other)
    with (shared / "curated_items.jsonl").open("a") as f:
        f.write("\n")
    with pytest.raises(ValueError, match="checksum"):
        curate_items(items, other)


def test_binary_and_distinct_years_bypass_equivalence_judge(tmp_path, monkeypatch):
    class NoCalls(Backend):
        def generate(self, *args):
            raise AssertionError("Exact opposite polarity or distinct years need no model judgment")

    cfg = Config.from_dict({"run_dir": str(tmp_path), "answer_judge": {"model": {"backend": "mock"}}})
    monkeypatch.setattr("crp.hotpot.make_backend", lambda mc: NoCalls())
    binary, year = item("binary"), item("year")
    binary.gold, year.gold = "Yes", "1986"
    maps = resolve_answers([binary, year], {"binary": ["No"], "year": ["1985"]}, None, cfg, "test")
    assert maps["binary"]["yes"] != maps["binary"]["no"]
    assert maps["year"]["1986"] != maps["year"]["1985"]
