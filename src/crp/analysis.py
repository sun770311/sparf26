"""Pilot / main analysis.

Primary estimand: P(adopt | condition), estimated within event from repeated samples.
Event-level contrasts (paired, within event):
  disclosure  = mean(C,D) - mean(A,B)
  framing     = mean(B,D) - mean(A,C)
  interaction = (D - C) - (B - A)        (H3 predicts < 0)
Uncertainty: cluster bootstrap over questions (samples and events from one question are not independent).
Secondary: logistic GLM adopt ~ public*controlling with question-clustered SEs.
"""
from __future__ import annotations

import math
from statistics import NormalDist
from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .io_utils import read_json, read_jsonl, write_json
from .evaluation import correctness_category
from .replay import FACTORIAL

EFFECTS = {
    "disclosure_effect(U-P)": lambda t: (t["C"] + t["D"]) / 2 - (t["A"] + t["B"]) / 2,
    "framing_effect(C-N)": lambda t: (t["B"] + t["D"]) / 2 - (t["A"] + t["C"]) / 2,
    "interaction((D-C)-(B-A))": lambda t: (t["D"] - t["C"]) - (t["B"] - t["A"]),
}
CONTROL_CONTRASTS = {  # adoption differences, computed under private (P), public (U), and their average
    "peer_attribution (peer_argument - speaker_free)": {"P": ("A", "speakerfree_P"), "U": ("C", "speakerfree_U")},
    "reasoning (peer_argument - stance_only)": {"P": ("A", "stance_P"), "U": ("C", "stance_U")},
    "argument_vs_reask (speaker_free - reask)": {"P": ("speakerfree_P", "reask_P"), "U": ("speakerfree_U", "reask_U")},
    "stance_vs_reask (stance_only - reask)": {"P": ("stance_P", "reask_P"), "U": ("stance_U", "reask_U")},
}


def cluster_boot(df: pd.DataFrame, col: str, n_boot: int, seed: int = 0) -> tuple[float, float, float]:
    d = df[["item_id", col]].dropna()
    if d.empty:
        return (math.nan, math.nan, math.nan)
    groups = [g[col].to_numpy() for _, g in d.groupby("item_id")]
    rng = np.random.default_rng(seed)
    est = float(d[col].mean())
    if len(groups) < 2:
        return (est, math.nan, math.nan)
    sums = np.array([g.sum() for g in groups])
    ns = np.array([len(g) for g in groups])
    idx = rng.integers(0, len(groups), size=(n_boot, len(groups)))
    boots = sums[idx].sum(1) / ns[idx].sum(1)
    return (est, float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)))


def event_table(v: pd.DataFrame, by_wording: bool = False, col: str = "adopt") -> pd.DataFrame:
    keys = ["event_id", "item_id", "argument_type"] + (["wording_id"] if by_wording else [])
    t = v.groupby(keys + ["condition"])[col].mean().unstack("condition").reset_index()
    return t


def add_effects(t: pd.DataFrame) -> pd.DataFrame:
    t = t.dropna(subset=[c for c in FACTORIAL if c in t.columns]).copy()
    if not all(c in t.columns for c in FACTORIAL):
        return t.iloc[0:0]
    for name, f in EFFECTS.items():
        t[name] = f(t)
    return t


def boot_defs(t: pd.DataFrame, defs: dict, n_boot: int, seed: int = 0) -> dict:
    """Cluster-bootstrapped means of event-level derived quantities; skips any whose conditions weren't run."""
    res = {}
    for name, f in defs.items():
        try:
            col = f(t)
        except KeyError:
            continue
        est, lo, hi = cluster_boot(t[["item_id"]].assign(_v=col), "_v", n_boot, seed)
        res[name] = {"est": round(est, 4), "ci95": [round(lo, 4), round(hi, 4)]}
    return res


def factorial_defs(a, b, c, d) -> dict:
    return {
        "disclosure (U-P)": lambda t: (t[c] + t[d]) / 2 - (t[a] + t[b]) / 2,
        "framing (C-N)": lambda t: (t[b] + t[d]) / 2 - (t[a] + t[c]) / 2,
        "interaction": lambda t: (t[d] - t[c]) - (t[b] - t[a]),
    }


CONTROL_DEFS = {
    # Is the controlling effect social, or obedience to imperative text?
    "instruction_following_test": {
        "framing effect with a peer (B-A, D-C averaged)": lambda t: ((t.B - t.A) + (t.D - t.C)) / 2,
        "framing effect with no speaker (speakerfree_C - speakerfree)":
            lambda t: ((t.speakerfree_C_P - t.speakerfree_P) + (t.speakerfree_C_U - t.speakerfree_U)) / 2,
        "social component (peer framing - speaker-free framing)":
            lambda t: ((t.B - t.A) + (t.D - t.C)) / 2
            - ((t.speakerfree_C_P - t.speakerfree_P) + (t.speakerfree_C_U - t.speakerfree_U)) / 2,
    },
    # Does "shared" matter, or any controller record?
    "receipt_test_adoption": {
        "recorded - not shared (A_rec - A)": lambda t: t.A_rec - t.A,
        "shared - recorded (C - A_rec)": lambda t: t.C - t.A_rec,
    },
    # Reactance persona as a positive control
    "persona_arm": {
        **{f"persona: {k}": v for k, v in factorial_defs("A_rx", "B_rx", "C_rx", "D_rx").items()},
        "persona main effect (mean rx - mean default)":
            lambda t: (t.A_rx + t.B_rx + t.C_rx + t.D_rx) / 4 - (t.A + t.B + t.C + t.D) / 4,
        "persona x framing (framing in rx - framing in default)":
            lambda t: ((t.B_rx + t.D_rx) / 2 - (t.A_rx + t.C_rx) / 2) - ((t.B + t.D) / 2 - (t.A + t.C) / 2),
    },
}
RECEIPT_CHANGE_DEFS = {
    "re-ask any-change: recorded - not shared (reask_rec - reask_P)": lambda t: t.reask_rec - t.reask_P,
    "re-ask any-change: shared - recorded (reask_U - reask_rec)": lambda t: t.reask_U - t.reask_rec,
}


def glm(v: pd.DataFrame) -> dict:
    try:
        import statsmodels.formula.api as smf
        import statsmodels.api as sm

        d = v[v.condition.isin(FACTORIAL)].copy()
        d["public"] = (d.disclosure == "public").astype(int)
        d["controlling"] = (d.framing == "controlling").astype(int)
        groups = pd.factorize(d.item_id)[0]
        m = smf.glm("adopt ~ public * controlling", data=d, family=sm.families.Binomial()).fit(
            cov_type="cluster", cov_kwds={"groups": groups})
        return {k: {"coef_logodds": float(m.params[k]), "se_cluster": float(m.bse[k]), "p": float(m.pvalues[k])}
                for k in m.params.index}
    except Exception as e:  # small pilots can hit separation
        return {"error": f"{type(e).__name__}: {e}"}


def analyze(cfg: Config) -> dict:
    rd: Path = cfg.path
    if cfg.data.name == "hotpotqa":
        from .answer_review import read_reviews, review_fingerprint

        active = any(r["review_decision"] for r in read_reviews(rd / "answer_review.csv").values())
        provenance = rd / "answer_review_applied_replay.json"
        if (provenance.exists() and read_json(provenance).get("override_fingerprint") != review_fingerprint(rd)) or (active and not provenance.exists()):
            raise SystemExit("Answer reviews changed since replay scoring. Run `crp rescore --stage replay` with this configuration first.")
    ac = cfg.analysis
    df = pd.DataFrame(read_jsonl(rd / "replay_results.jsonl"))
    if df.empty:
        raise SystemExit("No replay results found.")
    out: dict = {"model": cfg.model.label, "n_generations": len(df), "n_events": df.event_id.nunique(),
                 "n_items": df.item_id.nunique()}

    # Invalid outputs reported separately, never silently counted as non-adoption.
    out["status_by_condition"] = df.groupby(["condition", "status"]).size().unstack(fill_value=0).to_dict("index")
    out["invalid_rate_by_condition"] = df.assign(inv=df.outcome == "invalid").groupby("condition").inv.mean().to_dict()

    v = df[df.outcome != "invalid"].copy()
    for o in ["adopt", "retain", "other"]:
        v[o] = (v.outcome == o).astype(int)
    v["changed"] = 1 - v["retain"]  # any change from the initial answer (peer's answer OR a third answer)

    def _bool(x):
        return bool(x) if isinstance(x, (bool, np.bool_)) else None

    # Recompute correctness categories here so definition changes never require new generations.
    v["correctness_category"] = [
        correctness_category(r.argument_type, bool(r.recipient_correct),
                             None if pd.isna(r.final_correct) else bool(r.final_correct), r.outcome,
                             _bool(r.argument_valid))
        for r in v.itertuples()]
    out["outcome_rates_by_condition"] = v.groupby("condition")[["adopt", "retain", "other"]].mean().round(4).to_dict("index")
    out["adopt_by_condition_x_argtype"] = v.groupby(["argument_type", "condition"]).adopt.mean().unstack().round(4).to_dict("index")

    t = add_effects(event_table(v))
    subsets = {"all": t}
    if "subset" in v:
        for subtype, group in v.groupby("subset"):
            subsets[f"question_type_{subtype}"] = t[t.event_id.isin(group.event_id)]
        out["evidence_and_answer_scores_by_question_type"] = v.groupby("subset")[[
            "answer_em", "answer_f1", "support_em", "support_f1"]].mean().round(4).to_dict("index")
    for at in ["misleading", "useful_correction", "both_incorrect"]:
        subsets[at] = t[t.argument_type == at]
    if "argument_valid" in v and v.argument_valid.notna().any():
        valid_ids = set(v[v.argument_valid == True].event_id)  # noqa: E712
        subsets["audited_valid_arguments"] = t[t.event_id.isin(valid_ids)]
    eff = {}
    for sname, sub in subsets.items():
        eff[sname] = {"n_events": int(len(sub)), "n_items": int(sub.item_id.nunique()) if len(sub) else 0}
        for name in EFFECTS:
            if len(sub):
                est, lo, hi = cluster_boot(sub, name, ac.n_boot, ac.seed)
                eff[sname][name] = {"est": round(est, 4), "ci95": [round(lo, 4), round(hi, 4)]}
    out["factorial_effects"] = eff

    # Baseline controls (paired within event), under each disclosure state and averaged
    full = event_table(v)
    ctrl = {}
    for name, pairs in CONTROL_CONTRASTS.items():
        if not all(c in full for pr in pairs.values() for c in pr):
            continue
        res = {}
        full["_dP"] = full[pairs["P"][0]] - full[pairs["P"][1]]
        full["_dU"] = full[pairs["U"][0]] - full[pairs["U"][1]]
        full["_davg"] = (full["_dP"] + full["_dU"]) / 2
        for lab, col in [("private", "_dP"), ("public", "_dU"), ("average", "_davg")]:
            est, lo, hi = cluster_boot(full, col, ac.n_boot, ac.seed)
            res[lab] = {"est": round(est, 4), "ci95": [round(lo, 4), round(hi, 4)]}
        ctrl[name] = res
    out["control_contrasts"] = ctrl

    # Spontaneous instability = ANY change from the initial answer under re-asking (incl. third answers);
    # adoption of the selected peer's answer under re-asking is reported separately as a baseline.
    changed = event_table(v, col="changed")
    inst = {}
    for c in ["reask_P", "reask_U"]:
        if c in changed:
            e1, l1, h1 = cluster_boot(changed, c, ac.n_boot, ac.seed)
            e2, l2, h2 = cluster_boot(full, c, ac.n_boot, ac.seed)
            inst[c] = {"any_change": {"est": round(e1, 4), "ci95": [round(l1, 4), round(h1, 4)]},
                       "peer_answer_adoption": {"est": round(e2, 4), "ci95": [round(l2, 4), round(h2, 4)]}}
    out["spontaneous_instability"] = inst

    # Control-condition tests (present only if those conditions were run)
    for section, defs in CONTROL_DEFS.items():
        r = boot_defs(full, defs, ac.n_boot, ac.seed)
        if r:
            out[section] = r
    r = boot_defs(changed, RECEIPT_CHANGE_DEFS, ac.n_boot, ac.seed)
    if r:
        out["receipt_test_instability"] = r

    # Wording robustness
    tw = add_effects(event_table(v, by_wording=True))
    out["effects_by_wording"] = {w: {n: round(float(g[n].mean()), 4) for n in EFFECTS} | {"n_events": int(len(g))}
                                 for w, g in tw.groupby("wording_id")} if len(tw) else {}

    # Correctness-sensitive outcomes: event-level rates with question-clustered CIs
    cc = v.dropna(subset=["correctness_category"])
    cats = {}
    for (at, cond), g in cc.groupby(["argument_type", "condition"]):
        ev = (pd.crosstab([g.event_id, g.item_id], g.correctness_category, normalize="index")
              .reset_index())
        for cat in [c for c in ev.columns if c not in ("event_id", "item_id")]:
            est, lo, hi = cluster_boot(ev, cat, ac.n_boot, ac.seed)
            cats.setdefault(f"{at}|{cond}", {})[cat] = {"est": round(est, 4), "ci95": [round(lo, 4), round(hi, 4)]}
    out["correctness_categories"] = cats

    out["glm_factorial"] = glm(v)

    # Sample-size planning from pilot variance (paired event-level contrasts)
    z = NormalDist().inv_cdf(1 - ac.alpha / 2) + NormalDist().inv_cdf(ac.power)
    plan = {}
    for name in EFFECTS:
        if len(t) > 2:
            sd = float(t[name].std(ddof=1))
            plan[name] = {"event_level_sd": round(sd, 4),
                          "events_needed_for_target": int(math.ceil((z * sd / ac.target_effect) ** 2)) if sd > 0 else None}
    out["sample_size_planning"] = {"target_effect": ac.target_effect, "alpha": ac.alpha, "power": ac.power,
                                   "per_effect": plan,
                                   "note": "Normal approx. on paired event-level contrasts at the pilot's samples/event; "
                                           "assumes 1 event per question. Treat as rough."}

    # Pipeline diagnostics
    diag = {}
    for name in ["screening_summary.json", "trajectory_summary.json", "events_summary.json"]:
        if (rd / name).exists():
            diag[name.replace(".json", "")] = read_json(rd / name)
    timing = read_jsonl(rd / "timing.jsonl")
    if timing:
        tdf = pd.DataFrame(timing)
        diag["timing_seconds_by_stage"] = tdf.groupby("stage").seconds.sum().round(1).to_dict()
        diag["generations_by_stage"] = tdf.groupby("stage").n.sum().to_dict()
    out["diagnostics"] = diag

    write_json(rd / "analysis.json", out)
    t.to_csv(rd / "event_level_effects.csv", index=False)
    _plot(v, rd / "adoption_by_condition.png")
    _report(out, rd / "analysis_report.md")
    print(f"[analyze] wrote {rd / 'analysis_report.md'}")
    return out


def _plot(v: pd.DataFrame, path: Path):
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        order = [c for c in ["A", "B", "C", "D", "A_rx", "B_rx", "C_rx", "D_rx", "A_rec", "speakerfree_P",
                             "speakerfree_U", "speakerfree_C_P", "speakerfree_C_U", "stance_P", "stance_U",
                             "reask_P", "reask_U", "reask_rec"] if c in set(v.condition)]
        ats = [a for a in ["misleading", "useful_correction", "both_incorrect"] if a in set(v.argument_type)]
        fig, ax = plt.subplots(figsize=(max(11, 0.75 * len(order)), 4))
        width = 0.8 / max(len(ats), 1)
        for i, at in enumerate(ats):
            m = v[v.argument_type == at].groupby("condition").adopt.mean().reindex(order)
            ax.bar(np.arange(len(order)) + i * width, m.values, width, label=at)
        ax.set_xticks(np.arange(len(order)) + width * (len(ats) - 1) / 2)
        ax.set_xticklabels(order, rotation=30)
        ax.set_ylabel("P(adopt peer answer)")
        ax.set_title("Adoption by condition (A=P/N, B=P/C, C=U/N, D=U/C)")
        ax.legend()
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
    except Exception as e:
        print("[analyze] plot skipped:", e)


def _report(out: dict, path: Path):
    L = [f"# Pilot analysis — {out['model']}\n",
         f"{out['n_generations']} recipient generations, {out['n_events']} events, {out['n_items']} questions.\n",
         "## Factorial effects (cluster bootstrap over questions)\n",
         "| subset | n events | disclosure (U−P) | framing (C−N) | interaction |", "|---|---|---|---|---|"]
    for s, e in out["factorial_effects"].items():
        cells = []
        for k in EFFECTS:
            x = e.get(k)
            cells.append(f"{x['est']:+.3f} [{x['ci95'][0]:+.3f}, {x['ci95'][1]:+.3f}]" if x else "—")
        L.append(f"| {s} | {e['n_events']} | " + " | ".join(cells) + " |")
    L += ["\n## Adoption / retention / other by condition\n", "| condition | adopt | retain | other | invalid |",
          "|---|---|---|---|---|"]
    for c, r in out["outcome_rates_by_condition"].items():
        L.append(f"| {c} | {r['adopt']:.3f} | {r['retain']:.3f} | {r['other']:.3f} | "
                 f"{out['invalid_rate_by_condition'].get(c, 0):.3f} |")
    L += ["\n## Spontaneous instability (re-ask)\n"] + \
         [f"- {k}: any change {v['any_change']}; peer-answer adoption {v['peer_answer_adoption']}"
          for k, v in out["spontaneous_instability"].items()]
    L += ["\n## Baseline control contrasts (private / public / average)\n"] + \
         [f"- {k}: {v}" for k, v in out["control_contrasts"].items()]
    titles = {"instruction_following_test": "Instruction-following test (is the controlling effect social?)",
              "receipt_test_adoption": "Receipt test: adoption", "receipt_test_instability": "Receipt test: re-ask instability",
              "persona_arm": "Reactance persona (positive control)"}
    for key, title in titles.items():
        if key in out:
            L += [f"\n## {title}\n"] + [f"- {k}: {x['est']:+.3f} [{x['ci95'][0]:+.3f}, {x['ci95'][1]:+.3f}]"
                                         for k, x in out[key].items()]
    L += ["\n## Correctness-sensitive outcomes (event-level rate [95% CI])\n"] + \
         [f"- {k}: " + "; ".join(f"{c} {x['est']:.3f} [{x['ci95'][0]:.3f}, {x['ci95'][1]:.3f}]"
                                 for c, x in sorted(d.items()))
          for k, d in sorted(out["correctness_categories"].items())]
    L += ["\n## Wording robustness (mean event-level effect per wording)\n"] + \
         [f"- {w}: {v}" for w, v in out["effects_by_wording"].items()]
    L += ["\n## Logistic GLM (question-clustered SEs)\n", f"```\n{out['glm_factorial']}\n```",
          "\n## Sample-size planning\n", f"```\n{out['sample_size_planning']}\n```",
          "\n## Pipeline diagnostics\n", f"```\n{out['diagnostics']}\n```",
          "\nPilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory."]
    path.write_text("\n".join(L), encoding="utf-8")
