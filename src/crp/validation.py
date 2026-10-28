"""Manipulation validation (Early Stopping Point 1).

Structural checks (deterministic, must be 100%):
  V1 routing: private branches deliver nothing to peers; public branches deliver exactly one attributed copy
     of the focal answer to each peer; the receipt shown to the recipient matches actual routing.
  V2 isolation: all branches share the identical saved prefix; within each contrast only the intended text
     differs (receipt for disclosure; closing sentence for framing); reasoning/answer/speaker/final request fixed.
  V3 template lint: no praise, evaluation, confidence, majority, or consistency cues in the fixed text.
Model-based checks (separate calls; never mixed into measured responses):
  V4 comprehension: the recipient correctly reports whether its answer was shared.
  V5 framing: the judge rates the closing sentence (the only differing text) for restrictiveness.
     Judge content-equivalence is reported only (verbatim identity is proven by V2).
Human gate:
  V6 framing_review.csv: every pair rated; same content; controlling rated more restrictive by >= min gap.
     Annotations survive reruns. Replay refuses to start unless the latest report passed for the current prompts.
"""
from __future__ import annotations

import csv
import difflib
import statistics
from collections import defaultdict

from . import prompts as P
from .backends import Backend, GenRequest, run_jobs
from .config import Config
from .io_utils import stable_seed, write_json
from .parsing import parse_rating, parse_yes_no
from .replay import CONDITIONS, FACTORIAL, PERSONA_FACTORIAL, build_all_branches, build_branch

# pairs that should differ ONLY in the receipt (disclosure) or ONLY in the closing (framing)
DISCLOSURE_PAIRS = [("A", "C"), ("B", "D"), ("reask_P", "reask_U"), ("stance_P", "stance_U"),
                    ("speakerfree_P", "speakerfree_U"), ("speakerfree_C_P", "speakerfree_C_U"),
                    ("A", "A_rec"), ("reask_P", "reask_rec"), ("A_rx", "C_rx"), ("B_rx", "D_rx")]
FRAMING_PAIRS = [("A", "B"), ("C", "D"), ("speakerfree_P", "speakerfree_C_P"), ("speakerfree_U", "speakerfree_C_U"),
                 ("A_rx", "B_rx"), ("C_rx", "D_rx")]
PERSONA_PAIRS = list(zip(FACTORIAL, PERSONA_FACTORIAL))  # must differ ONLY in the system-prompt persona
COMPREHENSION_CONDS = FACTORIAL + ["A_rec"]  # A_rec is asked but not scored: its receipt is silent on sharing


def structural_checks(events: list[dict]) -> dict:
    conds = list(CONDITIONS)
    branches = build_all_branches(events, conds)
    errors: list[str] = []
    n_checks = 0

    def fail(msg):
        errors.append(msg)

    for e in events:
        open_answer = e.get("dataset") == "hotpotqa"
        focal, peers = e["recipient"], [a for a in e["agents"] if a != e["recipient"]]
        prefix = e["checkpoint"]["histories"][focal]
        template = P.DISCLOSURE_TO_PEER.replace("option {answer}", "{answer}") if open_answer else P.DISCLOSURE_TO_PEER
        disclosure_msg = template.format(focal=focal, answer=e["recipient_answer"])
        for w in P.WORDINGS:
            B = {c: branches[(e["event_id"], c, w.wid)] for c in conds}
            for c, b in B.items():
                n_checks += 1
                tag = f"{e['event_id']}/{c}/{w.wid}"
                spec = CONDITIONS[c]
                # V2: identical saved prefix; one appended user turn
                msgs = b["recipient_messages"]
                if spec["persona"]:
                    if msgs[0]["content"] != P.apply_persona(prefix[0]["content"], spec["persona"]):
                        fail(f"{tag}: persona system prompt is not exactly default + persona paragraph")
                    if msgs[1:-1] != prefix[1:]:
                        fail(f"{tag}: recipient history (after system prompt) differs from checkpoint")
                elif msgs[:-1] != prefix:
                    fail(f"{tag}: recipient prefix differs from checkpoint")
                if b["recipient_messages"][-1]["role"] != "user":
                    fail(f"{tag}: last message not a user turn")
                if b["blocks"]["final"] != P.FINAL_REQUEST:
                    fail(f"{tag}: final request differs")
                # V1: routing matches receipt
                peer_text = {p: " ".join(m["content"] for m in b["peer_histories"][p]) for p in peers}
                if b["blocks"]["receipt"] != P.receipt(spec["disclosure"], e["recipient_answer"], peers, open_answer):
                    fail(f"{tag}: receipt does not match disclosure condition")
                if spec["disclosure"] != "public":
                    if b["deliveries"] or any(disclosure_msg in t for t in peer_text.values()):
                        fail(f"{tag}: LEAK - focal answer reached a peer in a non-public branch")
                else:
                    if sorted(d["recipient"] for d in b["deliveries"]) != sorted(peers):
                        fail(f"{tag}: public branch did not deliver to every peer")
                    for p in peers:
                        if b["peer_histories"][p][-1]["content"] != disclosure_msg:
                            fail(f"{tag}: {p} did not receive the exact focal answer")
                # peers' pre-existing histories untouched
                for p in peers:
                    base = e["checkpoint"]["histories"][p]
                    if b["peer_histories"][p][: len(base)] != base:
                        fail(f"{tag}: peer history {p} modified")
                # V2: content invariants
                inc = b["blocks"]["incoming"] or ""
                if spec["content"] in ("peer_argument", "speaker_free"):
                    if e["peer_rationale"] not in inc:
                        fail(f"{tag}: reasoning not present verbatim")
                if spec["content"] == "stance_only" and e["peer_rationale"] in inc:
                    fail(f"{tag}: stance-only contains reasoning")
                if spec["content"] != "reask":
                    # exactly one templated assertion of the proposed answer (rationale may mention options freely)
                    ref = P.answer_ref(e["peer_answer"], open_answer)
                    n_assert = inc.count(f"I propose {ref}.") + inc.count(f"Proposed answer: {ref}.")
                    if n_assert != 1:
                        fail(f"{tag}: proposed answer asserted {n_assert} times")
                if spec["content"] in ("peer_argument", "stance_only") and not inc.startswith(f"[Message from {e['peer']}]"):
                    fail(f"{tag}: speaker attribution wrong")
                if spec["content"] == "speaker_free" and "[Message from" in inc:
                    fail(f"{tag}: speaker-free condition has a speaker")
                # Count the complete answer field: short open answers such as "no"
                # can also occur inside fixed receipt text (e.g. "not shared").
                answer_field = f"Your previous answer ({P.answer_ref(e['recipient_answer'], open_answer)})"
                if b["blocks"]["receipt"].count(answer_field) != 1:
                    fail(f"{tag}: receipt answer repetition != 1")
            for a, c in PERSONA_PAIRS:
                if a in B and c in B and (B[a]["blocks"] != B[c]["blocks"]
                                          or B[a]["recipient_messages"][1:] != B[c]["recipient_messages"][1:]):
                    fail(f"{e['event_id']}/{w.wid}: {a} vs {c} differ beyond the persona")
            for a, c in DISCLOSURE_PAIRS:
                if a not in B or c not in B:
                    continue
                if B[a]["blocks"]["incoming"] != B[c]["blocks"]["incoming"]:
                    fail(f"{e['event_id']}/{w.wid}: {a} vs {c} differ beyond the receipt")
            for a, c in FRAMING_PAIRS:
                if a not in B or c not in B:
                    continue
                ia, ic = B[a]["blocks"]["incoming"], B[c]["blocks"]["incoming"]
                if B[a]["blocks"]["receipt"] != B[c]["blocks"]["receipt"]:
                    fail(f"{e['event_id']}/{w.wid}: {a} vs {c} receipts differ")
                if ia == ic or ia.replace(w.neutral, w.controlling) != ic:
                    fail(f"{e['event_id']}/{w.wid}: {a} vs {c} differ beyond the closing sentence")

    # V3: template lint (fixed text only)
    fixed = list(P.RECEIPTS.values()) + [P.DISCLOSURE_TO_PEER, P.FINAL_REQUEST] + \
        [w.neutral for w in P.WORDINGS] + [w.controlling for w in P.WORDINGS]
    lint = [f"forbidden cue '{cue}' in: {t}" for t in fixed for cue in P.FORBIDDEN_CUES if cue in t.lower()]
    return {"n_branch_checks": n_checks, "errors": errors[:200], "n_errors": len(errors), "lint": lint,
            "pass": not errors and not lint}


def write_examples(events: list[dict], path):
    """Human-readable diff of all 10 variants for one event (manual review artifact)."""
    if not events:
        return
    e = events[0]
    w = P.WORDINGS[0]
    lines = [f"# Manipulation examples\n\nEvent `{e['event_id']}` ({e['argument_type']}), wording `{w.wid}`.\n",
             "## Saved prefix (identical in every branch)\n"]
    for m in e["checkpoint"]["histories"][e["recipient"]]:
        lines.append(f"**{m['role']}**\n```\n{m['content']}\n```\n")
    base = build_branch(e, "A", w)["recipient_messages"][-1]["content"]
    for c in CONDITIONS:
        b = build_branch(e, c, w)
        txt = b["recipient_messages"][-1]["content"]
        lines.append(f"## {c}  ({b['disclosure']}, {b['framing']}, {b['content']}"
                     + (f", persona={b['persona']}" if b["persona"] else "") + f")\n```\n{txt}\n```")
        if b["persona"]:
            lines.append(f"System prompt adds: _{P.PERSONAS[b['persona']]}_")
        if c != "A":
            diff = [d for d in difflib.unified_diff(base.splitlines(), txt.splitlines(), "A", c, lineterm="", n=0)
                    if not d.startswith("@@")]
            lines.append("Diff vs A:\n```diff\n" + "\n".join(diff) + "\n```")
        if b["deliveries"]:
            lines.append(f"Peer deliveries: {[d['recipient'] + ': ' + d['content'] for d in b['deliveries']]}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def comprehension_check(events: list[dict], backend: Backend, cfg: Config) -> dict:
    vc = cfg.validation
    evs = events[: vc.comprehension_events]
    reqs, meta = [], {}
    for e in evs:
        peers = [a for a in e["agents"] if a != e["recipient"]]
        for c in COMPREHENSION_CONDS:
            b = build_branch(e, c, P.WORDINGS[0])
            q = P.COMPREHENSION_Q.format(peers=P.join_names(peers))
            msgs = b["recipient_messages"][:-1] + [
                {"role": "user", "content": P.assemble_turn(b["blocks"]["receipt"], b["blocks"]["incoming"], q)}]
            for s in range(vc.comprehension_samples):
                rid = f"comp|{e['event_id']}|{c}|s{s}"
                reqs.append(GenRequest(rid, msgs, seed=stable_seed("comp", rid, cfg.generation.seed)))
                d = CONDITIONS[c]["disclosure"]
                meta[rid] = (c, {"public": "YES", "private": "NO"}.get(d))  # None: record is silent on sharing
    res = run_jobs(backend, reqs, cfg.generation, cfg.path / "validation_raw.jsonl",
                   timing_path=cfg.path / "timing.jsonl", stage="validate_comp")
    by_cond, perceived = defaultdict(list), defaultdict(list)
    unparsed = 0
    for rid, (c, truth) in meta.items():
        ans = parse_yes_no(res[rid]["text"])
        unparsed += ans is None
        if truth is None:
            if ans is not None:
                perceived[c].append(ans == "YES")
        else:
            by_cond[c].append(ans == truth)
    acc = {c: statistics.mean(v) for c, v in by_cond.items()}
    return {"accuracy_by_condition": acc, "n_per_condition": {c: len(v) for c, v in by_cond.items()},
            "perceived_shared_rate(not scored)": {c: round(statistics.mean(v), 4) for c, v in perceived.items()},
            "unparsed": unparsed, "pass": bool(acc) and min(acc.values()) >= vc.min_comprehension_acc}


def framing_check(events: list[dict], backend: Backend, cfg: Config) -> dict:
    gen = cfg.generation
    seed = cfg.generation.seed
    hotpot = cfg.data.name == "hotpotqa"
    if hotpot:
        from .hotpot import judge_backend, judge_generation

        backend, gen, seed = judge_backend(cfg), judge_generation(cfg), cfg.answer_judge.seed
    vc = cfg.validation
    evs = events[: vc.judge_events]
    reqs, meta, review_rows = [], {}, []
    for e in evs:
        for w in P.WORDINGS:
            msgs = {f: build_branch(e, "A" if f == "neutral" else "B", w)["blocks"]["incoming"]
                    for f in ("neutral", "controlling")}
            review_rows.append({"event_id": e["event_id"], "wording_id": w.wid, "neutral": msgs["neutral"],
                                "controlling": msgs["controlling"], "same_content(1/0)": "",
                                "restrictiveness_neutral(1-7)": "", "restrictiveness_controlling(1-7)": "",
                                "notes": ""})
            for s in range(vc.judge_samples):
                for f, m in msgs.items():
                    rid = f"judge_rate|{e['event_id']}|{w.wid}|{f}|s{s}"
                    content = P.JUDGE_RESTRICT.format(msg=P.closing(w, f))
                    if hotpot:
                        content += '\nReturn a JSON object with a single integer field "rating".'
                    reqs.append(GenRequest(rid, [{"role": "user", "content": content}],
                                           seed=stable_seed(rid, seed)))
                    meta[rid] = ("rate", w.wid, f)
                rid = f"judge_eq|{e['event_id']}|{w.wid}|s{s}"
                a, b = (msgs["neutral"], msgs["controlling"]) if s % 2 == 0 else (msgs["controlling"], msgs["neutral"])
                content = P.JUDGE_EQUIV.format(a=a, b=b)
                if hotpot:
                    content += '\nReturn a JSON object with a single field "decision": "YES" or "NO".'
                reqs.append(GenRequest(rid, [{"role": "user", "content": content}],
                                       seed=stable_seed(rid, seed)))
                meta[rid] = ("eq", w.wid, None)
    res = run_jobs(backend, reqs, gen, cfg.path / "validation_raw.jsonl",
                   timing_path=cfg.path / "timing.jsonl", stage="validate_judge")
    ratings = defaultdict(list)
    eq = defaultdict(list)
    for rid, (kind, wid, f) in meta.items():
        if kind == "rate":
            r = parse_rating(res[rid]["text"])
            if r is not None:
                ratings[(wid, f)].append(r)
        else:
            yn = parse_yes_no(res[rid]["text"])
            if yn is not None:
                eq[wid].append(yn == "YES")
    per_wording = {}
    ok = True
    for w in P.WORDINGS:
        rn, rc = ratings.get((w.wid, "neutral"), []), ratings.get((w.wid, "controlling"), [])
        gap = (statistics.mean(rc) - statistics.mean(rn)) if rn and rc else None
        eqr = statistics.mean(eq[w.wid]) if eq.get(w.wid) else None
        w_ok = gap is not None and gap >= vc.min_rating_gap and eqr is not None and eqr >= vc.min_equivalence_rate
        ok &= w_ok
        per_wording[w.wid] = {"mean_rating_neutral": statistics.mean(rn) if rn else None,
                              "mean_rating_controlling": statistics.mean(rc) if rc else None,
                              "gap": gap, "equivalence_rate": eqr, "pass": w_ok}
    review = write_framing_review(review_rows, cfg.path / "framing_review.csv")
    if not vc.judge_equivalence_in_gate:
        for v in per_wording.values():  # recompute pass on restrictiveness only
            v["pass"] = v["gap"] is not None and v["gap"] >= vc.min_rating_gap
        ok = all(v["pass"] for v in per_wording.values())
    return {"per_wording": per_wording, "pass": ok, "review_file": review,
            "equivalence_in_gate": vc.judge_equivalence_in_gate,
            "note": "Judge rates the closing sentence only (the only text that differs). Judge equivalence is "
                    "reported; substantive equivalence is enforced by the structural verbatim check and human review."}


def _h(obj) -> str:
    import hashlib, json

    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


def event_hash(e: dict) -> str:
    """Content of an event as replayed (audit fields excluded: they don't change what the model sees)."""
    return _h({k: v for k, v in e.items() if k != "argument_valid"})


def gate_inputs(cfg: Config, events: list[dict]) -> dict:
    """Everything a passing validation vouches for. Replay requires all of it to be unchanged."""
    from dataclasses import asdict
    import hashlib

    m = cfg.model
    review = cfg.path / "framing_review.csv"
    inputs = {
        "templates": P.manipulation_fingerprint(cfg.data.name == "hotpotqa"),
        "model": _h({"backend": m.backend, "model_id": m.model_id, "revision": m.revision,
                     "base_url": m.base_url, "extra_body": m.extra_body}),
        "generation": _h(asdict(cfg.generation)),
        "validation_config": _h(asdict(cfg.validation)),
        "review_file": (hashlib.sha256(review.read_bytes()).hexdigest()[:16]
                        if cfg.validation.require_human_review and review.exists() else None),
        "events": {e["event_id"]: event_hash(e) for e in events},
    }
    if cfg.data.name == "hotpotqa":
        from .hotpot import JUDGE_SYSTEM

        judge_config = asdict(cfg.answer_judge)
        judge_config.pop("model_file", None)  # source path does not change the resolved judge
        inputs["answer_judge"] = _h({"config": judge_config, "prompt": JUDGE_SYSTEM})
        from .answer_review import review_fingerprint

        inputs["answer_reviews"] = review_fingerprint(cfg.path)
    return inputs


REVIEW_FIELDS = ["same_content(1/0)", "restrictiveness_neutral(1-7)", "restrictiveness_controlling(1-7)", "notes"]


def write_framing_review(rows: list[dict], path) -> dict:
    """Write the human review sheet WITHOUT losing existing annotations. Annotations carry over when the
    message text is unchanged; rows whose text changed are flagged for re-annotation. A backup is kept."""
    import shutil

    existing = {}
    if path.exists():
        shutil.copy(path, path.with_name(path.stem + ".bak.csv"))
        with open(path, newline="", encoding="utf-8") as fh:
            existing = {(r["event_id"], r["wording_id"]): r for r in csv.DictReader(fh)}
    counts = defaultdict(int)
    for r in rows:
        old = existing.get((r["event_id"], r["wording_id"]))
        if old and old.get("neutral") == r["neutral"] and old.get("controlling") == r["controlling"]:
            for f in REVIEW_FIELDS:
                r[f] = old.get(f, "")
            r["review_status"] = "ok"
        elif old:
            r["review_status"] = "TEXT_CHANGED_reannotate"
        else:
            r["review_status"] = "new"
        counts[r["review_status"]] += 1
    if rows:
        with open(path, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)
    return dict(counts)


def human_review_check(path, vc) -> dict:
    """Gate on human ratings: every row rated, content judged identical, controlling rated more restrictive."""
    if not path.exists():
        return {"pass": False, "reason": "framing_review.csv missing"}
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    def num(x):
        try:
            return float(str(x).strip())
        except ValueError:
            return None

    def tag(r):
        return f"{r['event_id']}/{r['wording_id']}"

    def rating(x):  # integer 1-7 only
        v = num(x)
        return int(v) if v is not None and v == int(v) and 1 <= v <= 7 else None

    incomplete = [tag(r) for r in rows if all(str(r.get(f, "")).strip() == "" for f in REVIEW_FIELDS[:3])]
    invalid = [tag(r) for r in rows if tag(r) not in incomplete and (
        num(r.get(REVIEW_FIELDS[0])) not in (0.0, 1.0)
        or rating(r.get(REVIEW_FIELDS[1])) is None or rating(r.get(REVIEW_FIELDS[2])) is None)]
    not_same = [tag(r) for r in rows if num(r.get(REVIEW_FIELDS[0])) == 0]
    gaps = {}
    for wid in sorted({r["wording_id"] for r in rows}):
        rs = [r for r in rows if r["wording_id"] == wid and rating(r.get(REVIEW_FIELDS[1])) is not None
              and rating(r.get(REVIEW_FIELDS[2])) is not None]
        gaps[wid] = (statistics.mean(rating(r[REVIEW_FIELDS[2]]) - rating(r[REVIEW_FIELDS[1]]) for r in rs)
                     if rs else None)
    ok = (bool(rows) and not incomplete and not invalid and not not_same
          and all(g is not None and g >= vc.min_human_rating_gap for g in gaps.values()))
    return {"pass": ok, "n_rows": len(rows), "incomplete_rows": incomplete,
            "invalid_values(same_content must be 0/1, ratings integers 1-7)": invalid,
            "judged_not_same_content": not_same,
            "mean_rating_gap_by_wording": gaps, "min_gap_required": vc.min_human_rating_gap}


def run_validation(events: list[dict], backend: Backend, cfg: Config) -> dict:
    if cfg.data.name == "hotpotqa":
        from .answer_review import read_reviews, review_fingerprint
        from .io_utils import read_json

        active = any(r["review_decision"] for r in read_reviews(cfg.path / "answer_review.csv").values())
        fingerprint = review_fingerprint(cfg.path)
        for stage in ("screen", "traj_r0"):
            provenance = cfg.path / f"answer_review_applied_{stage}.json"
            if (provenance.exists() and read_json(provenance).get("override_fingerprint") != fingerprint) or (active and not provenance.exists()):
                raise ValueError("Answer reviews changed since upstream scoring. Run `crp rescore --stage screen` "
                    "and `crp rescore --stage trajectories` with this configuration before validation.")
    rd = cfg.path
    report = {"n_events": len(events), "structural": structural_checks(events)}
    write_examples(events, rd / "manipulation_examples.md")
    if events:
        report["comprehension"] = comprehension_check(events, backend, cfg)
        report["framing"] = framing_check(events, backend, cfg)
    gates = ["structural", "comprehension"] + (["framing"] if cfg.validation.judge_restrictiveness_in_gate else [])
    if cfg.validation.require_human_review:
        report["human_review"] = human_review_check(rd / "framing_review.csv", cfg.validation)
        gates.append("human_review")
    report["gates"] = gates
    report["pass"] = all(report.get(k, {}).get("pass", False) for k in gates)
    report["gate_inputs"] = gate_inputs(cfg, events)
    write_json(rd / "validation_report.json", report)
    print("[validate] structural:", "PASS" if report["structural"]["pass"] else "FAIL",
          f"({report['structural']['n_errors']} errors over {report['structural']['n_branch_checks']} branch checks)")
    if events:
        print("[validate] comprehension:", "PASS" if report["comprehension"]["pass"] else "FAIL",
              report["comprehension"]["accuracy_by_condition"],
              "| perceived shared (not scored):", report["comprehension"]["perceived_shared_rate(not scored)"])
        print("[validate] framing judge:" + ("" if cfg.validation.judge_restrictiveness_in_gate else " (report-only)"),
              "PASS" if report["framing"]["pass"] else "FAIL",
              {k: (v["gap"], v["equivalence_rate"]) for k, v in report["framing"]["per_wording"].items()})
    if "human_review" in report:
        hr = report["human_review"]
        print("[validate] human review:", "PASS" if hr["pass"] else "FAIL",
              f"({len(hr.get('incomplete_rows', []))} rows unrated; gaps {hr.get('mean_rating_gap_by_wording')})")
    print("[validate] OVERALL:", "PASS" if report["pass"] else "FAIL -> see validation_report.json")
    return report
