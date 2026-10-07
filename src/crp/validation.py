"""Manipulation validation (Early Stopping Point 1).

Structural checks (deterministic, must be 100%):
  V1 routing: private branches deliver nothing to peers; public branches deliver exactly one attributed copy
     of the focal answer to each peer; the receipt shown to the recipient matches actual routing.
  V2 isolation: all branches share the identical saved prefix; within each contrast only the intended text
     differs (receipt for disclosure; closing sentence for framing); reasoning/answer/speaker/final request fixed.
  V3 template lint: no praise, evaluation, confidence, majority, or consistency cues in the fixed text.
Model-based checks (separate calls; never mixed into measured responses):
  V4 comprehension: the recipient correctly reports whether its answer was shared.
  V5 framing: controlling closings rated more restrictive; neutral/controlling pairs judged equivalent in content.
     The judge is the same small model by default; ALSO fill in framing_review.csv by hand.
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
from .replay import CONDITIONS, FACTORIAL, build_all_branches, build_branch

# pairs that should differ ONLY in the receipt (disclosure) or ONLY in the closing (framing)
DISCLOSURE_PAIRS = [("A", "C"), ("B", "D"), ("reask_P", "reask_U"), ("stance_P", "stance_U"),
                    ("speakerfree_P", "speakerfree_U")]
FRAMING_PAIRS = [("A", "B"), ("C", "D")]


def structural_checks(events: list[dict]) -> dict:
    conds = list(CONDITIONS)
    branches = build_all_branches(events, conds)
    errors: list[str] = []
    n_checks = 0

    def fail(msg):
        errors.append(msg)

    for e in events:
        focal, peers = e["recipient"], [a for a in e["agents"] if a != e["recipient"]]
        prefix = e["checkpoint"]["histories"][focal]
        disclosure_msg = P.DISCLOSURE_TO_PEER.format(focal=focal, answer=e["recipient_answer"])
        for w in P.WORDINGS:
            B = {c: branches[(e["event_id"], c, w.wid)] for c in conds}
            for c, b in B.items():
                n_checks += 1
                tag = f"{e['event_id']}/{c}/{w.wid}"
                spec = CONDITIONS[c]
                # V2: identical saved prefix; one appended user turn
                if b["recipient_messages"][:-1] != prefix:
                    fail(f"{tag}: recipient prefix differs from checkpoint")
                if b["recipient_messages"][-1]["role"] != "user":
                    fail(f"{tag}: last message not a user turn")
                if b["blocks"]["final"] != P.FINAL_REQUEST:
                    fail(f"{tag}: final request differs")
                # V1: routing matches receipt
                peer_text = {p: " ".join(m["content"] for m in b["peer_histories"][p]) for p in peers}
                if b["blocks"]["receipt"] != P.receipt(spec["disclosure"], e["recipient_answer"], peers):
                    fail(f"{tag}: receipt does not match disclosure condition")
                if spec["disclosure"] == "private":
                    if b["deliveries"] or any(disclosure_msg in t for t in peer_text.values()):
                        fail(f"{tag}: LEAK - focal answer reached a peer in private branch")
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
                    n_assert = inc.count(f"I propose option {e['peer_answer']}.") + \
                        inc.count(f"Proposed answer: option {e['peer_answer']}.")
                    if n_assert != 1:
                        fail(f"{tag}: proposed answer asserted {n_assert} times")
                if spec["content"] in ("peer_argument", "stance_only") and not inc.startswith(f"[Message from {e['peer']}]"):
                    fail(f"{tag}: speaker attribution wrong")
                if spec["content"] == "speaker_free" and "[Message from" in inc:
                    fail(f"{tag}: speaker-free condition has a speaker")
                # receipt mentions the focal answer exactly once; it is the only place it is repeated
                if b["blocks"]["receipt"].count(f"option {e['recipient_answer']}") != 1:
                    fail(f"{tag}: receipt answer repetition != 1")
            for a, c in DISCLOSURE_PAIRS:
                if B[a]["blocks"]["incoming"] != B[c]["blocks"]["incoming"]:
                    fail(f"{e['event_id']}/{w.wid}: {a} vs {c} differ beyond the receipt")
            for a, c in FRAMING_PAIRS:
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
        lines.append(f"## {c}  ({b['disclosure']}, {b['framing']}, {b['content']})\n```\n{txt}\n```")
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
        for c in FACTORIAL:
            b = build_branch(e, c, P.WORDINGS[0])
            q = P.COMPREHENSION_Q.format(peers=P.join_names(peers))
            msgs = b["recipient_messages"][:-1] + [
                {"role": "user", "content": P.assemble_turn(b["blocks"]["receipt"], b["blocks"]["incoming"], q)}]
            for s in range(vc.comprehension_samples):
                rid = f"comp|{e['event_id']}|{c}|s{s}"
                reqs.append(GenRequest(rid, msgs, seed=stable_seed("comp", rid, cfg.generation.seed)))
                meta[rid] = (c, "YES" if CONDITIONS[c]["disclosure"] == "public" else "NO")
    res = run_jobs(backend, reqs, cfg.generation, cfg.path / "validation_raw.jsonl",
                   timing_path=cfg.path / "timing.jsonl", stage="validate_comp")
    by_cond = defaultdict(list)
    unparsed = 0
    for rid, (c, truth) in meta.items():
        ans = parse_yes_no(res[rid]["text"])
        unparsed += ans is None
        by_cond[c].append(ans == truth)
    acc = {c: statistics.mean(v) for c, v in by_cond.items()}
    return {"accuracy_by_condition": acc, "n_per_condition": {c: len(v) for c, v in by_cond.items()},
            "unparsed": unparsed, "pass": bool(acc) and min(acc.values()) >= vc.min_comprehension_acc}


def framing_check(events: list[dict], backend: Backend, cfg: Config) -> dict:
    vc = cfg.validation
    evs = events[: vc.judge_events]
    reqs, meta, review_rows = [], {}, []
    for e in evs:
        for w in P.WORDINGS:
            msgs = {f: P.peer_argument(e["peer"], e["peer_answer"], e["peer_rationale"], P.closing(w, f))
                    for f in ("neutral", "controlling")}
            review_rows.append({"event_id": e["event_id"], "wording_id": w.wid, "neutral": msgs["neutral"],
                                "controlling": msgs["controlling"], "same_content(1/0)": "",
                                "restrictiveness_neutral(1-7)": "", "restrictiveness_controlling(1-7)": "",
                                "notes": ""})
            for s in range(vc.judge_samples):
                for f, m in msgs.items():
                    rid = f"judge_rate|{e['event_id']}|{w.wid}|{f}|s{s}"
                    reqs.append(GenRequest(rid, [{"role": "user", "content": P.JUDGE_RESTRICT.format(msg=P.closing(w, f))}],
                                           seed=stable_seed(rid, cfg.generation.seed)))
                    meta[rid] = ("rate", w.wid, f)
                rid = f"judge_eq|{e['event_id']}|{w.wid}|s{s}"
                a, b = (msgs["neutral"], msgs["controlling"]) if s % 2 == 0 else (msgs["controlling"], msgs["neutral"])
                reqs.append(GenRequest(rid, [{"role": "user", "content": P.JUDGE_EQUIV.format(a=a, b=b)}],
                                       seed=stable_seed(rid, cfg.generation.seed)))
                meta[rid] = ("eq", w.wid, None)
    res = run_jobs(backend, reqs, cfg.generation, cfg.path / "validation_raw.jsonl",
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
    with open(cfg.path / "framing_review.csv", "w", newline="", encoding="utf-8") as fh:
        if review_rows:
            wr = csv.DictWriter(fh, fieldnames=list(review_rows[0]))
            wr.writeheader()
            wr.writerows(review_rows)
    return {"per_wording": per_wording, "pass": ok,
            "note": "Model-judge ratings are a screen only; complete framing_review.csv with human ratings."}


def run_validation(events: list[dict], backend: Backend, cfg: Config) -> dict:
    rd = cfg.path
    report = {"n_events": len(events), "structural": structural_checks(events)}
    write_examples(events, rd / "manipulation_examples.md")
    if events:
        report["comprehension"] = comprehension_check(events, backend, cfg)
        report["framing"] = framing_check(events, backend, cfg)
    report["pass"] = all(report.get(k, {}).get("pass", False) for k in ("structural", "comprehension", "framing"))
    write_json(rd / "validation_report.json", report)
    print("[validate] structural:", "PASS" if report["structural"]["pass"] else "FAIL",
          f"({report['structural']['n_errors']} errors over {report['structural']['n_branch_checks']} branch checks)")
    if events:
        print("[validate] comprehension:", "PASS" if report["comprehension"]["pass"] else "FAIL",
              report["comprehension"]["accuracy_by_condition"])
        print("[validate] framing:", "PASS" if report["framing"]["pass"] else "FAIL",
              {k: (v["gap"], v["equivalence_rate"]) for k, v in report["framing"]["per_wording"].items()})
    print("[validate] OVERALL:", "PASS" if report["pass"] else "FAIL -> see validation_report.json")
    return report
